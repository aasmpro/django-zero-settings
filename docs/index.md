---
title: Home
icon: lucide/house
description: Define defaults for reusable Django apps, override them in settings.py, and read settings as attributes.
hide:
  - navigation
  - toc
  - footer
---

<div class="zero-home" markdown>

<div class="zero-hero" markdown>

<div markdown>

# Django app settings,<br><span>without the hassle.</span>

<p class="zero-lead">Define defaults in your reusable Django app, let projects override them in <code>settings.py</code>, and read the values as attributes. Inspired by <a href="https://www.django-rest-framework.org/api-guide/settings/">Django REST Framework</a>.</p>

<div class="zero-actions" markdown>

[Get started](usage/quickstart.md){ .md-button .md-button--primary }
[Constructor reference](usage/reference.md){ .md-button }

</div>

<p class="zero-support">Python 3.8+ &nbsp; / &nbsp; Django 2.2.8+ &nbsp; / &nbsp; <a href="usage/compatibility.md">Compatibility</a></p>

</div>

<div class="zero-examples" markdown>

<div class="zero-preview" markdown>

<p class="zero-preview-label"><strong>Reusable app</strong> · polls/app_settings.py</p>

```python
from zero_settings import ZeroSettings

poll_settings = ZeroSettings(
    key = "POLLS",
    defaults = {
        "QUESTION_LIMIT": 5,
        "ORDERING": "-pub_date",
    },
)
```

</div>

<div class="zero-preview" markdown>

<p class="zero-preview-label"><strong>Django project</strong> · mysite/settings.py</p>

```python
POLLS = { "QUESTION_LIMIT": 10 }
```

</div>

<div class="zero-preview" markdown>

<p class="zero-preview-label"><strong>Read values</strong> · in your app</p>

```python
poll_settings.QUESTION_LIMIT  # 10 (project override)
poll_settings.ORDERING        # "-pub_date" (app default)
```

</div>

</div>

</div>

<div class="zero-install" markdown>

<div markdown>

## Install Django Zero Settings

Install the package in the Django project that uses your app.

</div>

<div markdown>

=== "uv"

    ```sh
    uv add django-zero-settings
    ```

=== "pip"

    ```sh
    pip install django-zero-settings
    ```

</div>

</div>

<section class="zero-section" markdown>

## More control over app settings

<div class="zero-features" markdown>

<div class="zero-feature" markdown>

### :lucide-settings: Check setting names

Catch misspelled or unsupported setting names. Strict validation rejects names that are missing from your defaults.

[Configure validation →](usage/validation.md)

</div>

<div class="zero-feature" markdown>

### :lucide-code: Resolve dotted imports

Resolve dotted paths to classes and functions when you read a setting. Choose which names to import with `import_strings`.

[Use dotted imports →](usage/imports.md)

</div>

<div class="zero-feature" markdown>

### :lucide-archive: Retire old settings

Reject settings your app no longer supports. Give callers a migration message with `removed_settings`.

[Handle removed settings →](usage/removed-settings.md)

</div>

</div>

</section>

<div class="zero-bottom" markdown>

<div markdown>

## Test and type<br>your app settings

Clear cached values inside Django settings overrides. Use type hints for the values your app reads.

</div>

<ul class="zero-links">
<li><a href="usage/quickstart.md#define-defaults">Define defaults and project overrides →</a></li>
<li><a href="usage/testing.md">Testing →</a></li>
<li><a href="usage/typing.md">Typing →</a></li>
<li><a href="contributing/index.md">Contribute to the project →</a></li>
</ul>

</div>

<p class="zero-credit">The settings API is inspired by <a href="https://www.django-rest-framework.org/api-guide/settings/">Django REST Framework</a>. <a href="https://github.com/aasmpro/django-zero-settings">View the source</a> or read the <a href="contributing/changelog.md">changelog</a>.</p>

</div>
