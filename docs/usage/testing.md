---
icon: lucide/flask-conical
description: Test Django settings overrides, clear cached values safely, and verify an app view uses its configured settings.
---

# Testing

Django’s `override_settings()` and test-case `self.settings()` temporarily replace project settings. An existing `ZeroSettings` instance can retain its cached dictionary and values across those overrides.

For a cached instance, clear its cache inside each override before reading values and again after the original settings are restored. Put cleanup in `finally` blocks so failed assertions do not leave overridden values cached. An instance created with `use_cache=False` reads the current settings on each access.

<a id="read-fresh-values-in-tests"></a>
<a id="example"></a>
## Polls app example

Use `poll_settings` from [Configuration](configuration.md), with `QUESTION_LIMIT=10` in the project:

```python
from django.test import override_settings
from polls.app_settings import poll_settings

try:
    with override_settings(POLLS={"QUESTION_LIMIT": 2}):
        poll_settings._clear_cache()
        assert poll_settings.QUESTION_LIMIT == 2
finally:
    poll_settings._clear_cache()

assert poll_settings.QUESTION_LIMIT == 10
```

The `finally` block clears the override's cached values even if an assertion fails.

## Overrides

This standalone Django test uses a local instance and nested `self.settings()` contexts:

```python
from django.test import SimpleTestCase
from zero_settings import ZeroSettings


class PollsSettingsTests(SimpleTestCase):
    def test_overrides(self):
        with self.settings(POLLS={}):
            poll_settings = ZeroSettings(
                "POLLS", {"QUESTION_LIMIT": 5, "ORDERING": "-pub_date"}
            )
            self.assertEqual(poll_settings.QUESTION_LIMIT, 5)
            try:
                with self.settings(POLLS={"QUESTION_LIMIT": 10}):
                    poll_settings._clear_cache()
                    self.assertEqual(poll_settings.QUESTION_LIMIT, 10)
                    try:
                        with self.settings(POLLS={"QUESTION_LIMIT": 2}):
                            poll_settings._clear_cache()
                            self.assertEqual(poll_settings.QUESTION_LIMIT, 2)
                    finally:
                        poll_settings._clear_cache()
                    self.assertEqual(poll_settings.QUESTION_LIMIT, 10)
            finally:
                poll_settings._clear_cache()
            self.assertEqual(poll_settings.QUESTION_LIMIT, 5)
```

## Integration

After applying [Configuration](configuration.md) to `IndexView`, append this test to the tutorial's `polls/tests.py`. Keep its existing tests. The import statements can be combined with those already present.

```python
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .app_settings import poll_settings
from .models import Question


class QuestionSettingsTests(TestCase):
    def test_index_uses_overridden_limit(self):
        now = timezone.now()
        for number in range(12):
            Question.objects.create(
                question_text=f"Question {number}",
                pub_date=now - timedelta(days=number + 1),
            )
        future = Question.objects.create(
            question_text="Future question", pub_date=now + timedelta(days=1)
        )

        try:
            with self.settings(POLLS={"QUESTION_LIMIT": 2}):
                poll_settings._clear_cache()
                response = self.client.get(reverse("polls:index"))
                self.assertEqual(response.status_code, 200)
                questions = list(response.context["latest_question_list"])
                self.assertEqual(len(questions), 2)
                self.assertEqual(questions[0].question_text, "Question 0")
                self.assertNotIn(future, questions)
        finally:
            poll_settings._clear_cache()
```

Run from the directory containing `manage.py`:

```sh
python manage.py test polls
```

This test targets the base Configuration example. If you also apply the optional `with_choices` filter from Imports, give each published question a choice so it qualifies for that variant.

## Options

The related constructor option is `use_cache` (`bool`, default `True`). Set it to `False` for an instance that reads settings on each access. See [Caching](caching.md) for both cache layers and the private `_clear_cache()` helper.
