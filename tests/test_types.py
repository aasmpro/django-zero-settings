import sys
import warnings
from typing import (
    Any,
    Callable,
    ClassVar,
    Dict,
    FrozenSet,
    List,
    Literal,
    Optional,
    Protocol,
    Set,
    Tuple,
    TypedDict,
    TypeVar,
    Union,
)
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from typed_fixtures import PostponedSettings, UnresolvedSettings
from utils import TestClass
from zero_settings import ZeroSettings


class TestSettingTypes(SimpleTestCase):
    def setting_class(self, annotation, default):
        return type(
            "App",
            (ZeroSettings,),
            {"__annotations__": {"VALUE": annotation}, "VALUE": default},
        )

    def test_class_defaults_and_all_configuration_sources_are_checked(self):
        class App(ZeroSettings):
            VALUE: int = 5

        self.assertEqual(App().VALUE, 5)
        for source in ("dictionary", "prefix", "instance"):
            with self.subTest(source=source):
                django = {"APP": {"VALUE": "bad"}} if source == "dictionary" else {}
                if source == "prefix":
                    django["APP__VALUE"] = "bad"
                with self.settings(**django):
                    with self.assertRaisesMessage(
                        ImproperlyConfigured, "APP__VALUE expected int, received str."
                    ):
                        App(**({"VALUE": "bad"} if source == "instance" else {}))

    def test_only_the_winning_configured_value_is_checked(self):
        class App(ZeroSettings):
            VALUE: int = "invalid default"

        with self.assertRaises(ImproperlyConfigured):
            App()
        with self.settings(APP={"VALUE": "invalid dictionary"}, APP__VALUE=20):
            self.assertEqual(App().VALUE, 20)
            self.assertEqual(App(VALUE=30).VALUE, 30)
        with self.settings(APP__VALUE="invalid prefix"):
            self.assertEqual(App(VALUE=30).VALUE, 30)

    def test_method_inputs_are_checked_before_the_method_runs(self):
        calls = []

        class App(ZeroSettings):
            def VALUE(self, value: int = 5):
                calls.append(value)
                return value * 2

        with self.assertRaisesMessage(ImproperlyConfigured, "expected int, received str"):
            App(VALUE="5")
        self.assertEqual(calls, [])
        self.assertEqual(App(VALUE=5).VALUE, 10)
        self.assertEqual(calls, [5])

    def test_bad_method_defaults_fail_but_can_be_overridden(self):
        class App(ZeroSettings):
            def VALUE(self, value: int = "bad"):
                return value

        with self.assertRaises(ImproperlyConfigured):
            App()
        self.assertEqual(App(VALUE=1).VALUE, 1)

        class NoImplicitOptional(ZeroSettings):
            def VALUE(self, value: int = None):
                return value

        with self.assertRaises(ImproperlyConfigured):
            NoImplicitOptional()

    def test_required_annotated_settings_and_explicit_none(self):
        class App(ZeroSettings):
            def VALUE(self, value: int):
                return value

        with self.assertRaisesMessage(ImproperlyConfigured, "is required"):
            App()
        with self.assertRaisesMessage(ImproperlyConfigured, "received NoneType"):
            App(VALUE=None)
        self.assertEqual(App(VALUE=0).VALUE, 0)
        optional = self.setting_class(Optional[int], None)
        self.assertIsNone(optional().VALUE)
        self.assertEqual(optional(VALUE=1).VALUE, 1)

    def test_any_unannotated_settings_and_return_annotations_are_unchecked(self):
        class App(ZeroSettings):
            DEFAULT = "any value"
            ANYTHING: Any = "any value"

            def VALUE(self, value: int = 5) -> int:
                return "different output type"

            def UNKNOWN(self, value: Any = None):
                return value

            def UNANNOTATED(self, value=1) -> "UnavailableReturnType":  # noqa: F821
                return value

        marker = object()
        app = App(DEFAULT=marker, ANYTHING=marker, UNKNOWN=marker, UNANNOTATED=marker)
        self.assertIs(app.DEFAULT, marker)
        self.assertIs(app.ANYTHING, marker)
        self.assertIs(app.UNKNOWN, marker)
        self.assertIs(app.UNANNOTATED, marker)
        self.assertEqual(app.VALUE, "different output type")

    def test_strict_false_skips_types_and_keeps_methods_running(self):
        class App(ZeroSettings):
            PAGE_SIZE: int = 10

            def VALUE(self, value: int = 5):
                return int(value)

        app = App(strict=False, PAGE_SIZE="large", VALUE="20", EXTRA="extra")
        self.assertEqual(app.PAGE_SIZE, "large")
        self.assertEqual(app.VALUE, 20)
        self.assertEqual(app.EXTRA, "extra")
        with self.assertRaises(ValueError):
            App(strict=False, VALUE="invalid number")
        self.assertEqual(UnresolvedSettings(strict=False).VALUE, 1)

    def test_unions_allow_explicit_conversion_without_implicit_coercion(self):
        class App(ZeroSettings):
            def VALUE(self, value: Union[int, str] = 5):
                return int(value)

        self.assertEqual(App(VALUE="20").VALUE, 20)
        self.assertEqual(App(VALUE=20).VALUE, 20)
        with self.assertRaises(ImproperlyConfigured):
            App(VALUE=[])
        plain = self.setting_class(int, 5)
        with self.assertRaises(ImproperlyConfigured):
            plain(VALUE="20")

    def test_literal_values_are_compared_with_their_types(self):
        app = self.setting_class(Literal["small", "large"], "small")
        self.assertEqual(app(VALUE="large").VALUE, "large")
        with self.assertRaises(ImproperlyConfigured):
            app(VALUE="other")
        flag = self.setting_class(Literal[True], True)
        with self.assertRaises(ImproperlyConfigured):
            flag(VALUE=1)
        # Older typing versions cache Literal[True] and Literal[1] as the same
        # alias. Use a distinct alias so the declared argument types survive.
        number = self.setting_class(Literal[1, 2], 1)
        with self.assertRaises(ImproperlyConfigured):
            number(VALUE=True)

    def test_nested_containers_validate_every_element_and_dict_key(self):
        app = self.setting_class(Dict[str, List[int]], {"first": [1, 2]})
        self.assertEqual(app().VALUE, {"first": [1, 2]})
        with self.assertRaisesMessage(
            ImproperlyConfigured, "APP__VALUE.values[0][1] expected int, received str"
        ):
            app(VALUE={"secret-key": [1, "secret-value"]})
        with self.assertRaisesMessage(
            ImproperlyConfigured, "APP__VALUE.keys[0] expected str, received int"
        ):
            app(VALUE={1: [1]})
        for annotation, good, bad in (
            (List[int], [1, 2], [1, "2"]),
            (Set[str], {"one"}, {1}),
            (FrozenSet[str], frozenset({"one"}), frozenset({1})),
            (Tuple[int, str], (1, "two"), (1, 2)),
            (Tuple[int, ...], (1, 2, 3), (1, "two")),
            (Tuple[()], (), (1,)),
        ):
            with self.subTest(annotation=annotation):
                cls = self.setting_class(annotation, good)
                self.assertEqual(cls().VALUE, good)
                with self.assertRaises(ImproperlyConfigured):
                    cls(VALUE=bad)
        fixed_tuple = self.setting_class(Tuple[int, str], (1, "two"))
        with self.assertRaises(ImproperlyConfigured):
            fixed_tuple(VALUE=(1,))
        with self.assertRaises(ImproperlyConfigured):
            fixed_tuple(VALUE=[1, "two"])
        optional_list = self.setting_class(Optional[List[int]], None)
        with self.assertRaisesMessage(
            ImproperlyConfigured, "APP__VALUE[1] expected int, received str"
        ):
            optional_list(VALUE=[1, "bad"])

    def test_container_error_messages_do_not_include_configured_values(self):
        app = self.setting_class(Dict[str, List[int]], {})
        with self.assertRaises(ImproperlyConfigured) as caught:
            app(VALUE={"private-key": ["private-value"]})
        message = str(caught.exception)
        self.assertNotIn("private-key", message)
        self.assertNotIn("private-value", message)
        self.assertIn("expected int, received str", message)

    def test_bare_container_annotations_accept_any_contents(self):
        for annotation, value in (
            (list, ["one", 2]),
            (dict, {1: "two"}),
            (tuple, (1, "two")),
            (set, {1, "two"}),
            (frozenset, frozenset({1, "two"})),
            (List, ["one", 2]),
            (Dict, {1: "two"}),
            (Tuple, (1, "two")),
            (Set, {1, "two"}),
            (FrozenSet, frozenset({1, "two"})),
        ):
            with self.subTest(annotation=annotation):
                self.assertEqual(self.setting_class(annotation, value)().VALUE, value)
                with self.assertRaises(ImproperlyConfigured):
                    self.setting_class(annotation, value)(VALUE=None)

    def test_plain_classes_use_isinstance_semantics(self):
        class Child(TestClass):
            pass

        instance = Child()
        self.assertIs(self.setting_class(TestClass, instance)().VALUE, instance)
        self.assertTrue(self.setting_class(int, True)().VALUE)
        with self.assertRaises(ImproperlyConfigured):
            self.setting_class(float, 1)()
        self.assertIsNone(self.setting_class(type(None), None)().VALUE)

    def test_postponed_class_and_method_hints_ignore_unrelated_annotations(self):
        app = PostponedSettings(QUERY_LIMIT="20")
        self.assertEqual(app.PAGE_SIZE, 10)
        self.assertEqual(app.QUERY_LIMIT, 20)
        self.assertEqual(app.COUNT, 3)
        with self.assertRaises(ImproperlyConfigured):
            PostponedSettings(PAGE_SIZE="bad")
        with self.assertRaises(ImproperlyConfigured):
            PostponedSettings(COUNT="bad")
        self.assertFalse(hasattr(app, "DOCUMENTATION_ONLY"))

    def test_unknown_forward_annotations_fail_only_in_strict_construction(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "could not resolve type annotation"):
            UnresolvedSettings()
        self.assertEqual(UnresolvedSettings(strict=False).VALUE, 1)

    def test_inheritance_preserves_or_replaces_annotation_metadata(self):
        class Parent(ZeroSettings):
            VALUE: int = 5

            def COUNT(self, value: int = 1):
                return value

        class Inherited(Parent):
            pass

        class Replaced(Parent):
            VALUE = "unannotated replacement"

            def COUNT(self, value="unannotated replacement"):
                return value

        class Retyped(Parent):
            VALUE: str = "retyped"

        with self.assertRaises(ImproperlyConfigured):
            Inherited(VALUE="bad")
        with self.assertRaises(ImproperlyConfigured):
            Inherited(COUNT="bad")
        self.assertEqual(Replaced().VALUE, "unannotated replacement")
        self.assertEqual(Replaced().COUNT, "unannotated replacement")
        self.assertEqual(Retyped().VALUE, "retyped")
        with self.assertRaises(ImproperlyConfigured):
            Retyped(VALUE=5)

    def test_classvar_annotation_is_checked(self):
        class App(ZeroSettings):
            VALUE: ClassVar[int] = 10

        self.assertEqual(App().VALUE, 10)
        with self.assertRaises(ImproperlyConfigured):
            App(VALUE="bad")

    def test_unsupported_annotations_fail_instead_of_silently_skipping(self):
        variable = TypeVar("T")

        class Schema(TypedDict):
            key: int

        class Interface(Protocol):
            def run(self): ...

        for annotation, value in (
            (Callable[[int], int], TestClass),
            (variable, 1),
            (Schema, {"key": 1}),
            (Interface, object()),
            (Union[int, List[Callable[[int], int]]], 1),
        ):
            with self.subTest(annotation=annotation):
                app = self.setting_class(annotation, value)
                with self.assertRaisesMessage(ImproperlyConfigured, "unsupported type annotation"):
                    app()
                self.assertIs(app(strict=False).VALUE, value)

    def test_type_checks_precede_imports_and_do_not_repeat_on_reads(self):
        calls = []

        class App(ZeroSettings):
            @ZeroSettings.resolve
            def BACKEND(self, value: str = "utils.TestClass") -> str:
                calls.append(value)
                return value

        with patch("zero_settings.settings.import_string", return_value=TestClass) as importer:
            with self.assertRaises(ImproperlyConfigured):
                App(BACKEND=TestClass)
            self.assertEqual(calls, [])
            importer.assert_not_called()
            app = App()
            for _ in range(3):
                self.assertIs(app.BACKEND, TestClass)
            self.assertEqual(calls, ["utils.TestClass"])
            importer.assert_called_once_with("utils.TestClass")

    def test_dependencies_obey_type_checks_and_snapshot_reads_do_not_recheck(self):
        class App(ZeroSettings):
            def FIRST(self, value: int = 1):
                return self.SECOND + value

            SECOND: int = 2

        with self.assertRaisesMessage(ImproperlyConfigured, "APP__SECOND expected int"):
            App(SECOND="bad")
        app = App()
        with patch("zero_settings.settings.check_type", side_effect=AssertionError("rechecked")):
            self.assertEqual(app.FIRST, 3)
            self.assertEqual(app.SECOND, 2)

    def test_retired_settings_skip_annotation_resolution(self):
        class App(ZeroSettings):
            @ZeroSettings.deprecated("Removed.", fail=True)
            def VALUE(self, value: "UnavailableType"):  # noqa: F821
                return value

        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            App()
        self.assertEqual(caught, [])
        with self.assertRaisesMessage(ImproperlyConfigured, "Removed."):
            App(VALUE=1)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if sys.version_info >= (3, 9):
            cls.modern_container = list[dict[str, int]]
        if sys.version_info >= (3, 10):
            cls.modern_union = int | str

    def test_modern_builtin_generics_when_available(self):
        if sys.version_info < (3, 9):
            self.skipTest("Built-in generics require Python 3.9")
        app = self.setting_class(self.modern_container, [{"one": 1}])
        self.assertEqual(app().VALUE, [{"one": 1}])
        with self.assertRaises(ImproperlyConfigured):
            app(VALUE=[{"one": "bad"}])

    def test_modern_union_syntax_when_available(self):
        if sys.version_info < (3, 10):
            self.skipTest("Union operator requires Python 3.10")
        app = self.setting_class(self.modern_union, 1)
        self.assertEqual(app(VALUE="one").VALUE, "one")
        with self.assertRaises(ImproperlyConfigured):
            app(VALUE=[])
