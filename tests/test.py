import warnings
from functools import lru_cache
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from utils import TestClass, test_method_1, test_method_2
from zero_settings import ZeroSettings


class TestZeroSettings(SimpleTestCase):
    def test_namespace_conversion_and_inheritance(self):
        for name, namespace in (
            ("Polls", "POLLS"),
            ("PollAppSettings", "POLL_APP_SETTINGS"),
            ("HTTPSettings", "HTTP_SETTINGS"),
            ("MyHTTPSettings", "MY_HTTP_SETTINGS"),
            ("Poll_AppSettings", "POLL_APP_SETTINGS"),
            ("HTTP2Settings", "HTTP2_SETTINGS"),
        ):
            with self.subTest(name=name):
                cls = type(name, (ZeroSettings,), {"TOKEN": "default"})
                with self.settings(**{namespace + "__TOKEN": "configured"}):
                    self.assertEqual(cls.__namespace__, namespace)
                    self.assertEqual(cls().TOKEN, "configured")
                child = type("ChildSettings", (cls,), {})
                self.assertEqual(child.__namespace__, "CHILD_SETTINGS")

        class Parent(ZeroSettings):
            __namespace__ = "APP"

        class Child(Parent):
            pass

        self.assertEqual(Child.__namespace__, "APP")

    def test_values_methods_helpers_and_required_settings(self):
        class App(ZeroSettings):
            PAGE_SIZE = 10

            def LIMIT(self, value=5):
                """Maximum number of results."""
                return value * 2

            def TOKEN(self, value):
                """Supply the API token."""
                return self.normalize(value)

            def normalize(self, value):
                return value.strip()

        app = App(TOKEN=" secret ")
        self.assertEqual(app.PAGE_SIZE, 10)
        self.assertEqual(app.LIMIT, 10)
        self.assertEqual(app.TOKEN, "secret")
        self.assertEqual(app.normalize(" helper "), "helper")
        with self.assertRaisesMessage(
            ImproperlyConfigured, "APP__TOKEN is required. Supply the API token."
        ):
            App()
        with self.assertRaises(AttributeError):
            app.UNKNOWN

    def test_precedence_and_no_mutation(self):
        class App(ZeroSettings):
            TOKEN = "default"
            MODE = "default"
            TIMEOUT = 30
            OTHER = "default"

        configured = {"TOKEN": "dict", "MODE": "dict", "TIMEOUT": 10}
        overrides = {"TOKEN": "instance"}
        with self.settings(APP=configured, APP__TOKEN="prefixed", APP__MODE="prefixed"):
            app = App(**overrides)
            self.assertEqual(app.TOKEN, "instance")
            self.assertEqual(app.MODE, "prefixed")
            self.assertEqual(app.TIMEOUT, 10)
            self.assertEqual(app.OTHER, "default")
        self.assertEqual(configured, {"TOKEN": "dict", "MODE": "dict", "TIMEOUT": 10})
        self.assertEqual(overrides, {"TOKEN": "instance"})

    def test_falsy_values_override_defaults_and_satisfy_required_settings(self):
        class App(ZeroSettings):
            def VALUE(self, value):
                return value

        for value in (None, False, 0, "", [], {}, ()):
            for source in ("dictionary", "prefix", "instance"):
                with self.subTest(value=value, source=source):
                    configured = {"VALUE": value} if source == "dictionary" else {}
                    django = {"APP": configured}
                    if source == "prefix":
                        django["APP__VALUE"] = value
                    with self.settings(**django):
                        app = App(**({"VALUE": value} if source == "instance" else {}))
                        self.assertEqual(app.VALUE, value)

    def test_optional_none_and_mutable_factory(self):
        class App(ZeroSettings):
            def OPTIONS(self, value=None):
                return {} if value is None else dict(value)

        first, second = App(), App()
        first.OPTIONS["key"] = True
        self.assertEqual(second.OPTIONS, {})

    def test_strict_discovers_unknown_names_from_every_source(self):
        class App(ZeroSettings):
            TOKEN = "default"

        for source in ("dictionary", "prefix", "instance"):
            with self.subTest(source=source):
                django = {}
                overrides = {}
                if source == "dictionary":
                    django["APP"] = {"TYPO": 1}
                elif source == "prefix":
                    django["APP__TYPO"] = 1
                else:
                    overrides["TYPO"] = 1
                with self.settings(**django):
                    with self.assertRaisesMessage(ImproperlyConfigured, "APP__TYPO"):
                        App(**overrides)
                    self.assertEqual(App(strict=False, **overrides).TYPO, 1)

    def test_prefix_is_exact_and_does_not_read_environment(self):
        class App(ZeroSettings):
            TOKEN = "default"

        with self.settings(APPS__TYPO=1, APP_TOKEN="ignored"):
            with patch.dict("os.environ", {"APP__TOKEN": "environment"}):
                self.assertEqual(App().TOKEN, "default")

    def test_invalid_configuration_names_and_dictionary(self):
        class App(ZeroSettings):
            pass

        for name in ("lowercase", "_PRIVATE", "NESTED__VALUE", "", 1):
            with self.subTest(name=name):
                with self.settings(APP={name: True}):
                    with self.assertRaisesMessage(ImproperlyConfigured, "invalid setting name"):
                        App(strict=False)
        for value in (None, False, [], "invalid"):
            with self.subTest(value=value), self.settings(APP=value):
                with self.assertRaisesMessage(ImproperlyConfigured, "must be a dictionary"):
                    App()
        with self.settings(APP__=1):
            with self.assertRaisesMessage(ImproperlyConfigured, "invalid setting name"):
                App(strict=False)

    def test_constructor_only_accepts_keyword_strict_and_setting_overrides(self):
        class App(ZeroSettings):
            STRICT = "default"

        self.assertEqual(App(strict=True, STRICT="setting").STRICT, "setting")
        with self.assertRaisesMessage(TypeError, "strict must be boolean"):
            App(strict=1)
        with self.assertRaises(TypeError):
            App("APP", {})
        with self.assertRaises(ImproperlyConfigured):
            App(use_cache=True)

    def test_rejects_invalid_namespaces_at_class_creation(self):
        for namespace in ("", "lowercase", "APP__NESTED", "_APP", "APP-NAME", 1, None):
            with self.subTest(namespace=namespace), self.assertRaises(ValueError):
                type("App", (ZeroSettings,), {"__namespace__": namespace})
        with self.assertRaises(ValueError):
            type("App", (ZeroSettings,), {"NESTED__VALUE": 1})

    def test_rejects_invalid_setting_methods_at_class_creation(self):
        declarations = (
            lambda self: None,
            lambda self, wrong: None,
            lambda self, value, extra: None,
            lambda self, *value: None,
            lambda self, **value: None,
            lambda self, *, value: None,
            lambda self=None, value=1: None,
            staticmethod(lambda value: value),
            classmethod(lambda cls, value: value),
            property(lambda self: 1),
        )
        for declaration in declarations:
            with self.subTest(declaration=declaration), self.assertRaises(TypeError):
                type("App", (ZeroSettings,), {"VALUE": declaration})

        async def asynchronous(self, value=None):
            return value

        def generator(self, value=None):
            yield value

        for declaration in (asynchronous, generator):
            with self.assertRaises(TypeError):
                type("App", (ZeroSettings,), {"VALUE": declaration})
        with self.assertRaises(TypeError):
            type(
                "App", (ZeroSettings,), {"helper": ZeroSettings.resolve(lambda self, value: value)}
            )

    def test_rejects_async_generator_setting_methods_at_class_creation(self):
        async def generator(self, value=None):
            yield value

        with self.assertRaises(TypeError):
            type("App", (ZeroSettings,), {"VALUE": generator})

    def test_inheritance_replaces_entire_declarations(self):
        class Parent(ZeroSettings):
            KEEP = "parent"
            VALUE = "parent"

            @ZeroSettings.resolve
            @ZeroSettings.deprecated("Old backend.")
            def BACKEND(self, value="utils.TestClass"):
                return value

        class Child(Parent):
            def VALUE(self, value="child"):
                return value.upper()

            BACKEND = "plain string"

        class Grandchild(Child):
            VALUE = 3

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            child = Child(BACKEND="still plain")
        self.assertEqual(child.KEEP, "parent")
        self.assertEqual(child.VALUE, "CHILD")
        self.assertEqual(child.BACKEND, "still plain")
        self.assertEqual(Grandchild().VALUE, 3)
        self.assertIs(Parent().BACKEND, TestClass)
        self.assertEqual(caught, [])

    def test_multiple_inheritance_follows_python_mro(self):
        class Root(ZeroSettings):
            VALUE = "root"

        class Left(Root):
            pass

        class Right(Root):
            VALUE = "right"

        class Diamond(Left, Right):
            pass

        self.assertEqual(Diamond().VALUE, "right")
        self.assertEqual(Left().VALUE, "root")

    def test_all_settings_resolve_once_at_construction(self):
        calls = []

        class App(ZeroSettings):
            def FIRST(self, value=1):
                calls.append("first")
                return self.SECOND + value

            def SECOND(self, value=2):
                calls.append("second")
                return value

        app = App()
        self.assertCountEqual(calls, ["first", "second"])
        for _ in range(3):
            self.assertEqual(app.FIRST, 3)
            self.assertEqual(app.SECOND, 2)
        self.assertEqual(len(calls), 2)
        self.assertEqual(app.__dict__["FIRST"], 3)
        App()
        self.assertEqual(len(calls), 4)

    def test_dependencies_can_use_values_extras_and_resolved_imports(self):
        class App(ZeroSettings):
            def VALUE(self, value=1):
                return self.SIZE + self.EXTRA + self.BACKEND().test_method_0().count("test") + value

            SIZE = 2

            @ZeroSettings.resolve
            def BACKEND(self, value="utils.TestClass"):
                return value

        self.assertEqual(App(strict=False, EXTRA=3).VALUE, 7)

    def test_circular_dependencies_report_chain(self):
        class App(ZeroSettings):
            def FIRST(self, value=None):
                return self.SECOND

            def SECOND(self, value=None):
                return self.FIRST

        with self.assertRaisesMessage(
            ImproperlyConfigured, "APP__FIRST -> APP__SECOND -> APP__FIRST"
        ):
            App()

        class Direct(ZeroSettings):
            def VALUE(self, value=None):
                return self.VALUE

        with self.assertRaisesMessage(ImproperlyConfigured, "DIRECT__VALUE -> DIRECT__VALUE"):
            Direct()

    def test_getter_exceptions_are_preserved(self):
        failure = ValueError("Invalid limit")

        class App(ZeroSettings):
            def LIMIT(self, value=5):
                raise failure

        with self.assertRaises(ValueError) as caught:
            App()
        self.assertIs(caught.exception, failure)
        self.assertEqual(str(caught.exception), "APP__LIMIT Invalid limit")

    def test_getter_errors_identify_the_failing_dependency_without_repeated_prefixes(self):
        failure = ValueError("must be an int")

        class Polls(ZeroSettings):
            def TOTAL(self, value=1):
                return self.LIMIT

            def LIMIT(self, value=5):
                raise failure

        for lazy, strict in ((False, True), (True, True), (False, False), (True, False)):
            with self.subTest(lazy=lazy, strict=strict):
                for _ in range(2):
                    with self.assertRaises(ValueError) as caught:
                        app = Polls(lazy=lazy, strict=strict)
                        _ = app.TOTAL
                    self.assertIs(caught.exception, failure)
                    self.assertEqual(str(caught.exception), "POLLS__LIMIT must be an int")

    def test_reused_getter_exception_identifies_each_failing_setting(self):
        for lazy in (False, True):
            for strict in (False, True):
                with self.subTest(lazy=lazy, strict=strict):
                    failure = ValueError("Invalid value")

                    class First(ZeroSettings):
                        def VALUE(self, value=1):
                            raise failure

                    class Second(ZeroSettings):
                        def VALUE(self, value=1):
                            raise failure

                    for cls, namespace in ((First, "FIRST"), (Second, "SECOND")):
                        with self.assertRaises(ValueError) as caught:
                            app = cls(lazy=lazy, strict=strict)
                            _ = app.VALUE
                        self.assertIs(caught.exception, failure)
                        self.assertEqual(str(caught.exception), namespace + "__VALUE Invalid value")

    def test_cross_instance_dependency_errors_keep_context_and_original_arguments_on_retry(self):
        for lazy in (False, True):
            for strict in (False, True):
                with self.subTest(lazy=lazy, strict=strict):
                    failure = ValueError("Invalid value", "detail")
                    original_message = str(failure)

                    class Dependency(ZeroSettings):
                        def VALUE(self, value=1):
                            raise failure

                    dependency = Dependency(lazy=True, strict=strict)

                    class App(ZeroSettings):
                        def VALUE(self, value=1):
                            return dependency.VALUE

                    for _ in range(2):
                        with self.assertRaises(ValueError) as caught:
                            app = App(lazy=lazy, strict=strict)
                            _ = app.VALUE
                        self.assertIs(caught.exception, failure)
                        self.assertEqual(
                            failure.args, ("DEPENDENCY__VALUE " + original_message, "detail")
                        )

    def test_dependency_errors_keep_the_dependency_name_first(self):
        class Polls(ZeroSettings):
            def TOTAL(self, value=None):
                return self.LIMIT

            def LIMIT(self, value: int):
                return value

        for lazy in (False, True):
            for overrides, message in (
                ({}, "POLLS__LIMIT is required."),
                ({"LIMIT": "bad"}, "POLLS__LIMIT expected int, received str."),
            ):
                with self.subTest(lazy=lazy, overrides=overrides):
                    with self.assertRaises(ImproperlyConfigured) as caught:
                        app = Polls(lazy=lazy, **overrides)
                        _ = app.TOTAL
                    self.assertEqual(str(caught.exception), message)

    def test_instances_are_snapshots_and_new_instances_read_current_django_settings(self):
        class App(ZeroSettings):
            VALUE = 1

        original = App()
        with self.settings(APP={"VALUE": 2}):
            changed = App()
            self.assertEqual(changed.VALUE, 2)
            self.assertEqual(original.VALUE, 1)
            with self.settings(APP__VALUE=3):
                self.assertEqual(App().VALUE, 3)
                self.assertEqual(App(VALUE=4).VALUE, 4)
            self.assertEqual(App().VALUE, 2)
        self.assertEqual(changed.VALUE, 2)
        self.assertEqual(App().VALUE, 1)

    def test_factory_cache_is_caller_owned(self):
        class App(ZeroSettings):
            VALUE = 1

        @lru_cache(maxsize=1)
        def get_settings():
            return App()

        original = get_settings()
        with self.settings(APP__VALUE=2):
            self.assertIs(get_settings(), original)
            get_settings.cache_clear()
            self.assertEqual(get_settings().VALUE, 2)
        get_settings.cache_clear()
        self.assertEqual(get_settings().VALUE, 1)

    def test_resolve_runs_after_getter_and_only_during_construction(self):
        calls = []

        class App(ZeroSettings):
            @ZeroSettings.resolve
            def BACKEND(self, value="TestClass"):
                calls.append(value)
                return "utils." + value

        with patch("zero_settings.settings.import_string", return_value=TestClass) as importer:
            app = App()
            self.assertEqual(calls, ["TestClass"])
            for _ in range(3):
                self.assertIs(app.BACKEND, TestClass)
            importer.assert_called_once_with("utils.TestClass")
            App()
            self.assertEqual(importer.call_count, 2)

    def test_resolve_collections_none_and_existing_objects(self):
        class App(ZeroSettings):
            @ZeroSettings.resolve
            def VALUE(self, value=None):
                return value

        for value, expected in (
            (None, None),
            (TestClass, TestClass),
            ("utils.TestClass", TestClass),
            (["utils.test_method_1", "utils.test_method_2"], [test_method_1, test_method_2]),
            (("utils.test_method_1",), [test_method_1]),
            ([test_method_1, "utils.test_method_2"], [test_method_1, test_method_2]),
        ):
            with self.subTest(value=value):
                self.assertEqual(App(VALUE=value).VALUE, expected)

    def test_import_errors_have_context_and_original_cause(self):
        class App(ZeroSettings):
            @ZeroSettings.resolve
            def BACKEND(self, value="utils.MissingClass"):
                return value

        with self.assertRaisesMessage(ImportError, "APP__BACKEND") as caught:
            App()
        self.assertIsInstance(caught.exception.__cause__, ImportError)
        self.assertIn("utils.MissingClass", str(caught.exception))

    def test_deprecation_warns_only_for_explicit_configuration(self):
        class App(ZeroSettings):
            @ZeroSettings.deprecated("Use TOKEN instead.")
            def OLD_TOKEN(self, value="default"):
                return value

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            app = App()
            self.assertEqual(app.OLD_TOKEN, "default")
        self.assertEqual(caught, [])
        for source in ("dictionary", "prefix", "instance"):
            with self.subTest(source=source):
                django = {"APP": {"OLD_TOKEN": "configured"}} if source == "dictionary" else {}
                if source == "prefix":
                    django["APP__OLD_TOKEN"] = "configured"
                with self.settings(**django), warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    app = App(**({"OLD_TOKEN": "configured"} if source == "instance" else {}))
                    self.assertEqual(app.OLD_TOKEN, "configured")
                    self.assertEqual(app.OLD_TOKEN, "configured")
                self.assertEqual(len(caught), 1)
                self.assertIs(caught[0].category, FutureWarning)
                self.assertIn("APP__OLD_TOKEN Use TOKEN instead.", str(caught[0].message))

    def test_warning_location_and_order_are_preserved_before_retirement_failure(self):
        class App(ZeroSettings):
            @ZeroSettings.deprecated("Use VALUE instead.")
            def OLD(self, value=1):
                raise AssertionError("Methods must wait until deprecations are checked")

            @ZeroSettings.deprecated("Removed.", fail=True)
            def RETIRED(self, value=None):
                raise AssertionError("Retired method must never run")

        def construct():
            App(OLD=1, RETIRED=1)

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            with self.assertRaisesMessage(ImproperlyConfigured, "APP__RETIRED Removed."):
                construct()
        self.assertEqual(len(caught), 1)
        self.assertIs(caught[0].category, FutureWarning)
        self.assertEqual(str(caught[0].message), "APP__OLD Use VALUE instead.")
        self.assertEqual(caught[0].filename, __file__)
        self.assertEqual(caught[0].lineno, construct.__code__.co_firstlineno + 1)

    def test_warning_promoted_to_error_stops_before_getters_and_imports(self):
        calls = []

        class App(ZeroSettings):
            @ZeroSettings.resolve
            def BACKEND(self, value="utils.TestClass"):
                calls.append("backend")
                return value

            @ZeroSettings.deprecated("Use VALUE instead.")
            def OLD(self, value=1):
                calls.append("old")
                return value

        for lazy in (False, True):
            for strict in (False, True):
                with self.subTest(lazy=lazy, strict=strict):
                    with warnings.catch_warnings(), patch(
                        "zero_settings.settings.import_string"
                    ) as importer:
                        warnings.simplefilter("error", FutureWarning)
                        with self.assertRaisesMessage(FutureWarning, "APP__OLD Use VALUE instead."):
                            App(lazy=lazy, strict=strict, OLD=2)
                        importer.assert_not_called()
                    self.assertEqual(calls, [])

    def test_active_setting_depending_on_retired_setting_preserves_error_context(self):
        for policy in ({"fail": True}, {"removed_in": "3.0.0"}):
            for lazy in (False, True):
                for strict in (False, True):
                    with self.subTest(policy=policy, lazy=lazy, strict=strict):
                        calls = []

                        class App(ZeroSettings):
                            __version__ = "3.0.0"

                            def VALUE(self, value=None):
                                calls.append("value")
                                return self.OLD

                            @ZeroSettings.deprecated("Use VALUE instead.", **policy)
                            def OLD(self, value=1):
                                calls.append("old")
                                return value

                        with self.assertRaises(AttributeError) as caught:
                            app = App(lazy=lazy, strict=strict)
                            _ = app.VALUE
                        expected = "APP__OLD "
                        if "removed_in" in policy:
                            expected += "was removed in 3.0.0. "
                        self.assertEqual(str(caught.exception), expected + "Use VALUE instead.")
                        self.assertEqual(calls, ["value"])

    def test_failed_deprecation_never_runs_getter_and_hides_attribute(self):
        class App(ZeroSettings):
            @ZeroSettings.deprecated("Use TOKEN instead.", fail=True)
            @ZeroSettings.resolve
            def OLD_TOKEN(self, value):
                raise AssertionError("Retired getter must not run")

        app = App()
        with self.assertRaisesMessage(AttributeError, "Use TOKEN instead."):
            _ = app.OLD_TOKEN
        for strict in (True, False):
            with self.subTest(strict=strict):
                with self.assertRaisesMessage(ImproperlyConfigured, "Use TOKEN instead."):
                    App(strict=strict, OLD_TOKEN=None)
        with self.settings(APP__OLD_TOKEN="configured"):
            with self.assertRaises(ImproperlyConfigured):
                App()

    def test_decorators_stack_in_either_order(self):
        class App(ZeroSettings):
            @ZeroSettings.resolve
            @ZeroSettings.deprecated("Use BACKEND instead.")
            def FIRST(self, value="utils.TestClass"):
                return value

            @ZeroSettings.deprecated("Use BACKEND instead.")
            @ZeroSettings.resolve
            def SECOND(self, value="utils.TestClass"):
                return value

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            app = App(FIRST="utils.TestClass", SECOND="utils.TestClass")
            self.assertIs(app.FIRST, TestClass)
            self.assertIs(app.SECOND, TestClass)
        self.assertEqual(len(caught), 2)

    def test_decorator_arguments_are_checked(self):
        for message, error in (
            (None, TypeError),
            (1, TypeError),
            ("", ValueError),
            (" ", ValueError),
        ):
            with self.subTest(message=message), self.assertRaises(error):
                ZeroSettings.deprecated(message)
        with self.assertRaises(TypeError):
            ZeroSettings.deprecated("Migration", fail=1)
        with self.assertRaises(TypeError):
            ZeroSettings.resolve(1)
        with self.assertRaises(TypeError):
            ZeroSettings.deprecated("Migration")(1)
