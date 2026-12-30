---
title: Type-safe settings for reusable Django apps
icon: lucide/house
description: Type-safe settings management for reusable Django apps, with validation, lazy loading, import resolution and versioned deprecations.
hide:
  - navigation
  - toc
  - footer
---

<div class="zero-home" markdown>

<div class="zero-hero" markdown>

<div markdown>

# type-safe<br>app settings,<br><span>without hassles.</span>

<p class="zero-lead">Declare a settings class in your reusable Django app, let projects override it in <code>settings.py</code>, and read prepared values as attributes.</p>

<div class="zero-actions" markdown>

[Get started](usage/quickstart.md){ .md-button .md-button--primary }
[Configuration guide](usage/configuration.md){ .md-button }

</div>

</div>

<div class="zero-examples" markdown>

<div class="zero-preview" markdown>

<p class="zero-preview-label"><strong>Define</strong> · polls/app_settings.py</p>

```python
from zero_settings import ZeroSettings

class Polls(ZeroSettings):
    ORDERING: str = "-pub_date"

    def QUERY_LIMIT(self, value: int = 5) -> int:
        if value < 1:
            raise ValueError("QUERY_LIMIT must be positive.")
        return value
```

</div>

<div class="zero-preview" markdown>

<p class="zero-preview-label"><strong>Config</strong> · django_project/settings.py</p>

```python
POLLS__QUERY_LIMIT = 10
```

</div>

<div class="zero-preview" markdown>

<p class="zero-preview-label"><strong>Use</strong> · polls/views.py</p>

```python
settings = Polls()
settings.QUERY_LIMIT  # 10 (project override)
settings.ORDERING     # "-pub_date" (app default)
```

</div>

</div>

</div>

<div class="zero-install" markdown>

<div markdown>

## Install Django Zero Settings

Python 3.8+ &nbsp; / &nbsp; Django 2.2.8+ &nbsp; / &nbsp; [Compatibility](usage/compatibility.md)

</div>

<div class="zero-preview" markdown>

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

<div class="zero-features" markdown>

<div class="zero-feature" markdown>

### :lucide-code: Type validation

Annotate your settings to validate inputs at runtime, including values inside containers. Checks run during construction or on first access with lazy settings, with errors that identify the setting and expected type.

<div class="zero-preview" markdown>

```python
class Polls(ZeroSettings):
    PAGE_SIZE: int = 10
    ENABLED: bool = True

    def QUERY_LIMIT(self, value: int = 50) -> int:
        return max(1, value)
```

</div>

[Explore typing →](usage/typing.md)

</div>

<div class="zero-feature" markdown>

### :lucide-git-branch: Versioned deprecation

Declare your app's version and schedule setting deprecations with `since` and `removed_in`. Projects receive migration warnings during the deprecation period and clear errors once a setting is removed.

<div class="zero-preview" markdown>

```python
class Polls(ZeroSettings):
    __version__ = "2.0.0"
    PAGE_SIZE = 10

    @ZeroSettings.deprecated(
        "Use PAGE_SIZE instead.",
        since="2.0.0",
        removed_in="3.0.0",
    )
    def LIMIT(self, value=10):
        return value
```

</div>

[Manage versions and deprecations →](usage/deprecation.md)

</div>

<div class="zero-feature" markdown>

### :lucide-dot: Resolve imports

Use `@ZeroSettings.resolve` to turn dotted paths into Python classes and functions. Imports resolve once per setting, during construction or on first access with lazy settings, so later reads return the stored objects.

<div class="zero-preview" markdown>

```python
class Polls(ZeroSettings):
    @ZeroSettings.resolve
    def BACKEND(self, value="builtins.list"):
        return value
```

</div>

[Resolve dotted imports →](usage/imports.md)

</div>

</div>

</section>

<section class="zero-section" markdown>

## Explore further

<div class="zero-explore" markdown>

<div class="zero-explore-card" markdown>

### More ways to configure your app

Explore lazy loading, dependent settings, shared defaults and isolated test overrides.

[Setting resolution](usage/resolution.md) · [Validation](usage/validation.md) · [Inheritance](usage/inheritance.md) · [Testing](usage/testing.md)

</div>

<div class="zero-explore-card" markdown>

### How does it compare?

Compare Django Zero Settings with django-appconf, typed-app-settings, DRF's APISettings and other approaches. Review capabilities, trade-offs and migration paths.

[Compare alternatives](comparisons/index.md) · [Migration guides](comparisons/migration.md)

</div>

</div>

</section>

</div>
