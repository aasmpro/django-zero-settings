from django.test import SimpleTestCase
from utils import TestClass, test_method_1, test_method_2
from zero_settings import ZeroSettings


class TestZeroSettings(SimpleTestCase):
    def test_reads_defaults(self):
        defaults = {
            "TOKEN": "default",
            "LIST": ["a", "b"],
            "TUPLE": ("a", "b"),
            "DICT": {"one": 1},
            "IMPORT": "utils.TestClass",
        }
        app_settings = ZeroSettings("APP", defaults)

        for name, value in defaults.items():
            with self.subTest(setting=name):
                self.assertEqual(getattr(app_settings, name), value)

    def test_local_settings_take_precedence_over_django_settings_and_defaults(self):
        defaults = {"TOKEN": "default", "MODE": "default", "TIMEOUT": 30}
        with self.settings(APP={"TOKEN": "django", "MODE": "django"}):
            app_settings = ZeroSettings("APP", defaults, user_settings={"TOKEN": "local"})

            self.assertEqual(app_settings.TOKEN, "local")
            self.assertEqual(app_settings.MODE, "django")
            self.assertEqual(app_settings.TIMEOUT, 30)

    def test_local_settings_work_when_django_has_no_override(self):
        app_settings = ZeroSettings("APP", {"TOKEN": "default"}, user_settings={"TOKEN": "local"})

        self.assertEqual(app_settings.TOKEN, "local")

    def test_missing_setting_raises(self):
        app_settings = ZeroSettings("APP", {"TOKEN": "default"}, strict_defaults=False)

        with self.assertRaisesMessage(AttributeError, "Invalid setting: 'APP.UNKNOWN'"):
            app_settings.UNKNOWN

    def test_rejects_invalid_constructor_arguments(self):
        cases = {
            "key": (123, "key must be string"),
            "defaults": (["TOKEN"], "defaults must be dict"),
            "user_settings": ("invalid", "user_settings must be dict or None"),
            "import_strings": ("TOKEN", "import_strings must be list/tuple of strings or None"),
            "removed_settings": (
                ["TOKEN"],
                "removed_settings must be dict of setting: msg or None",
            ),
            "settings_doc": (123, "settings_doc must be string or None"),
        }
        for option in (
            "use_cache",
            "strict_defaults",
            "pre_check_defaults",
            "pre_check_imports",
            "pre_check_removed",
        ):
            cases[option] = (1, "{} must be boolean".format(option))

        for option, (value, message) in cases.items():
            with self.subTest(option=option):
                arguments = {"key": "APP", "defaults": {}}
                arguments[option] = value
                with self.assertRaisesMessage(ValueError, message):
                    ZeroSettings(**arguments)

    def test_precheck_rejects_unknown_settings_from_django_and_local_overrides(self):
        for source in ("django", "local"):
            with self.subTest(source=source):
                unknown = {"EXTRA": "configured"}
                django_values = unknown if source == "django" else {}
                local_values = unknown if source == "local" else None
                with self.settings(APP=django_values):
                    with self.assertRaisesMessage(AttributeError, "Invalid setting: 'APP.EXTRA'"):
                        ZeroSettings("APP", {}, user_settings=local_values)

    def test_rejects_unknown_setting_on_access_when_precheck_is_disabled(self):
        with self.settings(APP={"EXTRA": "configured"}):
            app_settings = ZeroSettings("APP", {}, pre_check_defaults=False)

            with self.assertRaisesMessage(AttributeError, "Invalid setting: 'APP.EXTRA'"):
                app_settings.EXTRA

    def test_permissive_settings_allow_unknown_keys(self):
        with self.settings(APP={"EXTRA": "configured"}):
            app_settings = ZeroSettings("APP", {}, strict_defaults=False)

            self.assertEqual(app_settings.EXTRA, "configured")

    def test_resolves_dotted_paths_in_scalar_list_and_tuple_settings(self):
        paths = ["utils.test_method_1", "utils.test_method_2"]
        app_settings = ZeroSettings(
            "APP",
            {"CLASS": "utils.TestClass", "LIST": paths, "TUPLE": tuple(paths)},
            import_strings=("CLASS", "LIST", "TUPLE"),
        )

        self.assertIs(app_settings.CLASS, TestClass)
        self.assertEqual(app_settings.CLASS.test_method_0(), "test_method_0")
        self.assertEqual(app_settings.LIST, [test_method_1, test_method_2])
        self.assertEqual(app_settings.TUPLE, [test_method_1, test_method_2])

    def test_import_settings_accept_none_and_already_resolved_objects(self):
        app_settings = ZeroSettings(
            "APP", {"OPTIONAL": None, "CLASS": TestClass}, import_strings=["OPTIONAL", "CLASS"]
        )

        self.assertIsNone(app_settings.OPTIONAL)
        self.assertIs(app_settings.CLASS, TestClass)

    def test_bad_import_paths_raise_at_construction_or_on_lookup(self):
        path = "utils.NotExists"
        for value in (path, [path]):
            with self.subTest(value=value), self.settings(APP={"IMPORT": value}):
                message = "Could not import 'utils.NotExists' for setting 'APP.IMPORT'"
                with self.assertRaisesMessage(ImportError, message):
                    ZeroSettings("APP", {"IMPORT": None}, import_strings=["IMPORT"])

                app_settings = ZeroSettings(
                    "APP", {"IMPORT": None}, import_strings=["IMPORT"], pre_check_imports=False
                )
                with self.assertRaisesMessage(ImportError, message):
                    app_settings.IMPORT

    def test_import_precheck_reads_local_overrides(self):
        with self.assertRaisesMessage(ImportError, "for setting 'APP.IMPORT'"):
            ZeroSettings(
                "APP",
                {"IMPORT": None},
                user_settings={"IMPORT": "utils.NotExists"},
                import_strings=["IMPORT"],
            )

    def test_precheck_rejects_removed_settings(self):
        for source in ("django", "local", "defaults"):
            with self.subTest(source=source):
                removed = {"REMOVED": "configured"}
                django_values = removed if source == "django" else {}
                local_values = removed if source == "local" else None
                defaults = removed if source == "defaults" else {}
                with self.settings(APP=django_values):
                    with self.assertRaisesMessage(
                        RuntimeError, "The 'APP.REMOVED' setting has been removed."
                    ):
                        ZeroSettings(
                            "APP",
                            defaults,
                            user_settings=local_values,
                            removed_settings={"REMOVED": None},
                        )

    def test_removed_setting_raises_on_access_when_precheck_is_disabled(self):
        with self.settings(APP={"REMOVED": "configured"}):
            app_settings = ZeroSettings(
                "APP",
                {},
                removed_settings={"REMOVED": None},
                pre_check_defaults=False,
                pre_check_removed=False,
            )

            with self.assertRaisesMessage(
                RuntimeError, "The 'APP.REMOVED' setting has been removed."
            ):
                app_settings.REMOVED

    def test_removed_setting_messages(self):
        default_message = "The 'APP.REMOVED' setting has been removed."
        docs = "https://example.com/settings"
        cases = [
            ("Use TOKEN instead.", "Use TOKEN instead."),
            (None, "{} Please refer to '{}' for available settings.".format(default_message, docs)),
        ]
        for message, expected in cases:
            with self.subTest(message=message), self.settings(APP={"REMOVED": "configured"}):
                with self.assertRaisesMessage(RuntimeError, expected):
                    ZeroSettings(
                        "APP", {}, removed_settings={"REMOVED": message}, settings_doc=docs
                    )

    def test_first_read_uses_current_django_settings(self):
        app_settings = ZeroSettings("APP", {"TOKEN": "default"})

        with self.settings(APP={"TOKEN": "override"}):
            self.assertEqual(app_settings.TOKEN, "override")

    def test_cached_settings_keep_the_first_value(self):
        app_settings = ZeroSettings("APP", {"TOKEN": "default"})
        self.assertEqual(app_settings.TOKEN, "default")

        with self.settings(APP={"TOKEN": "override"}):
            self.assertEqual(app_settings.TOKEN, "default")

    def test_disabling_cache_reads_current_django_settings(self):
        app_settings = ZeroSettings("APP", {"TOKEN": "default"}, use_cache=False)
        self.assertEqual(app_settings.TOKEN, "default")

        with self.settings(APP={"TOKEN": "override"}):
            self.assertEqual(app_settings.TOKEN, "override")

    def test_full_cache_refresh_tracks_nested_overrides_and_restoration(self):
        app_settings = ZeroSettings("APP", {"TOKEN": "default"})
        self.assertEqual(app_settings.TOKEN, "default")

        with self.settings(APP={"TOKEN": "outer"}):
            app_settings._clear_cache()
            self.assertEqual(app_settings.TOKEN, "outer")

            with self.settings(APP={"TOKEN": "inner"}):
                app_settings._clear_cache()
                self.assertEqual(app_settings.TOKEN, "inner")

            app_settings._clear_cache()
            self.assertEqual(app_settings.TOKEN, "outer")

        app_settings._clear_cache()
        self.assertEqual(app_settings.TOKEN, "default")
