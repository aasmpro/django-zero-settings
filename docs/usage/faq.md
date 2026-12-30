---
title: Reusable Django app settings FAQ
description: Choose a configuration approach, validate Django app settings, and find examples for defaults, imports, deprecations and tests.
icon: lucide/circle-help
---

# Reusable Django app settings FAQ

## How do I manage settings for a reusable Django application?

Declare defaults in your app and let the host project override them in Django's
`settings.py`. Django Zero Settings provides a class API for this pattern without
an `INSTALLED_APPS` entry. Start with the [working quickstart](quickstart.md).
For a few independent values, native Django settings may suffice; compare the
[configuration approaches](../comparisons/index.md) before adding a dependency.

## How do I define type-safe Django settings?

Annotate class defaults or the `value` parameter of a setting method. Strict mode
checks inputs without converting them. Static analyzers can understand annotated
class values, but do not see a setting method as its resolved return value.
See [supported types and static typing limits](typing.md).

## How do I validate configuration and require a value?

Use a method to check application rules. Omit its `value` default to require
configuration; `None` counts as a supplied value. See
[validation, required settings and dependencies](validation.md).
Defaults are used only when no higher-precedence source supplies a value;
[configuration precedence](configuration.md) explains the four sources.

## How do I resolve dotted paths and deprecate settings?

Use [`@ZeroSettings.resolve`](imports.md) for imports and
[`@ZeroSettings.deprecated`](deprecation.md) for migration warnings or retirement.
Version boundaries use your reusable app's SemVer version, independently of
Django Zero Settings' version. Deprecation does not rename or copy values.

## Does override_settings refresh an existing instance?

No. Construct a fresh instance inside the override, including with `lazy=True`.
Clear caller-owned cached factories before use and after the override. Follow the
[testing guide](testing.md) for complete assertions.

## Is this a replacement for Django AppConfig or environment configuration?

Django's `AppConfig` manages app registration and startup metadata. ZeroSettings
manages values supplied through Django settings. It does not parse environment
variables, read `.env` files, or manage secrets. Configure those at the project
level, then pass the resulting Python values through Django settings.

## Can I reuse a v1 example with version 2?

The constructor APIs are incompatible. Follow the [v1 to v2 migration](migration-v2.md)
and select the version matching your installed package when consulting older docs.
