import warnings
from itertools import product

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from zero_settings import ZeroSettings
from zero_settings._versions import Version


class TestSemanticVersions(SimpleTestCase):
    def test_valid_semver_strings(self):
        for value in (
            "0.0.0",
            "1.2.3",
            "2028.0.0",
            "1.0.0-alpha",
            "1.0.0-alpha.1",
            "1.0.0-0.3.7",
            "1.0.0-x.7.z.92",
            "1.0.0-x-y-z.--",
            "1.0.0-01a",
            "1.0.0+001",
            "1.0.0+20130313144700",
            "1.0.0-beta+exp.sha.5114f85",
            "1.0.0+21AF26D3----117B344092BD",
        ):
            with self.subTest(value=value):
                self.assertEqual(Version.parse(value).text, value)

    def test_invalid_semver_strings_and_types(self):
        for value in (
            "",
            "1",
            "1.2",
            "1.2.3.4",
            "v1.2.3",
            " 1.2.3",
            "1.2.3 ",
            "1.2.3\n",
            "01.2.3",
            "1.02.3",
            "1.2.03",
            "-1.2.3",
            "1.2.3rc1",
            "1.2.3-",
            "1.2.3+",
            "1.2.3-01",
            "1.2.3-a.01",
            "1.2.3-a..b",
            "1.2.3+one..two",
            "1.2.3+a+b",
            "1.2.3-alpha_beta",
            "1.2.3+build_1",
            "１.2.3",
            "1.2.3-é",
        ):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Version.parse(value)
        for value in (None, 1, 2.4, True, (1, 2, 3)):
            with self.subTest(value=value), self.assertRaises(TypeError):
                Version.parse(value)

    def test_numeric_and_prerelease_precedence(self):
        values = [
            "0.9.9",
            "1.0.0-alpha",
            "1.0.0-alpha.1",
            "1.0.0-alpha.beta",
            "1.0.0-beta",
            "1.0.0-beta.2",
            "1.0.0-beta.11",
            "1.0.0-rc.1",
            "1.0.0",
            "1.0.1",
            "1.9.0",
            "1.10.0",
            "2.0.0",
            "10.0.0",
        ]
        versions = [Version.parse(value) for value in values]
        self.assertEqual(sorted(reversed(versions)), versions)
        for left, right in zip(versions, versions[1:]):
            self.assertLess(left, right)
            self.assertLessEqual(left, right)
            self.assertGreater(right, left)
            self.assertNotEqual(left, right)
        self.assertLess(Version.parse("1.0.0-9"), Version.parse("1.0.0-A"))
        self.assertLess(Version.parse("1.0.0-A"), Version.parse("1.0.0-a"))

    def test_build_metadata_does_not_change_precedence_or_equality(self):
        first = Version.parse("1.2.3+build.1")
        second = Version.parse("1.2.3+build.2")
        self.assertEqual(first, second)
        self.assertEqual(hash(first), hash(second))
        self.assertFalse(first < second)
        self.assertFalse(first > second)
        self.assertEqual(Version.parse("1.2.3-alpha+x"), Version.parse("1.2.3-alpha+y"))

    def test_long_numeric_identifiers_do_not_require_integer_conversion(self):
        digits = "9" * 5000
        self.assertGreater(Version.parse(digits + ".0.0"), Version.parse("10.0.0"))
        self.assertGreater(Version.parse("1.0.0-" + digits), Version.parse("1.0.0-10"))


