---
icon: lucide/check-check
description: Check the minimum requirements and tested Python and Django versions.
---

# Compatibility

<!-- release:current:start -->
These docs describe the **2.0.1 class API**. The default-branch site may include documentation changes made after that release. Use the [v2.0.1 source](https://github.com/aasmpro/django-zero-settings/tree/v2.0.1) for the release snapshot and the [v1 migration guide](migration-v2.md) for the incompatible dictionary API.
<!-- release:current:end -->

The package requires Python 3.8 or newer and Django 2.2.8 or newer.

Django Zero Settings has a [CI test matrix](https://github.com/aasmpro/django-zero-settings/actions/workflows/tests.yml) for the following versions. Consult the linked workflow run for actual pass/fail results; not every Python/Django combination is supported:

| Python | Django series in CI |
| --- | --- |
| 3.8 | 2.2, 3.0, 3.1, 3.2, 4.0, 4.1, 4.2 |
| 3.9 | 2.2, 3.0, 3.1 |
| 3.10 | 3.2, 4.0, 5.0, 5.1, 5.2 |
| 3.11 | 4.1, 5.2 |
| 3.12 | 4.2, 5.0, 5.2, 6.0, 6.1 |
| 3.13 | 5.1, 5.2, 6.0, 6.1 |
| 3.14 | 5.2, 6.0, 6.1 |
| 3.15 | 6.1 |

When migrating from v1, review [constructor argument errors](errors.md#constructor-arguments) and [declaration errors](errors.md#declaration-errors). The [error timing table](errors.md#error-timing) describes when v2 checks fail across strict and lazy modes.
