---
icon: lucide/check-check
description: Check the minimum requirements and tested Python and Django versions.
---

# Compatibility

The package requires Python 3.8 or newer and Django 2.2.8 or newer.


Django Zero Settings is [tested](https://github.com/aasmpro/django-zero-settings/actions/workflows/tests.yml) on the following versions:

| Python | Django series tested |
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