class TestVersionedSettings(SimpleTestCase):
    def test_literal_and_property_versions_are_materialized_once(self):
        class Literal(ZeroSettings):
            __version__ = "2.4.0+build.7"

        self.assertEqual(Literal.__version__, "2.4.0+build.7")
        self.assertEqual(Literal().__version__, "2.4.0+build.7")
        calls = []
        current = ["2.4.0"]

        class App(ZeroSettings):
            @property
            def __version__(self) -> str:
                calls.append(current[0])
                return current[0]

        self.assertIsInstance(App.__version__, property)
        first = App(lazy=True, strict=False)
        current[0] = "3.0.0"
        self.assertEqual(first.__version__, "2.4.0")
        self.assertEqual(first.__version__, "2.4.0")
        self.assertEqual(App().__version__, "3.0.0")
        self.assertEqual(calls, ["2.4.0", "3.0.0"])

    def test_invalid_version_declaration_shapes_are_rejected(self):
        def method(self):
            return "1.0.0"

        async def asynchronous(self):
            return "1.0.0"

        def generator(self):
            yield "1.0.0"

        for declaration in (
            None,
            1,
            True,
            (1, 0, 0),
            method,
            staticmethod(method),
            classmethod(method),
            property(),
            property(method, lambda self, value: None),
            property(method, fdel=lambda self: None),
            property(asynchronous),
            property(generator),
            property(lambda self, other=None: "1.0.0"),
        ):
            with self.subTest(declaration=declaration), self.assertRaises(TypeError):
                type("App", (ZeroSettings,), {"__version__": declaration})

    def test_async_generator_version_property_is_rejected_at_class_creation(self):
        async def generator(self):
            yield "1.0.0"

        with self.assertRaises(TypeError):
            type("App", (ZeroSettings,), {"__version__": property(generator)})

    def test_invalid_runtime_versions_fail_with_every_flag_combination(self):
        for strict, lazy in product((False, True), repeat=2):
            for value in ("2.4", "v2.4.0", "01.0.0", "1.0.0-01", "1.0.0 "):
                with self.subTest(strict=strict, lazy=lazy, value=value):
                    cls = type("App", (ZeroSettings,), {"__version__": value})
                    with self.assertRaisesMessage(
                        ImproperlyConfigured, "APP.__version__ must be a valid SemVer string."
                    ):
                        cls(strict=strict, lazy=lazy)
            for value in (None, 2.4, True, (2, 4, 0), "invalid"):
                with self.subTest(strict=strict, lazy=lazy, property_value=value):

                    class App(ZeroSettings):
                        @property
                        def __version__(self):
                            return value

                    with self.assertRaises(ImproperlyConfigured):
                        App(strict=strict, lazy=lazy)

    def test_version_property_exceptions_are_preserved(self):
        failure = RuntimeError("Cannot determine version")

        class App(ZeroSettings):
            @property
            def __version__(self):
                raise failure

        with self.assertRaises(RuntimeError) as caught:
            App(lazy=True)
        self.assertIs(caught.exception, failure)

    def test_version_property_cannot_read_settings_or_itself(self):
        calls = []

        class App(ZeroSettings):
            @property
            def __version__(self):
                return self.VALUE

            def VALUE(self, value="2.4.0"):
                calls.append(value)
                return value

        with self.assertRaisesMessage(
            ImproperlyConfigured, "APP.__version__ cannot depend on setting 'APP__VALUE'."
        ):
            App(lazy=True, strict=False)
        self.assertEqual(calls, [])

        class Recursive(ZeroSettings):
            @property
            def __version__(self):
                return self.__version__

        with self.assertRaisesMessage(
            ImproperlyConfigured, "not available during version resolution"
        ):
            Recursive()

    def test_version_is_required_for_any_boundary_even_without_configuration(self):
        for boundaries in (
            {"since": "2.3.0"},
            {"removed_in": "3.0.0"},
            {"since": "2.3.0", "removed_in": "3.0.0"},
        ):
            for strict, lazy in product((False, True), repeat=2):
                with self.subTest(boundaries=boundaries, strict=strict, lazy=lazy):

                    class App(ZeroSettings):
                        @ZeroSettings.deprecated("Use VALUE instead.", **boundaries)
                        def OLD(self, value=1):
                            return value

                    with self.assertRaisesMessage(
                        ImproperlyConfigured,
                        "APP.__version__ is required for versioned deprecations.",
                    ):
                        App(strict=strict, lazy=lazy)

    def test_unversioned_deprecations_do_not_require_class_versions(self):
        class App(ZeroSettings):
            @ZeroSettings.deprecated("Use VALUE instead.")
            def OLD(self, value=1):
                return value

        with self.assertWarnsMessage(FutureWarning, "APP__OLD Use VALUE instead."):
            app = App(OLD=2)
        self.assertEqual(app.OLD, 2)
        self.assertFalse(hasattr(app, "__version__"))

    def test_version_boundaries_across_flags_and_configuration_sources(self):
        for version, strict, lazy, source in product(
            ("2.2.9", "2.3.0", "2.9.9", "3.0.0-rc.1", "3.0.0", "3.1.0"),
            (False, True),
            (False, True),
            ("dictionary", "prefix", "keyword"),
        ):
            with self.subTest(version=version, strict=strict, lazy=lazy, source=source):
                calls = []

                class App(ZeroSettings):
                    __version__ = version

                    @ZeroSettings.deprecated(
                        "Use VALUE instead.", since="2.3.0", removed_in="3.0.0"
                    )
                    def OLD(self, value: int = 1):
                        calls.append(value)
                        return value

                django = {"APP": {"OLD": 2}} if source == "dictionary" else {}
                if source == "prefix":
                    django["APP__OLD"] = 2
                overrides = {"OLD": 2} if source == "keyword" else {}
                with self.settings(**django), warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    if Version.parse(version) >= Version.parse("3.0.0"):
                        with self.assertRaisesMessage(
                            ImproperlyConfigured,
                            "APP__OLD was removed in 3.0.0. Use VALUE instead.",
                        ):
                            App(strict=strict, lazy=lazy, **overrides)
                        self.assertEqual(calls, [])
                    else:
                        app = App(strict=strict, lazy=lazy, **overrides)
                        should_warn = version != "2.2.9"
                        self.assertEqual(len(caught), int(should_warn))
                        if should_warn:
                            self.assertIs(caught[0].category, FutureWarning)
                            self.assertEqual(
                                str(caught[0].message),
                                "APP__OLD is deprecated since 2.3.0 and will be removed in 3.0.0. "
                                "Use VALUE instead.",
                            )
                        self.assertEqual(calls, [] if lazy else [2])
                        self.assertEqual(app.OLD, 2)
                        self.assertEqual(app.OLD, 2)
                        self.assertEqual(calls, [2])

    def test_unconfigured_settings_never_warn_and_retired_attributes_are_hidden(self):
        for version, strict, lazy in product(
            ("2.2.0", "2.4.0", "3.0.0"), (False, True), (False, True)
        ):
            with self.subTest(version=version, strict=strict, lazy=lazy):
                calls = []

                class App(ZeroSettings):
                    __version__ = version

                    @ZeroSettings.deprecated("Use VALUE.", since="2.3.0", removed_in="3.0.0")
                    def OLD(self, value=1):
                        calls.append(value)
                        return value

                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    app = App(strict=strict, lazy=lazy)
                    if version == "3.0.0":
                        with self.assertRaisesMessage(AttributeError, "was removed in 3.0.0"):
                            _ = app.OLD
                        self.assertEqual(calls, [])
                    else:
                        self.assertEqual(app.OLD, 1)
                    self.assertEqual(caught, [])

    def test_optional_boundaries_and_immediate_failure(self):
        for options, version, expected in (
            ({"since": "2.3.0"}, "2.2.0", "active"),
            ({"since": "2.3.0"}, "8.0.0", "warning"),
            ({"removed_in": "3.0.0"}, "2.0.0", "warning"),
            ({"removed_in": "3.0.0"}, "3.0.0", "removed"),
            ({"since": "9.0.0", "fail": True}, "2.0.0", "removed"),
            ({"fail": True}, "2.0.0", "removed"),
        ):
            with self.subTest(options=options, version=version):

                class App(ZeroSettings):
                    __version__ = version

                    @ZeroSettings.deprecated("Migrate now.", **options)
                    def OLD(self, value=1):
                        return value

                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    if expected == "removed":
                        with self.assertRaises(ImproperlyConfigured):
                            App(lazy=True, strict=False, OLD=1)
                        with self.assertRaises(AttributeError):
                            _ = App(lazy=True).OLD
                    else:
                        self.assertEqual(App(lazy=True, OLD=1).OLD, 1)
                        self.assertEqual(len(caught), int(expected == "warning"))

    def test_prerelease_boundaries_and_build_metadata(self):
        for version, expected in (
            ("2.3.0-alpha", "active"),
            ("2.3.0-rc.1+build.1", "warning"),
            ("2.3.0", "warning"),
            ("3.0.0-beta.1", "warning"),
            ("3.0.0-beta.2+build.1", "removed"),
            ("3.0.0", "removed"),
        ):
            with self.subTest(version=version):

                class App(ZeroSettings):
                    __version__ = version

                    @ZeroSettings.deprecated(
                        "Migrate.", since="2.3.0-rc.1", removed_in="3.0.0-beta.2"
                    )
                    def OLD(self, value=1):
                        return value

                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    if expected == "removed":
                        with self.assertRaises(ImproperlyConfigured):
                            App(OLD=1)
                    else:
                        App(OLD=1)
                        self.assertEqual(len(caught), int(expected == "warning"))

    def test_property_versions_produce_independent_retirement_decisions(self):
        current = ["2.4.0"]
        calls = []

        class App(ZeroSettings):
            @property
            def __version__(self):
                calls.append(current[0])
                return current[0]

            @ZeroSettings.deprecated("Use VALUE.", since="2.3.0", removed_in="3.0.0")
            def OLD(self, value=1):
                return value

        first = App(lazy=True)
        current[0] = "3.0.0"
        second = App(lazy=True)
        self.assertEqual(first.OLD, 1)
        with self.assertRaises(AttributeError):
            _ = second.OLD
        self.assertEqual(first.__version__, "2.4.0")
        self.assertEqual(second.__version__, "3.0.0")
        self.assertEqual(calls, ["2.4.0", "3.0.0"])

    def test_inheritance_uses_concrete_class_versions_without_mutating_declarations(self):
        class Parent(ZeroSettings):
            __version__ = "2.4.0"

            @ZeroSettings.deprecated("Use VALUE.", since="2.3.0", removed_in="3.0.0")
            def OLD(self, value=1):
                return value

        class Child(Parent):
            __version__ = "3.0.0"

        class Grandchild(Child):
            __version__ = "2.4.0"

        with self.assertRaises(AttributeError):
            _ = Child().OLD
        self.assertEqual(Parent().OLD, 1)
        self.assertEqual(Grandchild().OLD, 1)
        self.assertEqual(Parent.__version__, "2.4.0")

        class PropertyChild(Parent):
            @property
            def __version__(self):
                return "3.0.0"

        class InheritedProperty(PropertyChild):
            pass

        class RestoredLiteral(PropertyChild):
            __version__ = "2.4.0"

        with self.assertRaises(AttributeError):
            _ = InheritedProperty().OLD
        self.assertEqual(RestoredLiteral().OLD, 1)
        self.assertIsInstance(PropertyChild.__version__, property)

        class Root(ZeroSettings):
            __version__ = "1.0.0"

        class Left(Root):
            pass

        class Right(Root):
            __version__ = "2.0.0"

        class Diamond(Left, Right):
            pass

        self.assertEqual(Diamond().__version__, "2.0.0")

        class Mixin:
            __version__ = "4.0.0"

        class Mixed(Mixin, ZeroSettings):
            pass

        self.assertEqual(Mixed().__version__, "4.0.0")

    def test_retired_getters_imports_and_annotation_resolution_are_never_run(self):
        class App(ZeroSettings):
            __version__ = "3.0.0"

            @ZeroSettings.resolve
            @ZeroSettings.deprecated("Use BACKEND.", since="2.0.0", removed_in="3.0.0")
            def OLD(self, value: "UnavailableInputType"):  # noqa: F821
                raise AssertionError("Retired method must never run")

        App()
        App(lazy=True, strict=False)
        with self.assertRaisesMessage(ImproperlyConfigured, "was removed in 3.0.0"):
            App(lazy=True, OLD="missing.module")

    def test_available_getters_can_resolve_imports_in_both_decorator_orders(self):
        class App(ZeroSettings):
            __version__ = "2.0.0"

            @ZeroSettings.resolve
            @ZeroSettings.deprecated("Use BACKEND.", since="3.0.0")
            def FIRST(self, value="builtins.list"):
                return value

            @ZeroSettings.deprecated("Use BACKEND.", since="3.0.0")
            @ZeroSettings.resolve
            def SECOND(self, value="builtins.tuple"):
                return value

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            app = App(FIRST="builtins.list", SECOND="builtins.tuple")
        self.assertIs(app.FIRST, list)
        self.assertIs(app.SECOND, tuple)
        self.assertEqual(caught, [])

    def test_invalid_deprecation_boundaries_and_conflicts(self):
        for options, exception in (
            ({"since": 1}, TypeError),
            ({"removed_in": False}, TypeError),
            ({"since": "2.4"}, ValueError),
            ({"removed_in": "v3.0.0"}, ValueError),
            ({"since": "3.0.0", "removed_in": "2.0.0"}, ValueError),
            ({"since": "3.0.0", "removed_in": "3.0.0"}, ValueError),
            ({"since": "3.0.0+one", "removed_in": "3.0.0+two"}, ValueError),
            ({"fail": True, "removed_in": "3.0.0"}, ValueError),
        ):
            with self.subTest(options=options), self.assertRaises(exception):
                ZeroSettings.deprecated("Migrate.", **options)
