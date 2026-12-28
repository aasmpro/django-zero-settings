import warnings
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from threading import Event
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from typed_fixtures import UnresolvedSettings
from utils import TestClass
from zero_settings import ZeroSettings


class TestLazySettings(SimpleTestCase):
    def test_only_accessed_settings_resolve_once(self):
        calls = []

        class App(ZeroSettings):
            PAGE_SIZE: int = 10

            def FIRST(self, value: int = 1):
                calls.append("first")
                return value * 2

            def SECOND(self, value: int = 2):
                calls.append("second")
                return value * 3

        app = App(lazy=True)
        self.assertEqual(calls, [])
        self.assertEqual(app.FIRST, 2)
        self.assertEqual(app.FIRST, 2)
        self.assertEqual(calls, ["first"])
        self.assertEqual(app.SECOND, 6)
        self.assertEqual(calls, ["first", "second"])
        self.assertEqual(app.PAGE_SIZE, 10)
        with patch("zero_settings.settings.check_type", side_effect=AssertionError("rechecked")):
            self.assertEqual(app.PAGE_SIZE, 10)
            self.assertEqual(app.FIRST, 2)
            self.assertEqual(app.SECOND, 6)
        self.assertNotIn("_resolution", vars(app))

    def test_default_and_explicit_eager_modes_still_resolve_all_settings(self):
        for options in ({}, {"lazy": False}):
            calls = []

            class App(ZeroSettings):
                def VALUE(self, value=1):
                    calls.append(value)
                    return value

            app = App(**options)
            self.assertEqual(calls, [1])
            self.assertEqual(app.VALUE, 1)
            self.assertNotIn("_resolution", vars(app))

    def test_input_types_are_checked_on_access_before_getters(self):
        calls = []

        class App(ZeroSettings):
            PAGE_SIZE: int = "invalid default"

            def VALUE(self, value: int = 5):
                calls.append(value)
                return value

        app = App(lazy=True, VALUE="invalid input")
        with self.assertRaisesMessage(
            ImproperlyConfigured, "APP__VALUE expected int, received str"
        ):
            _ = app.VALUE
        with self.assertRaisesMessage(ImproperlyConfigured, "APP__PAGE_SIZE expected int"):
            _ = app.PAGE_SIZE
        self.assertEqual(calls, [])
        self.assertEqual(UnresolvedSettings(lazy=True, strict=False).VALUE, 1)
        unresolved = UnresolvedSettings(lazy=True)
        with self.assertRaisesMessage(ImproperlyConfigured, "could not resolve type annotation"):
            _ = unresolved.VALUE

    def test_missing_required_settings_fail_on_access_and_keep_documentation(self):
        class App(ZeroSettings):
            def TOKEN(self, value: str):
                """Supply the API token."""
                return value

        app = App(lazy=True)
        for _ in range(2):
            with self.assertRaisesMessage(ImproperlyConfigured, "Supply the API token."):
                _ = app.TOKEN
        self.assertEqual(App(lazy=True, TOKEN="secret").TOKEN, "secret")

    def test_strict_false_keeps_methods_and_raw_extra_values(self):
        class App(ZeroSettings):
            PAGE_SIZE: int = 10

            def VALUE(self, value: int = 1):
                return int(value)

        app = App(lazy=True, strict=False, PAGE_SIZE="large", VALUE="20", EXTRA=True)
        self.assertEqual(app.EXTRA, True)
        self.assertEqual(app.PAGE_SIZE, "large")
        self.assertEqual(app.VALUE, 20)
        invalid = App(lazy=True, strict=False, VALUE="bad")
        with self.assertRaises(ValueError):
            _ = invalid.VALUE

    def test_constructor_controls_and_configuration_structure_are_checked_immediately(self):
        class App(ZeroSettings):
            LAZY = "default"

        self.assertEqual(App(lazy=True, LAZY="setting").LAZY, "setting")
        for value in (None, 0, 1, "yes"):
            with self.subTest(value=value), self.assertRaisesMessage(
                TypeError, "lazy must be boolean"
            ):
                App(lazy=value)
        with self.assertRaisesMessage(TypeError, "strict must be boolean"):
            App(lazy=True, strict=1)
        with self.assertRaisesMessage(ImproperlyConfigured, "is unknown"):
            App(lazy=True, TYPO=1)
        with self.settings(APP__TYPO=1):
            with self.assertRaisesMessage(ImproperlyConfigured, "is unknown"):
                App(lazy=True)
        with self.settings(APP={"TYPO": 1}):
            with self.assertRaisesMessage(ImproperlyConfigured, "is unknown"):
                App(lazy=True)
        with self.settings(APP=[]):
            with self.assertRaisesMessage(ImproperlyConfigured, "must be a dictionary"):
                App(lazy=True)
        with self.assertRaisesMessage(ImproperlyConfigured, "invalid setting name"):
            App(lazy=True, strict=False, lowercase=1)

    def test_captured_configuration_survives_nested_django_overrides(self):
        class App(ZeroSettings):
            VALUE: int = 1

        original = App(lazy=True)
        with self.settings(APP={"VALUE": 2}):
            dictionary = App(lazy=True)
            with self.settings(APP__VALUE=3):
                prefixed = App(lazy=True)
                overridden = App(lazy=True, VALUE=4)
                self.assertEqual(original.VALUE, 1)
                self.assertEqual(dictionary.VALUE, 2)
        self.assertEqual(prefixed.VALUE, 3)
        self.assertEqual(overridden.VALUE, 4)
        self.assertEqual(App(lazy=True).VALUE, 1)

    def test_snapshot_is_shallow_and_source_dictionaries_are_not_updated(self):
        class App(ZeroSettings):
            VALUE = 1
            OPTIONS = None

        nested = [1]
        configured = {"VALUE": 2, "OPTIONS": nested}
        with self.settings(APP=configured):
            app = App(lazy=True)
            overridden = App(lazy=True, VALUE=3)
            self.assertEqual(configured["VALUE"], 2)
            configured["VALUE"] = 20
            nested.append(2)
        self.assertEqual(app.VALUE, 2)
        self.assertEqual(overridden.VALUE, 3)
        self.assertIs(app.OPTIONS, nested)
        self.assertEqual(app.OPTIONS, [1, 2])

    def test_imports_wait_for_access_then_return_stored_objects(self):
        calls = []

        class App(ZeroSettings):
            @ZeroSettings.resolve
            def BACKEND(self, value: str = "TestClass"):
                calls.append(value)
                return "utils." + value

        with patch("zero_settings.settings.import_string", return_value=TestClass) as importer:
            app = App(lazy=True)
            self.assertEqual(calls, [])
            importer.assert_not_called()
            self.assertIs(app.BACKEND, TestClass)
            self.assertIs(app.BACKEND, TestClass)
            self.assertEqual(calls, ["TestClass"])
            importer.assert_called_once_with("utils.TestClass")
            fresh = App(lazy=True)
            self.assertEqual(importer.call_count, 1)
            self.assertIs(fresh.BACKEND, TestClass)
            self.assertEqual(importer.call_count, 2)

    def test_import_failure_is_retried_without_recomputing_other_settings(self):
        class App(ZeroSettings):
            OTHER = 1

            @ZeroSettings.resolve
            def BACKEND(self, value="utils.TestClass"):
                return value

        with patch(
            "zero_settings.settings.import_string",
            side_effect=[ImportError("not ready"), TestClass],
        ) as importer:
            app = App(lazy=True)
            self.assertEqual(app.OTHER, 1)
            with self.assertRaisesMessage(ImportError, "APP__BACKEND"):
                _ = app.BACKEND
            self.assertEqual(app.OTHER, 1)
            self.assertIs(app.BACKEND, TestClass)
            self.assertIs(app.BACKEND, TestClass)
            self.assertEqual(importer.call_count, 2)

    def test_getter_failure_preserves_exception_and_retries_only_the_failed_getter(self):
        calls = []
        failure = ValueError("Not ready")

        class App(ZeroSettings):
            def VALUE(self, value=1):
                calls.append("value")
                dependency = self.DEPENDENCY
                if calls.count("value") == 1:
                    raise failure
                return dependency, value

            def DEPENDENCY(self, value=2):
                calls.append("dependency")
                return object()

        app = App(lazy=True)
        with self.assertRaises(ValueError) as caught:
            _ = app.VALUE
        self.assertIs(caught.exception, failure)
        self.assertEqual(str(caught.exception), "APP__VALUE Not ready")
        dependency = app.DEPENDENCY
        self.assertIs(app.VALUE[0], dependency)
        self.assertEqual(app.VALUE[1], 1)
        self.assertEqual(calls, ["value", "dependency", "value"])

    def test_dependencies_resolve_once_and_leave_unrelated_settings_pending(self):
        calls = []

        class App(ZeroSettings):
            def FIRST(self, value=1):
                calls.append("first")
                return self.SECOND + self.SECOND + value

            def SECOND(self, value=2):
                calls.append("second")
                return value

            @ZeroSettings.resolve
            def BACKEND(self, value="utils.MissingClass"):
                raise AssertionError("Unrelated setting must stay pending")

        app = App(lazy=True)
        self.assertEqual(app.FIRST, 5)
        self.assertEqual(app.SECOND, 2)
        self.assertEqual(calls, ["first", "second"])

    def test_cycles_and_type_failures_do_not_corrupt_other_pending_settings(self):
        class App(ZeroSettings):
            GOOD = 10
            BAD: int = "bad"

            def FIRST(self, value=None):
                return self.SECOND

            def SECOND(self, value=None):
                return self.FIRST

        app = App(lazy=True)
        for _ in range(2):
            with self.assertRaisesMessage(
                ImproperlyConfigured, "APP__FIRST -> APP__SECOND -> APP__FIRST"
            ):
                _ = app.FIRST
            with self.assertRaisesMessage(ImproperlyConfigured, "APP__BAD expected int"):
                _ = app.BAD
        self.assertEqual(app.GOOD, 10)

    def test_deprecation_warnings_and_failures_stay_at_construction(self):
        calls = []

        class App(ZeroSettings):
            @ZeroSettings.deprecated("Use VALUE instead.")
            def OLD(self, value=1):
                calls.append(value)
                return value

            @ZeroSettings.deprecated("Removed.", fail=True)
            def REMOVED(self, value=None):
                raise AssertionError("Retired setting must never run")

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            app = App(lazy=True, OLD=2)
            self.assertEqual(len(caught), 1)
            self.assertEqual(calls, [])
            self.assertEqual(app.OLD, 2)
            self.assertEqual(app.OLD, 2)
            self.assertEqual(len(caught), 1)
            unconfigured = App(lazy=True)
            self.assertEqual(unconfigured.OLD, 1)
            self.assertEqual(len(caught), 1)
        self.assertEqual(calls, [2, 1])
        with self.assertRaisesMessage(ImproperlyConfigured, "Removed."):
            App(lazy=True, REMOVED=1)
        with self.assertRaisesMessage(AttributeError, "Removed."):
            _ = app.REMOVED

    def test_inheritance_supports_both_kinds_of_pending_declaration(self):
        class Parent(ZeroSettings):
            VALUE: int = 1

            def COUNT(self, value=2):
                return value * 2

        class Child(Parent):
            VALUE = "replacement"

        app = Child(lazy=True)
        self.assertEqual(app.VALUE, "replacement")
        self.assertEqual(app.COUNT, 4)
        with self.assertRaises(AttributeError):
            _ = app.UNKNOWN

    def test_empty_and_retired_only_classes_need_no_pending_state(self):
        class Empty(ZeroSettings):
            pass

        class Retired(ZeroSettings):
            @ZeroSettings.deprecated("Removed.", fail=True)
            def VALUE(self, value=None):
                return value

        self.assertNotIn("_resolution", vars(Empty(lazy=True)))
        self.assertNotIn("_resolution", vars(Retired(lazy=True)))
        self.assertEqual(Empty(lazy=True, strict=False, EXTRA=1).EXTRA, 1)

    def test_concurrent_first_reads_resolve_a_shared_setting_once(self):
        entered = Event()
        release = Event()
        second_started = Event()
        calls = []
        value = object()

        class App(ZeroSettings):
            def VALUE(self, value=None):
                calls.append("value")
                entered.set()
                if not release.wait(5):
                    raise AssertionError("Reader was not released")
                return value

        app = App(lazy=True, VALUE=value)

        def second_read():
            second_started.set()
            return app.VALUE

        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(lambda: app.VALUE)
            try:
                self.assertTrue(entered.wait(5))
                second = executor.submit(second_read)
                self.assertTrue(second_started.wait(5))
                with self.assertRaises(TimeoutError):
                    second.result(timeout=0.05)
            finally:
                release.set()
            self.assertIs(first.result(timeout=5), value)
            self.assertIs(second.result(timeout=5), value)
        self.assertEqual(calls, ["value"])
        self.assertNotIn("_resolution", vars(app))

    def test_waiting_reader_retries_after_concurrent_getter_failure(self):
        entered = Event()
        release = Event()
        second_started = Event()
        calls = []
        failure = ValueError("Not ready")
        result = object()

        class App(ZeroSettings):
            def VALUE(self, value=None):
                calls.append("value")
                if len(calls) == 1:
                    entered.set()
                    if not release.wait(5):
                        raise AssertionError("Reader was not released")
                    raise failure
                return result

        app = App(lazy=True)

        def second_read():
            second_started.set()
            return app.VALUE

        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(lambda: app.VALUE)
            try:
                self.assertTrue(entered.wait(5))
                second = executor.submit(second_read)
                self.assertTrue(second_started.wait(5))
                with self.assertRaises(TimeoutError):
                    second.result(timeout=0.05)
            finally:
                release.set()
            with self.assertRaisesMessage(ValueError, "APP__VALUE Not ready") as caught:
                first.result(timeout=5)
            self.assertIs(caught.exception, failure)
            self.assertIs(second.result(timeout=5), result)
        self.assertIs(app.VALUE, result)
        self.assertEqual(calls, ["value", "value"])
        self.assertNotIn("_resolution", vars(app))

    def test_concurrent_dependency_reads_are_serialized_without_false_cycles(self):
        entered = Event()
        release = Event()
        calls = []

        class App(ZeroSettings):
            def FIRST(self, value=1):
                calls.append("first")
                entered.set()
                if not release.wait(5):
                    raise AssertionError("Reader was not released")
                return self.SECOND + value

            def SECOND(self, value=2):
                calls.append("second")
                return value

        app = App(lazy=True)
        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(lambda: app.FIRST)
            try:
                self.assertTrue(entered.wait(5))
                second = executor.submit(lambda: app.SECOND)
                with self.assertRaises(TimeoutError):
                    second.result(timeout=0.05)
            finally:
                release.set()
            self.assertEqual(first.result(timeout=5), 3)
            self.assertEqual(second.result(timeout=5), 2)
        self.assertEqual(calls, ["first", "second"])
        self.assertEqual(app.FIRST, 3)
        self.assertEqual(app.SECOND, 2)
