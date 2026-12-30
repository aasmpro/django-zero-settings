---
title: Django app settings comparison project details
description: Review evaluated versions, declared requirements, test observations, licenses, CI evidence and sources for the settings comparison.
icon: lucide/info
---

# Project details

Review declared requirements, observed tests and project metadata. For the
package’s own supported pairs, use the
[ZeroSettings Compatibility guide](../usage/compatibility.md).

The compatibility and project quality tables compare the nine libraries used
alongside Django.

Versions, dependencies, licenses and observed test environments appear as metadata
tables. Capability badges describe the remaining project features.

Use the [classification legend](index.md#how-to-read-the-classifications) and
[reviewed sources and tests](#technical-review-details) to interpret the results.

## Feature comparison

<!-- comparison:details:start -->

<span id="compatibility-and-project-quality"></span>

??? note "Compatibility and project quality"

    | Feature | **django-zero-settings** | django-appconf | django-app-settings | typed-app-settings | django-yaa-settings | django-pluggableappsettings | djappsettings | djangorestframework | pydantic |
    | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
    | [Automated testing](#feature-q11) | [✅ Native](#assessment-q11-zero) | [✅ Native](#assessment-q11-appconf) | [✅ Native](#assessment-q11-appsettings) | [✅ Native](#assessment-q11-typed) | [✅ Native](#assessment-q11-yaa) | [✅ Native](#assessment-q11-pluggable) | [✅ Native](#assessment-q11-djappsettings) | [✅ Native](#assessment-q11-drf) | [✅ Native](#assessment-q11-pydantic) |
    | [Continuous integration](#feature-q12) | [✅ Native](#assessment-q12-zero) | [✅ Native](#assessment-q12-appconf) | [✅ Native](#assessment-q12-appsettings) | [✅ Native](#assessment-q12-typed) | [✅ Native](#assessment-q12-yaa) | [✅ Native](#assessment-q12-pluggable) | [✅ Native](#assessment-q12-djappsettings) | [✅ Native](#assessment-q12-drf) | [✅ Native](#assessment-q12-pydantic) |
    | [Static analysis](#feature-q13) | [✅ Native](#assessment-q13-zero) | [✅ Native](#assessment-q13-appconf) | [✅ Native](#assessment-q13-appsettings) | [❔ Not verified](#assessment-q13-typed) | [❔ Not verified](#assessment-q13-yaa) | [❔ Not verified](#assessment-q13-pluggable) | [✅ Native](#assessment-q13-djappsettings) | [❔ Not verified](#assessment-q13-drf) | [✅ Native](#assessment-q13-pydantic) |
    | [Type checking in CI](#feature-q14) | [✅ Native](#assessment-q14-zero) | [❔ Not verified](#assessment-q14-appconf) | [✅ Native](#assessment-q14-appsettings) | [❔ Not verified](#assessment-q14-typed) | [❔ Not verified](#assessment-q14-yaa) | [❔ Not verified](#assessment-q14-pluggable) | [❔ Not verified](#assessment-q14-djappsettings) | [❔ Not verified](#assessment-q14-drf) | [✅ Native](#assessment-q14-pydantic) |
    | [Automated package publishing](#feature-q15) | [✅ Native](#assessment-q15-zero) | [❔ Not verified](#assessment-q15-appconf) | [❔ Not verified](#assessment-q15-appsettings) | [✅ Native](#assessment-q15-typed) | [✅ Native](#assessment-q15-yaa) | [❔ Not verified](#assessment-q15-pluggable) | [❔ Not verified](#assessment-q15-djappsettings) | [✅ Native](#assessment-q15-drf) | [✅ Native](#assessment-q15-pydantic) |
    | [Documentation availability](#feature-q16) | [✅ Native](#assessment-q16-zero) | [✅ Native](#assessment-q16-appconf) | [✅ Native](#assessment-q16-appsettings) | [✅ Native](#assessment-q16-typed) | [✅ Native](#assessment-q16-yaa) | [✅ Native](#assessment-q16-pluggable) | [✅ Native](#assessment-q16-djappsettings) | [✅ Native](#assessment-q16-drf) | [✅ Native](#assessment-q16-pydantic) |
    | [Migration documentation](#feature-q17) | [✅ Native](#assessment-q17-zero) | [❔ Not verified](#assessment-q17-appconf) | [⚠️ Partial/manual](#assessment-q17-appsettings) | [⚠️ Partial/manual](#assessment-q17-typed) | [⚠️ Partial/manual](#assessment-q17-yaa) | [⚠️ Partial/manual](#assessment-q17-pluggable) | [❔ Not verified](#assessment-q17-djappsettings) | [✅ Native](#assessment-q17-drf) | [✅ Native](#assessment-q17-pydantic) |
    | [Release changelog](#feature-q18) | [✅ Native](#assessment-q18-zero) | [✅ Native](#assessment-q18-appconf) | [✅ Native](#assessment-q18-appsettings) | [✅ Native](#assessment-q18-typed) | [✅ Native](#assessment-q18-yaa) | [✅ Native](#assessment-q18-pluggable) | [❔ Not verified](#assessment-q18-djappsettings) | [✅ Native](#assessment-q18-drf) | [✅ Native](#assessment-q18-pydantic) |

    <span id="feature-q01"></span>

    **Minimum supported Python version.** Lowest Python version explicitly declared by the evaluated release; absent metadata is not an inferred minimum.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q01-zero"></span>django-zero-settings | &gt;=3.8 | Python requirement read from the local candidate wheel's METADATA before publication. [django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01) |
    | <span id="assessment-q01-appconf"></span>django-appconf | &gt;=3.9 | Declared requires&#95;python constraint; this is not a complete support matrix. [django-appconf-metadata](#evidence-django-appconf-metadata) |
    | <span id="assessment-q01-appsettings"></span>django-app-settings | ~=3.5 | Declared requires&#95;python constraint; this is not a complete support matrix. [django-app-settings-metadata](#evidence-django-app-settings-metadata) |
    | <span id="assessment-q01-typed"></span>typed-app-settings | &gt;=3.9 | Declared requires&#95;python constraint; this is not a complete support matrix. [typed-app-settings-metadata](#evidence-typed-app-settings-metadata) |
    | <span id="assessment-q01-yaa"></span>django-yaa-settings | Not verified | The evaluated PyPI artifact does not declare requires&#95;python; no minimum is inferred. [django-yaa-settings-metadata](#evidence-django-yaa-settings-metadata) |
    | <span id="assessment-q01-pluggable"></span>django-pluggableappsettings | Not verified | The evaluated PyPI artifact does not declare requires&#95;python; no minimum is inferred. [django-pluggableappsettings-metadata](#evidence-django-pluggableappsettings-metadata) |
    | <span id="assessment-q01-djappsettings"></span>djappsettings | Not verified | The evaluated PyPI artifact does not declare requires&#95;python; no minimum is inferred. [djappsettings-metadata](#evidence-djappsettings-metadata) |
    | <span id="assessment-q01-drf"></span>djangorestframework | &gt;=3.10 | Declared requires&#95;python constraint; this is not a complete support matrix. [djangorestframework-metadata](#evidence-djangorestframework-metadata) |
    | <span id="assessment-q01-pydantic"></span>pydantic | &gt;=3.10 | Declared requires&#95;python constraint; this is not a complete support matrix. [pydantic-metadata](#evidence-pydantic-metadata) |

    <span id="feature-q02"></span>

    **Maximum tested Python version.** Highest Python version actually observed passing a documented check in this review; CI configuration alone does not qualify.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q02-zero"></span>django-zero-settings | 3.15.2 (regressions) | Highest Python version actually observed in the recorded local wheel regression pairs. [django-zero-settings-code-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-code-candidate-2-0-1-9f02305e1d01) [test django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-appconf"></span>django-appconf | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [django-appconf-code](#evidence-django-appconf-code) [test django-appconf-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-appconf-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-appsettings"></span>django-app-settings | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [django-app-settings-code](#evidence-django-app-settings-code) [test django-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-typed"></span>typed-app-settings | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [typed-app-settings-code](#evidence-typed-app-settings-code) [test typed-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-typed-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-yaa"></span>django-yaa-settings | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [django-yaa-settings-code](#evidence-django-yaa-settings-code) [test django-yaa-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-yaa-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-pluggable"></span>django-pluggableappsettings | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [django-pluggableappsettings-code](#evidence-django-pluggableappsettings-code) [test django-pluggableappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-pluggableappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-djappsettings"></span>djappsettings | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [djappsettings-code](#evidence-djappsettings-code) [test djappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-djappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-drf"></span>djangorestframework | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [djangorestframework-code](#evidence-djangorestframework-code) [test djangorestframework-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-djangorestframework-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q02-pydantic"></span>pydantic | 3.12.16 (probe) | Highest runtime observed in this review for a focused probe, not the upstream project's maximum supported version. [pydantic-code](#evidence-pydantic-code) [test pydantic-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-pydantic-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |

    <span id="feature-q03"></span>

    **Minimum supported Django version.** Lowest Django version explicitly declared/documented by the evaluated release.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q03-zero"></span>django-zero-settings | django&gt;=2.2.8 | Django requirement read from the local candidate wheel's METADATA before publication. [django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01) |
    | <span id="assessment-q03-appconf"></span>django-appconf | Not verified | Release metadata leaves Django unconstrained; release classifiers list 4.2, 5.1, 5.2 and 6.0 but do not declare a lower bound. [django-appconf-metadata](#evidence-django-appconf-metadata) |
    | <span id="assessment-q03-appsettings"></span>django-app-settings | 1.11 (classifier; no dependency bound) | Published release classifiers include Django 1.11; metadata has an unconstrained Django requirement. [django-app-settings-metadata](#evidence-django-app-settings-metadata) |
    | <span id="assessment-q03-typed"></span>typed-app-settings | Django &gt;=3.0 | Declared runtime requirement. [typed-app-settings-metadata](#evidence-typed-app-settings-metadata) |
    | <span id="assessment-q03-yaa"></span>django-yaa-settings | 2.2 (README) | Published release README states Django 2.2–3.1 support. [django-yaa-settings-readme](#evidence-django-yaa-settings-readme) |
    | <span id="assessment-q03-pluggable"></span>django-pluggableappsettings | 2.0 (README) | Published README requires Django &gt;=2.0; its tested-pair badge is narrower. [django-pluggableappsettings-readme](#evidence-django-pluggableappsettings-readme) |
    | <span id="assessment-q03-djappsettings"></span>djappsettings | Not verified | No minimum Django version is declared in the evaluated install requirements; no bound is inferred. [djappsettings-metadata](#evidence-djappsettings-metadata) |
    | <span id="assessment-q03-drf"></span>djangorestframework | Django &gt;=5.2 | Declared runtime requirement. [djangorestframework-metadata](#evidence-djangorestframework-metadata) |
    | <span id="assessment-q03-pydantic"></span>pydantic | N/A | BaseModel has no Django dependency/support matrix. The explicit adapter and Django itself determine the Django requirement. [pydantic-code](#evidence-pydantic-code) |

    <span id="feature-q04"></span>

    **Maximum tested Django version.** Highest Django version actually observed passing a documented check in this review; smoke scope is identified.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q04-zero"></span>django-zero-settings | 6.1.4 (regressions) | Highest Django version actually observed in the recorded local wheel regression pairs. [django-zero-settings-code-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-code-candidate-2-0-1-9f02305e1d01) [test django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-appconf"></span>django-appconf | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [django-appconf-code](#evidence-django-appconf-code) [test django-appconf-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-appconf-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-appsettings"></span>django-app-settings | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [django-app-settings-code](#evidence-django-app-settings-code) [test django-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-typed"></span>typed-app-settings | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [typed-app-settings-code](#evidence-typed-app-settings-code) [test typed-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-typed-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-yaa"></span>django-yaa-settings | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [django-yaa-settings-code](#evidence-django-yaa-settings-code) [test django-yaa-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-yaa-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-pluggable"></span>django-pluggableappsettings | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [django-pluggableappsettings-code](#evidence-django-pluggableappsettings-code) [test django-pluggableappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-pluggableappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-djappsettings"></span>djappsettings | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [djappsettings-code](#evidence-djappsettings-code) [test djappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-djappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-drf"></span>djangorestframework | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [djangorestframework-code](#evidence-djangorestframework-code) [test djangorestframework-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-djangorestframework-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q04-pydantic"></span>pydantic | 6.1.3 (probe) | Highest Django runtime observed in this review for a focused probe, not full compatibility certification. [pydantic-code](#evidence-pydantic-code) [test pydantic-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-pydantic-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570) |

    <span id="feature-q05"></span>

    **Supported Django LTS versions.** Specific Django LTS series supported by release documentation or an identified test/CI matrix, not inferred from loose version ranges.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q05-zero"></span>django-zero-settings | 2.2, 3.2, 4.2, 5.2 (configured CI) | Specific historical/current LTS evidence; this is not a promise that upstream Django still maintains these releases or that every pair passed. [django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01) |
    | <span id="assessment-q05-appconf"></span>django-appconf | 4.2, 5.2 (configured tox) | Specific historical/current LTS evidence; this is not a promise that upstream Django still maintains these releases or that every pair passed. [django-appconf-repo2](#evidence-django-appconf-repo2) |
    | <span id="assessment-q05-appsettings"></span>django-app-settings | 1.11, 2.2 (configured tox) | Specific historical/current LTS evidence; this is not a promise that upstream Django still maintains these releases or that every pair passed. [django-app-settings-repo4](#evidence-django-app-settings-repo4) |
    | <span id="assessment-q05-typed"></span>typed-app-settings | 3.2 (release classifier) | Specific historical/current LTS evidence; this is not a promise that upstream Django still maintains these releases or that every pair passed. [typed-app-settings-metadata](#evidence-typed-app-settings-metadata) |
    | <span id="assessment-q05-yaa"></span>django-yaa-settings | 2.2 (configured tox) | Specific historical/current LTS evidence; this is not a promise that upstream Django still maintains these releases or that every pair passed. [django-yaa-settings-repo3](#evidence-django-yaa-settings-repo3) |
    | <span id="assessment-q05-pluggable"></span>django-pluggableappsettings | 2.2, 3.2 (configured CI) | Specific historical/current LTS evidence; this is not a promise that upstream Django still maintains these releases or that every pair passed. [django-pluggableappsettings-repo1](#evidence-django-pluggableappsettings-repo1) |
    | <span id="assessment-q05-djappsettings"></span>djappsettings | Not verified | The reviewed tox config uses an unpinned Django dependency; it does not identify a Django LTS support matrix. [djappsettings-repo2](#evidence-djappsettings-repo2) |
    | <span id="assessment-q05-drf"></span>djangorestframework | 5.2 (declared minimum; verify pair matrix) | Specific historical/current LTS evidence; this is not a promise that upstream Django still maintains these releases or that every pair passed. [djangorestframework-metadata](#evidence-djangorestframework-metadata) |
    | <span id="assessment-q05-pydantic"></span>pydantic | N/A | BaseModel has no Django dependency/support matrix. The explicit adapter and Django itself determine the Django requirement. [pydantic-code](#evidence-pydantic-code) |

    <span id="feature-q06"></span>

    **Number of tested Python/Django combinations.** Count of distinct Python/Django pairs observed running the package regression suite; configured matrix counts are reported separately.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q06-zero"></span>django-zero-settings | 12 representative pairs | Recorded pairs passed the local wheel regression suite. [django-zero-settings-code-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-code-candidate-2-0-1-9f02305e1d01) [test django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570](#verification-django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570) |
    | <span id="assessment-q06-appconf"></span>django-appconf | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [django-appconf-repo](#evidence-django-appconf-repo) |
    | <span id="assessment-q06-appsettings"></span>django-app-settings | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [django-app-settings-repo](#evidence-django-app-settings-repo) |
    | <span id="assessment-q06-typed"></span>typed-app-settings | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [typed-app-settings-repo](#evidence-typed-app-settings-repo) |
    | <span id="assessment-q06-yaa"></span>django-yaa-settings | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [django-yaa-settings-repo](#evidence-django-yaa-settings-repo) |
    | <span id="assessment-q06-pluggable"></span>django-pluggableappsettings | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [django-pluggableappsettings-repo](#evidence-django-pluggableappsettings-repo) |
    | <span id="assessment-q06-djappsettings"></span>djappsettings | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [djappsettings-repo](#evidence-djappsettings-repo) |
    | <span id="assessment-q06-drf"></span>djangorestframework | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [djangorestframework-repo](#evidence-djangorestframework-repo) |
    | <span id="assessment-q06-pydantic"></span>pydantic | Not verified | No full upstream regression matrix was executed for this alternative; one focused Python/Django pair was probed. Configured CI targets are separate evidence. [pydantic-repo](#evidence-pydantic-repo) |

    <span id="feature-q07"></span>

    **Runtime dependencies.** Direct runtime requirements recorded by the evaluated artifact; incomplete metadata is identified.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q07-zero"></span>django-zero-settings | django&gt;=2.2.8 | Runtime dependencies read from the local candidate wheel's METADATA before publication. [django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01) |
    | <span id="assessment-q07-appconf"></span>django-appconf | django | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [django-appconf-metadata](#evidence-django-appconf-metadata) [django-appconf-code](#evidence-django-appconf-code) |
    | <span id="assessment-q07-appsettings"></span>django-app-settings | Django | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [django-app-settings-metadata](#evidence-django-app-settings-metadata) [django-app-settings-code](#evidence-django-app-settings-code) |
    | <span id="assessment-q07-typed"></span>typed-app-settings | Django&gt;=3.0 | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [typed-app-settings-metadata](#evidence-typed-app-settings-metadata) [typed-app-settings-code](#evidence-typed-app-settings-code) |
    | <span id="assessment-q07-yaa"></span>django-yaa-settings | None declared (metadata may be incomplete) | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [django-yaa-settings-metadata](#evidence-django-yaa-settings-metadata) [django-yaa-settings-code](#evidence-django-yaa-settings-code) |
    | <span id="assessment-q07-pluggable"></span>django-pluggableappsettings | None declared (metadata may be incomplete) | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [django-pluggableappsettings-metadata](#evidence-django-pluggableappsettings-metadata) [django-pluggableappsettings-code](#evidence-django-pluggableappsettings-code) |
    | <span id="assessment-q07-djappsettings"></span>djappsettings | None declared (metadata may be incomplete) | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [djappsettings-metadata](#evidence-djappsettings-metadata) [djappsettings-code](#evidence-djappsettings-code) |
    | <span id="assessment-q07-drf"></span>djangorestframework | django&gt;=5.2 | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [djangorestframework-metadata](#evidence-djangorestframework-metadata) [djangorestframework-code](#evidence-djangorestframework-code) |
    | <span id="assessment-q07-pydantic"></span>pydantic | annotated-types&gt;=0.6.0; pydantic-core==2.50.5; typing-extensions&gt;=4.16.0; typing-inspection&gt;=0.4.4 | Direct install requirements from evaluated artifact metadata. A missing Django requirement does not mean the imported Django code is independent of Django. [pydantic-metadata](#evidence-pydantic-metadata) [pydantic-code](#evidence-pydantic-code) |

    <span id="feature-q08"></span>

    **License.** License identifier/classifier recorded for the evaluated artifact, not a legal assessment.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q08-zero"></span>django-zero-settings | MIT | License read from the local candidate wheel's METADATA before publication. [django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01) |
    | <span id="assessment-q08-appconf"></span>django-appconf | BSD | Artifact license metadata/classifier; consult the release license text for full terms. [django-appconf-metadata](#evidence-django-appconf-metadata) |
    | <span id="assessment-q08-appsettings"></span>django-app-settings | ISC | Artifact license metadata/classifier; consult the release license text for full terms. [django-app-settings-metadata](#evidence-django-app-settings-metadata) |
    | <span id="assessment-q08-typed"></span>typed-app-settings | MIT License | Artifact license metadata/classifier; consult the release license text for full terms. [typed-app-settings-metadata](#evidence-typed-app-settings-metadata) |
    | <span id="assessment-q08-yaa"></span>django-yaa-settings | BSD | Artifact license metadata/classifier; consult the release license text for full terms. [django-yaa-settings-metadata](#evidence-django-yaa-settings-metadata) |
    | <span id="assessment-q08-pluggable"></span>django-pluggableappsettings | MIT License | Artifact license metadata/classifier; consult the release license text for full terms. [django-pluggableappsettings-metadata](#evidence-django-pluggableappsettings-metadata) |
    | <span id="assessment-q08-djappsettings"></span>djappsettings | BSD | Artifact license metadata/classifier; consult the release license text for full terms. [djappsettings-metadata](#evidence-djappsettings-metadata) |
    | <span id="assessment-q08-drf"></span>djangorestframework | BSD-3-Clause | Artifact license metadata/classifier; consult the release license text for full terms. [djangorestframework-metadata](#evidence-djangorestframework-metadata) |
    | <span id="assessment-q08-pydantic"></span>pydantic | MIT | Artifact license metadata/classifier; consult the release license text for full terms. [pydantic-metadata](#evidence-pydantic-metadata) |

    <span id="feature-q09"></span>

    **Latest stable release.** Latest non-prerelease version reported by PyPI at the dated review; evaluated versions are recorded separately.

    PyPI reported this stable version at review time; it is recorded separately from the evaluated version.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q09-zero"></span>django-zero-settings | 2.0.0 | [django-zero-settings-latest](#evidence-django-zero-settings-latest) |
    | <span id="assessment-q09-appconf"></span>django-appconf | 1.2.0 | [django-appconf-latest](#evidence-django-appconf-latest) |
    | <span id="assessment-q09-appsettings"></span>django-app-settings | 0.7.2 | [django-app-settings-latest](#evidence-django-app-settings-latest) |
    | <span id="assessment-q09-typed"></span>typed-app-settings | 0.4 | [typed-app-settings-latest](#evidence-typed-app-settings-latest) |
    | <span id="assessment-q09-yaa"></span>django-yaa-settings | 1.1.0 | [django-yaa-settings-latest](#evidence-django-yaa-settings-latest) |
    | <span id="assessment-q09-pluggable"></span>django-pluggableappsettings | 2.1.0 | [django-pluggableappsettings-latest](#evidence-django-pluggableappsettings-latest) |
    | <span id="assessment-q09-djappsettings"></span>djappsettings | 0.4.0 | [djappsettings-latest](#evidence-djappsettings-latest) |
    | <span id="assessment-q09-drf"></span>djangorestframework | 3.18.3 | [djangorestframework-latest](#evidence-djangorestframework-latest) |
    | <span id="assessment-q09-pydantic"></span>pydantic | 2.14.4 | [pydantic-latest](#evidence-pydantic-latest) |

    <span id="feature-q10"></span>

    **Latest release date.** Earliest artifact upload date for the reported latest stable release, in UTC.

    Earliest artifact upload date for the reported release, UTC.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q10-zero"></span>django-zero-settings | 2026-12-28 | [django-zero-settings-latest](#evidence-django-zero-settings-latest) |
    | <span id="assessment-q10-appconf"></span>django-appconf | 2025-11-08 | [django-appconf-latest](#evidence-django-appconf-latest) |
    | <span id="assessment-q10-appsettings"></span>django-app-settings | 2023-09-07 | [django-app-settings-latest](#evidence-django-app-settings-latest) |
    | <span id="assessment-q10-typed"></span>typed-app-settings | 2025-06-02 | [typed-app-settings-latest](#evidence-typed-app-settings-latest) |
    | <span id="assessment-q10-yaa"></span>django-yaa-settings | 2020-07-22 | [django-yaa-settings-latest](#evidence-django-yaa-settings-latest) |
    | <span id="assessment-q10-pluggable"></span>django-pluggableappsettings | 2022-01-20 | [django-pluggableappsettings-latest](#evidence-django-pluggableappsettings-latest) |
    | <span id="assessment-q10-djappsettings"></span>djappsettings | 2015-08-07 | [djappsettings-latest](#evidence-djappsettings-latest) |
    | <span id="assessment-q10-drf"></span>djangorestframework | 2026-10-06 | [djangorestframework-latest](#evidence-djangorestframework-latest) |
    | <span id="assessment-q10-pydantic"></span>pydantic | 2026-11-19 | [pydantic-latest](#evidence-pydantic-latest) |

    <span id="feature-q11"></span>

    **Automated testing.** An automated test suite is present in the evaluated source or identified repository revision.

    - <span id="assessment-q11-zero"></span>**django-zero-settings — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [django-zero-settings-code-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-code-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q11-appconf"></span>**django-appconf — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [django-appconf-code](#evidence-django-appconf-code) 
    - <span id="assessment-q11-appsettings"></span>**django-app-settings — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [django-app-settings-code](#evidence-django-app-settings-code) 
    - <span id="assessment-q11-typed"></span>**typed-app-settings — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [typed-app-settings-code](#evidence-typed-app-settings-code) 
    - <span id="assessment-q11-yaa"></span>**django-yaa-settings — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [django-yaa-settings-code](#evidence-django-yaa-settings-code) 
    - <span id="assessment-q11-pluggable"></span>**django-pluggableappsettings — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [django-pluggableappsettings-code](#evidence-django-pluggableappsettings-code) 
    - <span id="assessment-q11-djappsettings"></span>**djappsettings — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [djappsettings-code](#evidence-djappsettings-code) 
    - <span id="assessment-q11-drf"></span>**djangorestframework — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [djangorestframework-code](#evidence-djangorestframework-code) 
    - <span id="assessment-q11-pydantic"></span>**pydantic — ✅ Native.** The evaluated source distribution includes automated tests; this is evidence of test presence, not a green upstream run. [pydantic-code](#evidence-pydantic-code) 

    <span id="feature-q12"></span>

    **Continuous integration.** A CI configuration exists at an identified repository revision; this does not establish green runs or an active service.

    - <span id="assessment-q12-zero"></span>**django-zero-settings — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [django-zero-settings-repo-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-repo-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q12-appconf"></span>**django-appconf — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [django-appconf-repo](#evidence-django-appconf-repo) 
    - <span id="assessment-q12-appsettings"></span>**django-app-settings — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [django-app-settings-repo](#evidence-django-app-settings-repo) 
    - <span id="assessment-q12-typed"></span>**typed-app-settings — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [typed-app-settings-repo](#evidence-typed-app-settings-repo) 
    - <span id="assessment-q12-yaa"></span>**django-yaa-settings — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [django-yaa-settings-repo](#evidence-django-yaa-settings-repo) 
    - <span id="assessment-q12-pluggable"></span>**django-pluggableappsettings — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [django-pluggableappsettings-repo](#evidence-django-pluggableappsettings-repo) 
    - <span id="assessment-q12-djappsettings"></span>**djappsettings — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [djappsettings-repo](#evidence-djappsettings-repo) 
    - <span id="assessment-q12-drf"></span>**djangorestframework — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [djangorestframework-repo](#evidence-djangorestframework-repo) 
    - <span id="assessment-q12-pydantic"></span>**pydantic — ✅ Native.** The inspected repository snapshot includes CI workflow configuration. Whether the service currently runs successfully was not established. [pydantic-repo](#evidence-pydantic-repo) 

    <span id="feature-q13"></span>

    **Static analysis.** A repository workflow/configuration runs lint or other static analysis.

    - <span id="assessment-q13-zero"></span>**django-zero-settings — ✅ Native.** The inspected CI/tox configuration defines a lint/static-analysis command; a configured command is not a verified green run. [django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q13-appconf"></span>**django-appconf — ✅ Native.** The inspected CI/tox configuration defines a lint/static-analysis command; a configured command is not a verified green run. [django-appconf-repo2](#evidence-django-appconf-repo2) 
    - <span id="assessment-q13-appsettings"></span>**django-app-settings — ✅ Native.** The inspected CI/tox configuration defines a lint/static-analysis command; a configured command is not a verified green run. [django-app-settings-repo1](#evidence-django-app-settings-repo1) [django-app-settings-repo4](#evidence-django-app-settings-repo4) 
    - <span id="assessment-q13-typed"></span>**typed-app-settings — ❔ Not verified.** This review did not trace a configured lint/static-analysis command through the inspected CI entry points; test presence is separate. [typed-app-settings-repo](#evidence-typed-app-settings-repo) 
    - <span id="assessment-q13-yaa"></span>**django-yaa-settings — ❔ Not verified.** This review did not trace a configured lint/static-analysis command through the inspected CI entry points; test presence is separate. [django-yaa-settings-repo](#evidence-django-yaa-settings-repo) 
    - <span id="assessment-q13-pluggable"></span>**django-pluggableappsettings — ❔ Not verified.** This review did not trace a configured lint/static-analysis command through the inspected CI entry points; test presence is separate. [django-pluggableappsettings-repo](#evidence-django-pluggableappsettings-repo) 
    - <span id="assessment-q13-djappsettings"></span>**djappsettings — ✅ Native.** The inspected CI/tox configuration defines a lint/static-analysis command; a configured command is not a verified green run. [djappsettings-repo2](#evidence-djappsettings-repo2) 
    - <span id="assessment-q13-drf"></span>**djangorestframework — ❔ Not verified.** This review did not trace a configured lint/static-analysis command through the inspected CI entry points; test presence is separate. [djangorestframework-repo](#evidence-djangorestframework-repo) 
    - <span id="assessment-q13-pydantic"></span>**pydantic — ✅ Native.** The inspected CI/tox configuration defines a lint/static-analysis command; a configured command is not a verified green run. [pydantic-repo3](#evidence-pydantic-repo3) 

    <span id="feature-q14"></span>

    **Type checking in CI.** A repository workflow runs a static Python type checker, not just lint.

    - <span id="assessment-q14-zero"></span>**django-zero-settings — ✅ Native.** The inspected repository configuration includes a static Python type-checking step. [django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q14-appconf"></span>**django-appconf — ❔ Not verified.** No executed type-checking job was established for the reviewed snapshot. Lint/test jobs or typed source alone do not prove a type-checking CI step. [django-appconf-repo](#evidence-django-appconf-repo) 
    - <span id="assessment-q14-appsettings"></span>**django-app-settings — ✅ Native.** The inspected repository configuration includes a static Python type-checking step. [django-app-settings-repo1](#evidence-django-app-settings-repo1) [django-app-settings-repo4](#evidence-django-app-settings-repo4) 
    - <span id="assessment-q14-typed"></span>**typed-app-settings — ❔ Not verified.** No executed type-checking job was established for the reviewed snapshot. Lint/test jobs or typed source alone do not prove a type-checking CI step. [typed-app-settings-repo](#evidence-typed-app-settings-repo) 
    - <span id="assessment-q14-yaa"></span>**django-yaa-settings — ❔ Not verified.** No executed type-checking job was established for the reviewed snapshot. Lint/test jobs or typed source alone do not prove a type-checking CI step. [django-yaa-settings-repo](#evidence-django-yaa-settings-repo) 
    - <span id="assessment-q14-pluggable"></span>**django-pluggableappsettings — ❔ Not verified.** No executed type-checking job was established for the reviewed snapshot. Lint/test jobs or typed source alone do not prove a type-checking CI step. [django-pluggableappsettings-repo](#evidence-django-pluggableappsettings-repo) 
    - <span id="assessment-q14-djappsettings"></span>**djappsettings — ❔ Not verified.** No executed type-checking job was established for the reviewed snapshot. Lint/test jobs or typed source alone do not prove a type-checking CI step. [djappsettings-repo](#evidence-djappsettings-repo) 
    - <span id="assessment-q14-drf"></span>**djangorestframework — ❔ Not verified.** No executed type-checking job was established for the reviewed snapshot. Lint/test jobs or typed source alone do not prove a type-checking CI step. [djangorestframework-repo](#evidence-djangorestframework-repo) 
    - <span id="assessment-q14-pydantic"></span>**pydantic — ✅ Native.** The inspected repository configuration includes a static Python type-checking step. [pydantic-repo3](#evidence-pydantic-repo3) 

    <span id="feature-q15"></span>

    **Automated package publishing.** An identified repository workflow publishes Python package artifacts automatically; manual uploads do not qualify.

    - <span id="assessment-q15-zero"></span>**django-zero-settings — ✅ Native.** An inspected release workflow/configuration publishes package artifacts. This does not establish that its credentials/service currently work. [django-zero-settings-repo2-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-repo2-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q15-appconf"></span>**django-appconf — ❔ Not verified.** An automated Python package publishing workflow was not established from the reviewed CI/repository files; existing releases alone do not prove publishing automation. [django-appconf-repo](#evidence-django-appconf-repo) 
    - <span id="assessment-q15-appsettings"></span>**django-app-settings — ❔ Not verified.** An automated Python package publishing workflow was not established from the reviewed CI/repository files; existing releases alone do not prove publishing automation. [django-app-settings-repo](#evidence-django-app-settings-repo) 
    - <span id="assessment-q15-typed"></span>**typed-app-settings — ✅ Native.** An inspected release workflow/configuration publishes package artifacts. This does not establish that its credentials/service currently work. [typed-app-settings-repo1](#evidence-typed-app-settings-repo1) 
    - <span id="assessment-q15-yaa"></span>**django-yaa-settings — ✅ Native.** An inspected release workflow/configuration publishes package artifacts. This does not establish that its credentials/service currently work. [django-yaa-settings-repo1](#evidence-django-yaa-settings-repo1) 
    - <span id="assessment-q15-pluggable"></span>**django-pluggableappsettings — ❔ Not verified.** An automated Python package publishing workflow was not established from the reviewed CI/repository files; existing releases alone do not prove publishing automation. [django-pluggableappsettings-repo](#evidence-django-pluggableappsettings-repo) 
    - <span id="assessment-q15-djappsettings"></span>**djappsettings — ❔ Not verified.** An automated Python package publishing workflow was not established from the reviewed CI/repository files; existing releases alone do not prove publishing automation. [djappsettings-repo](#evidence-djappsettings-repo) 
    - <span id="assessment-q15-drf"></span>**djangorestframework — ✅ Native.** An inspected release workflow/configuration publishes package artifacts. This does not establish that its credentials/service currently work. [djangorestframework-repo4](#evidence-djangorestframework-repo4) 
    - <span id="assessment-q15-pydantic"></span>**pydantic — ✅ Native.** An inspected release workflow/configuration publishes package artifacts. This does not establish that its credentials/service currently work. [pydantic-repo3](#evidence-pydantic-repo3) 

    <span id="feature-q16"></span>

    **Documentation availability.** Official user documentation or a maintained package README is available.

    - <span id="assessment-q16-zero"></span>**django-zero-settings — ✅ Native.** The release has official source/user documentation or a published package README. [django-zero-settings-readme-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-readme-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q16-appconf"></span>**django-appconf — ✅ Native.** The release has official source/user documentation or a published package README. [django-appconf-readme](#evidence-django-appconf-readme) 
    - <span id="assessment-q16-appsettings"></span>**django-app-settings — ✅ Native.** The release has official source/user documentation or a published package README. [django-app-settings-readme](#evidence-django-app-settings-readme) 
    - <span id="assessment-q16-typed"></span>**typed-app-settings — ✅ Native.** The release has official source/user documentation or a published package README. [typed-app-settings-readme](#evidence-typed-app-settings-readme) 
    - <span id="assessment-q16-yaa"></span>**django-yaa-settings — ✅ Native.** The release has official source/user documentation or a published package README. [django-yaa-settings-readme](#evidence-django-yaa-settings-readme) 
    - <span id="assessment-q16-pluggable"></span>**django-pluggableappsettings — ✅ Native.** The release has official source/user documentation or a published package README. [django-pluggableappsettings-readme](#evidence-django-pluggableappsettings-readme) 
    - <span id="assessment-q16-djappsettings"></span>**djappsettings — ✅ Native.** The release has official source/user documentation or a published package README. [djappsettings-readme](#evidence-djappsettings-readme) 
    - <span id="assessment-q16-drf"></span>**djangorestframework — ✅ Native.** The release has official source/user documentation or a published package README. [djangorestframework-readme](#evidence-djangorestframework-readme) 
    - <span id="assessment-q16-pydantic"></span>**pydantic — ✅ Native.** The release has official source/user documentation or a published package README. [pydantic-readme](#evidence-pydantic-readme) 

    <span id="feature-q17"></span>

    **Migration documentation.** Official instructions specifically explain migration between incompatible configuration APIs.

    - <span id="assessment-q17-zero"></span>**django-zero-settings — ✅ Native.** Working-tree source pages include usage/migration-v2.md and contributing/changelog.md. Publication of new pages is pending; release API remains v2. [django-zero-settings-current-docs-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-current-docs-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q17-appconf"></span>**django-appconf — ❔ Not verified.** A dedicated incompatible-API migration guide was not established in the reviewed release README/source documentation. [django-appconf-readme](#evidence-django-appconf-readme) 
    - <span id="assessment-q17-appsettings"></span>**django-app-settings — ⚠️ Partial/manual.** Published README/changelog includes API-change guidance, but a complete dedicated migration procedure was not established. [django-app-settings-readme](#evidence-django-app-settings-readme) 
    - <span id="assessment-q17-typed"></span>**typed-app-settings — ⚠️ Partial/manual.** Published README/changelog includes API-change guidance, but a complete dedicated migration procedure was not established. [typed-app-settings-readme](#evidence-typed-app-settings-readme) 
    - <span id="assessment-q17-yaa"></span>**django-yaa-settings — ⚠️ Partial/manual.** Published README/changelog includes API-change guidance, but a complete dedicated migration procedure was not established. [django-yaa-settings-readme](#evidence-django-yaa-settings-readme) 
    - <span id="assessment-q17-pluggable"></span>**django-pluggableappsettings — ⚠️ Partial/manual.** Published README/changelog includes API-change guidance, but a complete dedicated migration procedure was not established. [django-pluggableappsettings-readme](#evidence-django-pluggableappsettings-readme) 
    - <span id="assessment-q17-djappsettings"></span>**djappsettings — ❔ Not verified.** A dedicated incompatible-API migration guide was not established in the reviewed release README/source documentation. [djappsettings-readme](#evidence-djappsettings-readme) 
    - <span id="assessment-q17-drf"></span>**djangorestframework — ✅ Native.** Official release/migration documentation explains backwards-incompatible changes. Online documentation is separate from the evaluated source artifact. [djangorestframework-release-docs](#evidence-djangorestframework-release-docs) 
    - <span id="assessment-q17-pydantic"></span>**pydantic — ✅ Native.** Official release/migration documentation explains backwards-incompatible changes. Online documentation is separate from the evaluated source artifact. [pydantic-release-docs](#evidence-pydantic-release-docs) 

    <span id="feature-q18"></span>

    **Release changelog.** Official release history/changelog is present.

    - <span id="assessment-q18-zero"></span>**django-zero-settings — ✅ Native.** Working-tree source pages include usage/migration-v2.md and contributing/changelog.md. Publication of new pages is pending; release API remains v2. [django-zero-settings-current-docs-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-current-docs-candidate-2-0-1-9f02305e1d01) 
    - <span id="assessment-q18-appconf"></span>**django-appconf — ✅ Native.** Official release/source documentation includes a changelog or release-history section. [django-appconf-readme](#evidence-django-appconf-readme) [django-appconf-code](#evidence-django-appconf-code) 
    - <span id="assessment-q18-appsettings"></span>**django-app-settings — ✅ Native.** Official release/source documentation includes a changelog or release-history section. [django-app-settings-readme](#evidence-django-app-settings-readme) [django-app-settings-code](#evidence-django-app-settings-code) 
    - <span id="assessment-q18-typed"></span>**typed-app-settings — ✅ Native.** Official release/source documentation includes a changelog or release-history section. [typed-app-settings-readme](#evidence-typed-app-settings-readme) [typed-app-settings-code](#evidence-typed-app-settings-code) 
    - <span id="assessment-q18-yaa"></span>**django-yaa-settings — ✅ Native.** Official release/source documentation includes a changelog or release-history section. [django-yaa-settings-readme](#evidence-django-yaa-settings-readme) [django-yaa-settings-code](#evidence-django-yaa-settings-code) 
    - <span id="assessment-q18-pluggable"></span>**django-pluggableappsettings — ✅ Native.** Official release/source documentation includes a changelog or release-history section. [django-pluggableappsettings-readme](#evidence-django-pluggableappsettings-readme) [django-pluggableappsettings-code](#evidence-django-pluggableappsettings-code) 
    - <span id="assessment-q18-djappsettings"></span>**djappsettings — ❔ Not verified.** A release changelog was not established from the reviewed README/source paths. [djappsettings-readme](#evidence-djappsettings-readme) 
    - <span id="assessment-q18-drf"></span>**djangorestframework — ✅ Native.** Official release/migration documentation explains backwards-incompatible changes. Online documentation is separate from the evaluated source artifact. [djangorestframework-release-docs](#evidence-djangorestframework-release-docs) 
    - <span id="assessment-q18-pydantic"></span>**pydantic — ✅ Native.** Official release/migration documentation explains backwards-incompatible changes. Online documentation is separate from the evaluated source artifact. [pydantic-changelog](#evidence-pydantic-changelog) 

    <span id="feature-q19"></span>

    **Maintenance activity.** Report the timestamp of an identified latest repository commit; age alone is not a maintenance-quality rating.

    Observed repository commit timestamp; this alone is not a quality, responsiveness or abandonment rating.

    | Approach | Recorded value | Notes and evidence |
    | --- | --- | --- |
    | <span id="assessment-q19-zero"></span>django-zero-settings | 2026-12-28T04:52:00Z | [django-zero-settings-repo](#evidence-django-zero-settings-repo) |
    | <span id="assessment-q19-appconf"></span>django-appconf | 2025-12-08T17:21:30Z | [django-appconf-repo](#evidence-django-appconf-repo) |
    | <span id="assessment-q19-appsettings"></span>django-app-settings | 2023-09-07T13:29:50Z | [django-app-settings-repo](#evidence-django-app-settings-repo) |
    | <span id="assessment-q19-typed"></span>typed-app-settings | 2025-07-08T20:42:53Z | [typed-app-settings-repo](#evidence-typed-app-settings-repo) |
    | <span id="assessment-q19-yaa"></span>django-yaa-settings | 2023-05-01T10:13:28Z | [django-yaa-settings-repo](#evidence-django-yaa-settings-repo) |
    | <span id="assessment-q19-pluggable"></span>django-pluggableappsettings | 2022-01-20T22:05:21Z | [django-pluggableappsettings-repo](#evidence-django-pluggableappsettings-repo) |
    | <span id="assessment-q19-djappsettings"></span>djappsettings | 2015-08-07T19:29:09Z | [djappsettings-repo](#evidence-djappsettings-repo) |
    | <span id="assessment-q19-drf"></span>djangorestframework | 2026-12-26T10:31:07Z | [djangorestframework-repo](#evidence-djangorestframework-repo) |
    | <span id="assessment-q19-pydantic"></span>pydantic | 2026-12-27T14:27:19Z | [pydantic-repo](#evidence-pydantic-repo) |

<!-- comparison:details:end -->

## Technical review details

<!-- comparison:references:start -->

Evaluated against the local release candidate. Metadata and executed checks are refreshed automatically; feature descriptions and assessments remain maintained review input. The human review date and dated PyPI observations are preserved.

Reviewed on **2026-12-28**. Versions and test observations are a dated snapshot.

[Download the comparison data](comparison.json). Source distributions are linked with the inspected member paths; repository revisions and test observations are distinguished from release requirements.

Declared compatibility, configured CI targets and observed passing tests are separate evidence. A focused probe does not establish a full support matrix.

| Approach | Evaluated version | Evidence |
| --- | --- | --- |
| Django Zero Settings | 2.0.1 | [django-zero-settings-readme-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-readme-candidate-2-0-1-9f02305e1d01) [django-zero-settings-code-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-code-candidate-2-0-1-9f02305e1d01) [django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01) [django-zero-settings-repo-candidate-2-0-1-9f02305e1d01](#evidence-django-zero-settings-repo-candidate-2-0-1-9f02305e1d01) |
| django-appconf | 1.2.0 | [django-appconf-readme](#evidence-django-appconf-readme) [django-appconf-code](#evidence-django-appconf-code) [django-appconf-metadata](#evidence-django-appconf-metadata) [django-appconf-repo](#evidence-django-appconf-repo) |
| django-app-settings | 0.7.2 | [django-app-settings-readme](#evidence-django-app-settings-readme) [django-app-settings-code](#evidence-django-app-settings-code) [django-app-settings-metadata](#evidence-django-app-settings-metadata) [django-app-settings-repo](#evidence-django-app-settings-repo) |
| typed-app-settings | 0.4 | [typed-app-settings-readme](#evidence-typed-app-settings-readme) [typed-app-settings-code](#evidence-typed-app-settings-code) [typed-app-settings-metadata](#evidence-typed-app-settings-metadata) [typed-app-settings-repo](#evidence-typed-app-settings-repo) |
| django-yaa-settings | 1.1.0 | [django-yaa-settings-readme](#evidence-django-yaa-settings-readme) [django-yaa-settings-code](#evidence-django-yaa-settings-code) [django-yaa-settings-metadata](#evidence-django-yaa-settings-metadata) [django-yaa-settings-repo](#evidence-django-yaa-settings-repo) |
| django-pluggableappsettings | 2.1.0 | [django-pluggableappsettings-readme](#evidence-django-pluggableappsettings-readme) [django-pluggableappsettings-code](#evidence-django-pluggableappsettings-code) [django-pluggableappsettings-metadata](#evidence-django-pluggableappsettings-metadata) [django-pluggableappsettings-repo](#evidence-django-pluggableappsettings-repo) |
| djappsettings | 0.4.0 | [djappsettings-readme](#evidence-djappsettings-readme) [djappsettings-code](#evidence-djappsettings-code) [djappsettings-metadata](#evidence-djappsettings-metadata) [djappsettings-repo](#evidence-djappsettings-repo) |
| djangorestframework (APISettings) | 3.18.3 | [djangorestframework-readme](#evidence-djangorestframework-readme) [djangorestframework-code](#evidence-djangorestframework-code) [djangorestframework-metadata](#evidence-djangorestframework-metadata) [djangorestframework-repo](#evidence-djangorestframework-repo) |
| Pydantic + Django adapter | 2.14.4 | [pydantic-readme](#evidence-pydantic-readme) [pydantic-code](#evidence-pydantic-code) [pydantic-metadata](#evidence-pydantic-metadata) [pydantic-repo](#evidence-pydantic-repo) |
| Native Django | 6.1.3 | [django-readme](#evidence-django-readme) [django-code](#evidence-django-code) [django-metadata](#evidence-django-metadata) [django-repo](#evidence-django-repo) |

<span id="source-references"></span>

??? note "Source references"

    <span id="evidence-zero-code"></span>

    <span id="evidence-django-zero-settings-code"></span>

    - **django-zero-settings-code:** [django-zero-settings evaluated source distribution](https://files.pythonhosted.org/packages/24/dd/ac7df348eb3e9bff891298779798099d2a0ce7a122802867024d762b54ea/django_zero_settings-2.0.0.tar.gz), evaluated 2.0.0. Members: zero&#95;settings/settings.py, zero&#95;settings/&#95;configuration.py, zero&#95;settings/&#95;declarations.py, zero&#95;settings/&#95;typing.py, zero&#95;settings/&#95;deprecation.py, zero&#95;settings/&#95;versions.py. SHA256: da15b48af1f39a1dae8632c7377e7cb0ebf624a03f426184d4ede5ff959619a1 Additional members: tests/test.py, tests/test&#95;types.py, tests/test&#95;lazy.py, tests/test&#95;versions.py.
    <span id="evidence-zero-metadata"></span>

    <span id="evidence-django-zero-settings-metadata"></span>

    - **django-zero-settings-metadata:** [django-zero-settings release metadata](https://pypi.org/pypi/django-zero-settings/2.0.0/json), evaluated 2.0.0. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-zero-readme"></span>

    <span id="evidence-django-zero-settings-readme"></span>

    - **django-zero-settings-readme:** [django-zero-settings published release documentation](https://pypi.org/project/django-zero-settings/2.0.0/), evaluated 2.0.0. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-zero-repo"></span>

    <span id="evidence-django-zero-settings-repo"></span>

    - **django-zero-settings-repo:** [django-zero-settings repository snapshot](https://github.com/aasmpro/django-zero-settings/tree/24afebdd7d48dd3e6057b721a9333ac89144d89c), evaluated 24afebdd7d48dd3e6057b721a9333ac89144d89c. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2026-12-28T04:52:00Z.
    <span id="evidence-zero-repo2"></span>

    <span id="evidence-django-zero-settings-repo2"></span>

    - **django-zero-settings-repo2:** [django-zero-settings .github/workflows/publish.yml](https://github.com/aasmpro/django-zero-settings/blob/24afebdd7d48dd3e6057b721a9333ac89144d89c/.github/workflows/publish.yml), evaluated 24afebdd7d48dd3e6057b721a9333ac89144d89c. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-zero-repo3"></span>

    <span id="evidence-django-zero-settings-repo3"></span>

    - **django-zero-settings-repo3:** [django-zero-settings .github/workflows/tests.yml](https://github.com/aasmpro/django-zero-settings/blob/24afebdd7d48dd3e6057b721a9333ac89144d89c/.github/workflows/tests.yml), evaluated 24afebdd7d48dd3e6057b721a9333ac89144d89c. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-appconf-code"></span>

    <span id="evidence-django-appconf-code"></span>

    - **django-appconf-code:** [django-appconf evaluated source distribution](https://files.pythonhosted.org/packages/d1/a2/e58bec8d7941b914af52a67c35b5709eceed2caa2848f28437f1666ed668/django_appconf-1.2.0.tar.gz), evaluated 1.2.0. Members: appconf/base.py. SHA256: 15a88d60dd942d6059f467412fe4581db632ef03018a3c183fb415d6fc9e5cec
    <span id="evidence-appconf-metadata"></span>

    <span id="evidence-django-appconf-metadata"></span>

    - **django-appconf-metadata:** [django-appconf release metadata](https://pypi.org/pypi/django-appconf/1.2.0/json), evaluated 1.2.0. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-appconf-readme"></span>

    <span id="evidence-django-appconf-readme"></span>

    - **django-appconf-readme:** [django-appconf published release documentation](https://pypi.org/project/django-appconf/1.2.0/), evaluated 1.2.0. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-appconf-repo"></span>

    <span id="evidence-django-appconf-repo"></span>

    - **django-appconf-repo:** [django-appconf repository snapshot](https://github.com/django-compressor/django-appconf/tree/f44a2d61c60b574fb6aa866fea50dfcdb5e6257b), evaluated f44a2d61c60b574fb6aa866fea50dfcdb5e6257b. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2025-12-08T17:21:30Z.
    <span id="evidence-appconf-repo2"></span>

    <span id="evidence-django-appconf-repo2"></span>

    - **django-appconf-repo2:** [django-appconf tox.ini](https://github.com/django-compressor/django-appconf/blob/f44a2d61c60b574fb6aa866fea50dfcdb5e6257b/tox.ini), evaluated f44a2d61c60b574fb6aa866fea50dfcdb5e6257b. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-appsettings-code"></span>

    <span id="evidence-django-app-settings-code"></span>

    - **django-app-settings-code:** [django-app-settings evaluated source distribution](https://files.pythonhosted.org/packages/c4/27/7141e90d1e4984722a5d0dc0c50203bdc14832a58e481cd89f2a1c87652d/django-app-settings-0.7.2.tar.gz), evaluated 0.7.2. Members: src/appsettings/&#95;&#95;init&#95;&#95;.py, src/appsettings/settings.py, src/appsettings/validators.py. SHA256: 9223480aeef00dec8f89ee603454309993726b263f4f975ee7be98918c5ae27b
    <span id="evidence-appsettings-metadata"></span>

    <span id="evidence-django-app-settings-metadata"></span>

    - **django-app-settings-metadata:** [django-app-settings release metadata](https://pypi.org/pypi/django-app-settings/0.7.2/json), evaluated 0.7.2. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-appsettings-readme"></span>

    <span id="evidence-django-app-settings-readme"></span>

    - **django-app-settings-readme:** [django-app-settings published release documentation](https://pypi.org/project/django-app-settings/0.7.2/), evaluated 0.7.2. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-appsettings-repo"></span>

    <span id="evidence-django-app-settings-repo"></span>

    - **django-app-settings-repo:** [django-app-settings repository snapshot](https://github.com/pawamoy/django-appsettings/tree/720eb39e5efc7debc2cd6aec7950a5542a7c3044), evaluated 720eb39e5efc7debc2cd6aec7950a5542a7c3044. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2023-09-07T13:29:50Z.
    <span id="evidence-appsettings-repo1"></span>

    <span id="evidence-django-app-settings-repo1"></span>

    - **django-app-settings-repo1:** [django-app-settings .travis.yml](https://github.com/pawamoy/django-appsettings/blob/720eb39e5efc7debc2cd6aec7950a5542a7c3044/.travis.yml), evaluated 720eb39e5efc7debc2cd6aec7950a5542a7c3044. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-appsettings-repo4"></span>

    <span id="evidence-django-app-settings-repo4"></span>

    - **django-app-settings-repo4:** [django-app-settings tox.ini](https://github.com/pawamoy/django-appsettings/blob/720eb39e5efc7debc2cd6aec7950a5542a7c3044/tox.ini), evaluated 720eb39e5efc7debc2cd6aec7950a5542a7c3044. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-typed-code"></span>

    <span id="evidence-typed-app-settings-code"></span>

    - **typed-app-settings-code:** [typed-app-settings evaluated source distribution](https://files.pythonhosted.org/packages/45/df/ab40b1b3e3998f1fc6ee56ee06f11b00a96a85e0ed83af7bfabb49f068b0/typed_app_settings-0.4.tar.gz), evaluated 0.4. Members: src/typed&#95;app&#95;settings/&#95;lib.py. SHA256: f5a394d8d73b61dc9bc0349d569954ad5dc15d3b530c18b705a41ccc90f6f621
    <span id="evidence-typed-metadata"></span>

    <span id="evidence-typed-app-settings-metadata"></span>

    - **typed-app-settings-metadata:** [typed-app-settings release metadata](https://pypi.org/pypi/typed-app-settings/0.4/json), evaluated 0.4. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-typed-readme"></span>

    <span id="evidence-typed-app-settings-readme"></span>

    - **typed-app-settings-readme:** [typed-app-settings published release documentation](https://pypi.org/project/typed-app-settings/0.4/), evaluated 0.4. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-typed-repo"></span>

    <span id="evidence-typed-app-settings-repo"></span>

    - **typed-app-settings-repo:** [typed-app-settings repository snapshot](https://github.com/tkrapp/django-typed-app-settings/tree/25f5b29faae3e6e6874afd556ec1d4b206e7c053), evaluated 25f5b29faae3e6e6874afd556ec1d4b206e7c053. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2025-07-08T20:42:53Z.
    <span id="evidence-typed-repo1"></span>

    <span id="evidence-typed-app-settings-repo1"></span>

    - **typed-app-settings-repo1:** [typed-app-settings .github/workflows/publish-package.yml](https://github.com/tkrapp/django-typed-app-settings/blob/25f5b29faae3e6e6874afd556ec1d4b206e7c053/.github/workflows/publish-package.yml), evaluated 25f5b29faae3e6e6874afd556ec1d4b206e7c053. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-yaa-code"></span>

    <span id="evidence-django-yaa-settings-code"></span>

    - **django-yaa-settings-code:** [django-yaa-settings evaluated source distribution](https://files.pythonhosted.org/packages/3e/62/215259ab49a5c4877b6c966c10a7270f93a3501e3f5aeed034d823d03c30/django-yaa-settings-1.1.0.tar.gz), evaluated 1.1.0. Members: yaa&#95;settings/app&#95;settings.py. SHA256: 7cd3e7fdb4cf632394dd3872734bb92dd3de4394ddc760fa8a2d33cc645e4971
    <span id="evidence-yaa-metadata"></span>

    <span id="evidence-django-yaa-settings-metadata"></span>

    - **django-yaa-settings-metadata:** [django-yaa-settings release metadata](https://pypi.org/pypi/django-yaa-settings/1.1.0/json), evaluated 1.1.0. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-yaa-readme"></span>

    <span id="evidence-django-yaa-settings-readme"></span>

    - **django-yaa-settings-readme:** [django-yaa-settings published release documentation](https://pypi.org/project/django-yaa-settings/1.1.0/), evaluated 1.1.0. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-yaa-repo"></span>

    <span id="evidence-django-yaa-settings-repo"></span>

    - **django-yaa-settings-repo:** [django-yaa-settings repository snapshot](https://github.com/radiac/django-yaa-settings/tree/21ae2774ccbd3135ab9a2f361cf1c6077b2cf211), evaluated 21ae2774ccbd3135ab9a2f361cf1c6077b2cf211. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2023-05-01T10:13:28Z.
    <span id="evidence-yaa-repo1"></span>

    <span id="evidence-django-yaa-settings-repo1"></span>

    - **django-yaa-settings-repo1:** [django-yaa-settings .travis.yml](https://github.com/radiac/django-yaa-settings/blob/21ae2774ccbd3135ab9a2f361cf1c6077b2cf211/.travis.yml), evaluated 21ae2774ccbd3135ab9a2f361cf1c6077b2cf211. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-yaa-repo3"></span>

    <span id="evidence-django-yaa-settings-repo3"></span>

    - **django-yaa-settings-repo3:** [django-yaa-settings tox.ini](https://github.com/radiac/django-yaa-settings/blob/21ae2774ccbd3135ab9a2f361cf1c6077b2cf211/tox.ini), evaluated 21ae2774ccbd3135ab9a2f361cf1c6077b2cf211. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-pluggable-code"></span>

    <span id="evidence-django-pluggableappsettings-code"></span>

    - **django-pluggableappsettings-code:** [django-pluggableappsettings evaluated source distribution](https://files.pythonhosted.org/packages/2b/ef/1c56a64c66cfa1682b3ca94db85522bd72687f669c3345ee15ec1a3fca51/django-pluggableappsettings-2.1.0.tar.gz), evaluated 2.1.0. Members: django&#95;pluggableappsettings/&#95;&#95;init&#95;&#95;.py, django&#95;pluggableappsettings/test/utils.py. SHA256: 39774d5473be6edb59d54f0abded4d11ceff875eb1d668c4c21f6af4ad8a6c6a
    <span id="evidence-pluggable-metadata"></span>

    <span id="evidence-django-pluggableappsettings-metadata"></span>

    - **django-pluggableappsettings-metadata:** [django-pluggableappsettings release metadata](https://pypi.org/pypi/django-pluggableappsettings/2.1.0/json), evaluated 2.1.0. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-pluggable-readme"></span>

    <span id="evidence-django-pluggableappsettings-readme"></span>

    - **django-pluggableappsettings-readme:** [django-pluggableappsettings published release documentation](https://pypi.org/project/django-pluggableappsettings/2.1.0/), evaluated 2.1.0. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-pluggable-repo"></span>

    <span id="evidence-django-pluggableappsettings-repo"></span>

    - **django-pluggableappsettings-repo:** [django-pluggableappsettings repository snapshot](https://github.com/NB-Dev/django-pluggableappsettings/tree/182eb6dc5cc1c7c4be18fca8150c6e1ea904c7c8), evaluated 182eb6dc5cc1c7c4be18fca8150c6e1ea904c7c8. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2022-01-20T22:05:21Z.
    <span id="evidence-pluggable-repo1"></span>

    <span id="evidence-django-pluggableappsettings-repo1"></span>

    - **django-pluggableappsettings-repo1:** [django-pluggableappsettings .github/workflows/tests.yaml](https://github.com/NB-Dev/django-pluggableappsettings/blob/182eb6dc5cc1c7c4be18fca8150c6e1ea904c7c8/.github/workflows/tests.yaml), evaluated 182eb6dc5cc1c7c4be18fca8150c6e1ea904c7c8. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-djappsettings-code"></span>

    - **djappsettings-code:** [djappsettings evaluated source distribution](https://files.pythonhosted.org/packages/32/58/00793cca5e960fbb8903fdbba796451aad3412cfdcac880bcf0226bf9b60/djappsettings-0.4.0.tar.gz), evaluated 0.4.0. Members: djappsettings/settings.py. SHA256: 97b7823962d35d2b6a977c3312ecd34eb53be426d3a71216140f9ca634450f53
    <span id="evidence-djappsettings-metadata"></span>

    - **djappsettings-metadata:** [djappsettings release metadata](https://pypi.org/pypi/djappsettings/0.4.0/json), evaluated 0.4.0. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-djappsettings-readme"></span>

    - **djappsettings-readme:** [djappsettings published release documentation](https://pypi.org/project/djappsettings/0.4.0/), evaluated 0.4.0. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-djappsettings-repo"></span>

    - **djappsettings-repo:** [djappsettings repository snapshot](https://github.com/adammck/djappsettings/tree/cb353847d9c97c5b8db587ab35c138b40cc85d96), evaluated cb353847d9c97c5b8db587ab35c138b40cc85d96. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2015-08-07T19:29:09Z.
    <span id="evidence-djappsettings-repo2"></span>

    - **djappsettings-repo2:** [djappsettings tox.ini](https://github.com/adammck/djappsettings/blob/cb353847d9c97c5b8db587ab35c138b40cc85d96/tox.ini), evaluated cb353847d9c97c5b8db587ab35c138b40cc85d96. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-drf-code"></span>

    <span id="evidence-djangorestframework-code"></span>

    - **djangorestframework-code:** [djangorestframework evaluated source distribution](https://files.pythonhosted.org/packages/8d/b2/1cee76b188301f7d03169ca77fab2b3d3ec5d01b3469189f944af2d7f11a/djangorestframework-3.18.3.tar.gz), evaluated 3.18.3. Members: rest&#95;framework/settings.py. SHA256: 446a9b352e7eff630421ab3f2328bd2401b109a9470afa4a31189994911ed030
    <span id="evidence-drf-metadata"></span>

    <span id="evidence-djangorestframework-metadata"></span>

    - **djangorestframework-metadata:** [djangorestframework release metadata](https://pypi.org/pypi/djangorestframework/3.18.3/json), evaluated 3.18.3. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-drf-readme"></span>

    <span id="evidence-djangorestframework-readme"></span>

    - **djangorestframework-readme:** [djangorestframework published release documentation](https://pypi.org/project/djangorestframework/3.18.3/), evaluated 3.18.3. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-drf-repo"></span>

    <span id="evidence-djangorestframework-repo"></span>

    - **djangorestframework-repo:** [djangorestframework repository snapshot](https://github.com/encode/django-rest-framework/tree/e95187f0ba209dc9fdd279276797a07be5c8ade2), evaluated e95187f0ba209dc9fdd279276797a07be5c8ade2. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2026-12-26T10:31:07Z.
    <span id="evidence-drf-repo4"></span>

    <span id="evidence-djangorestframework-repo4"></span>

    - **djangorestframework-repo4:** [djangorestframework .github/workflows/release.yml](https://github.com/encode/django-rest-framework/blob/e95187f0ba209dc9fdd279276797a07be5c8ade2/.github/workflows/release.yml), evaluated e95187f0ba209dc9fdd279276797a07be5c8ade2. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-pydantic-code"></span>

    - **pydantic-code:** [pydantic evaluated source distribution](https://files.pythonhosted.org/packages/8e/25/3ec212432a6031b65f043eaca9c820ddf87c0d0aa330023e64f79fcb5db6/pydantic-2.14.4.tar.gz), evaluated 2.14.4. Members: pydantic/main.py, pydantic/config.py, pydantic/fields.py, pydantic/functional&#95;validators.py, pydantic/&#95;internal/&#95;generate&#95;schema.py. SHA256: 7c19f1d46f8accf55a4617a6116e1ade64840870f397b846a2c53fb9019414ba
    <span id="evidence-pydantic-metadata"></span>

    - **pydantic-metadata:** [pydantic release metadata](https://pypi.org/pypi/pydantic/2.14.4/json), evaluated 2.14.4. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-pydantic-readme"></span>

    - **pydantic-readme:** [pydantic published release documentation](https://pypi.org/project/pydantic/2.14.4/), evaluated 2.14.4. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-pydantic-repo"></span>

    - **pydantic-repo:** [pydantic repository snapshot](https://github.com/pydantic/pydantic/tree/9b7d695f1a77d838387f71b3051546bc5a7b918e), evaluated 9b7d695f1a77d838387f71b3051546bc5a7b918e. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2026-12-27T14:27:19Z.
    <span id="evidence-pydantic-repo3"></span>

    - **pydantic-repo3:** [pydantic .github/workflows/ci.yml](https://github.com/pydantic/pydantic/blob/9b7d695f1a77d838387f71b3051546bc5a7b918e/.github/workflows/ci.yml), evaluated 9b7d695f1a77d838387f71b3051546bc5a7b918e. Configuration was inspected; existence is not evidence of a passing run.
    <span id="evidence-django-code"></span>

    - **django-code:** [django evaluated source distribution](https://files.pythonhosted.org/packages/55/79/49a609ea76ec51404b482932e33f1e6858946b920232c11b11a25bea3032/django-6.1.3.tar.gz), evaluated 6.1.3. Members: django/conf/&#95;&#95;init&#95;&#95;.py, django/test/utils.py, django/utils/module&#95;loading.py. SHA256: b5d2d9e35295065d13b1927b3f19a59bd119f737aa6299def14ccca1ae3c8c0d
    <span id="evidence-django-metadata"></span>

    - **django-metadata:** [django release metadata](https://pypi.org/pypi/Django/6.1.3/json), evaluated 6.1.3. info and urls: declared requirements, license metadata and upload timestamps.
    <span id="evidence-django-readme"></span>

    - **django-readme:** [django published release documentation](https://pypi.org/project/Django/6.1.3/), evaluated 6.1.3. Published release README; documentation claims distinguished from code observations.
    <span id="evidence-django-repo"></span>

    - **django-repo:** [django repository snapshot](https://github.com/django/django/tree/bb4be85f88aa6535bcebf2cf2f7ea5661d8b45b5), evaluated bb4be85f88aa6535bcebf2cf2f7ea5661d8b45b5. Repository-level evidence is a separate snapshot from the evaluated package release. Commit timestamp 2026-12-22T17:42:47Z.
    <span id="evidence-zero-current-docs"></span>

    <span id="evidence-django-zero-settings-current-docs"></span>

    - **django-zero-settings-current-docs:** [django-zero-settings maintained documentation](https://gh.amiri.cc/django-zero-settings/), evaluated 2.0.0 API; docs working tree reviewed 2026-12-28. Usage migration-v2 and contributing/changelog source pages. New pages require publication before their public URLs are available.
    <span id="evidence-zero-latest"></span>

    <span id="evidence-django-zero-settings-latest"></span>

    - **django-zero-settings-latest:** [django-zero-settings latest PyPI metadata observation](https://pypi.org/pypi/django-zero-settings/json), evaluated observed 2026-12-28; reported 2.0.0. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-appconf-latest"></span>

    <span id="evidence-django-appconf-latest"></span>

    - **django-appconf-latest:** [django-appconf latest PyPI metadata observation](https://pypi.org/pypi/django-appconf/json), evaluated observed 2026-12-28; reported 1.2.0. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-appsettings-latest"></span>

    <span id="evidence-django-app-settings-latest"></span>

    - **django-app-settings-latest:** [django-app-settings latest PyPI metadata observation](https://pypi.org/pypi/django-app-settings/json), evaluated observed 2026-12-28; reported 0.7.2. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-typed-latest"></span>

    <span id="evidence-typed-app-settings-latest"></span>

    - **typed-app-settings-latest:** [typed-app-settings latest PyPI metadata observation](https://pypi.org/pypi/typed-app-settings/json), evaluated observed 2026-12-28; reported 0.4. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-yaa-latest"></span>

    <span id="evidence-django-yaa-settings-latest"></span>

    - **django-yaa-settings-latest:** [django-yaa-settings latest PyPI metadata observation](https://pypi.org/pypi/django-yaa-settings/json), evaluated observed 2026-12-28; reported 1.1.0. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-pluggable-latest"></span>

    <span id="evidence-django-pluggableappsettings-latest"></span>

    - **django-pluggableappsettings-latest:** [django-pluggableappsettings latest PyPI metadata observation](https://pypi.org/pypi/django-pluggableappsettings/json), evaluated observed 2026-12-28; reported 2.1.0. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-djappsettings-latest"></span>

    - **djappsettings-latest:** [djappsettings latest PyPI metadata observation](https://pypi.org/pypi/djappsettings/json), evaluated observed 2026-12-28; reported 0.4.0. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-drf-latest"></span>

    <span id="evidence-djangorestframework-latest"></span>

    - **djangorestframework-latest:** [djangorestframework latest PyPI metadata observation](https://pypi.org/pypi/djangorestframework/json), evaluated observed 2026-12-28; reported 3.18.3. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-pydantic-latest"></span>

    - **pydantic-latest:** [pydantic latest PyPI metadata observation](https://pypi.org/pypi/pydantic/json), evaluated observed 2026-12-28; reported 2.14.4. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-django-latest"></span>

    - **django-latest:** [django latest PyPI metadata observation](https://pypi.org/pypi/Django/json), evaluated observed 2026-12-28; reported 6.1.4. Live endpoint can change after review; recorded values are a dated observation.
    <span id="evidence-drf-release-docs"></span>

    <span id="evidence-djangorestframework-release-docs"></span>

    - **djangorestframework-release-docs:** [djangorestframework official migration/release documentation](https://www.django-rest-framework.org/community/release-notes/), evaluated documentation observed 2026-12-28. Official online documentation, separately reviewed from the evaluated source artifact.
    <span id="evidence-pydantic-release-docs"></span>

    - **pydantic-release-docs:** [pydantic official migration/release documentation](https://pydantic.dev/docs/validation/latest/get-started/migration/), evaluated documentation observed 2026-12-28. Official online documentation, separately reviewed from the evaluated source artifact.
    <span id="evidence-django-release-docs"></span>

    - **django-release-docs:** [django official migration/release documentation](https://docs.djangoproject.com/en/6.1/releases/), evaluated documentation observed 2026-12-28. Official online documentation, separately reviewed from the evaluated source artifact.
    <span id="evidence-pydantic-changelog"></span>

    - **pydantic-changelog:** [pydantic official changelog](https://pydantic.dev/docs/validation/latest/get-started/changelog/), evaluated documentation observed 2026-12-28. Published release history, separately versioned from this review.
    <span id="evidence-django-linters"></span>

    - **django-linters:** [django linters workflow](https://github.com/django/django/blob/bb4be85f88aa6535bcebf2cf2f7ea5661d8b45b5/.github/workflows/linters.yml), evaluated bb4be85f88aa6535bcebf2cf2f7ea5661d8b45b5. flake8/isort lint jobs; existence is not a recorded successful run.
    <span id="evidence-django-zero-settings-code-candidate-2-0-1-9f02305e1d01"></span>

    - **django-zero-settings-code-candidate-2-0-1-9f02305e1d01:** [django-zero-settings local candidate code](https://github.com/aasmpro/django-zero-settings/tree/v2.0.1/zero_settings), evaluated Local candidate 2.0.1; wheel SHA256 9f02305e1d016fa56a88c08dafb0729e92be9efb7e1c3452cf89cac4d08fb142. Prepared from local working bytes, before publication. URL identifies the intended release tag. Feature assessments are curated; automated observations cover only their documented checks.
    <span id="evidence-django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01"></span>

    - **django-zero-settings-metadata-candidate-2-0-1-9f02305e1d01:** [django-zero-settings local candidate metadata](https://github.com/aasmpro/django-zero-settings/blob/v2.0.1/pyproject.toml), evaluated Local candidate 2.0.1; wheel SHA256 9f02305e1d016fa56a88c08dafb0729e92be9efb7e1c3452cf89cac4d08fb142. Prepared from local working bytes, before publication. URL identifies the intended release tag. Feature assessments are curated; automated observations cover only their documented checks.
    <span id="evidence-django-zero-settings-readme-candidate-2-0-1-9f02305e1d01"></span>

    - **django-zero-settings-readme-candidate-2-0-1-9f02305e1d01:** [django-zero-settings local candidate readme](https://github.com/aasmpro/django-zero-settings/blob/v2.0.1/README.md), evaluated Local candidate 2.0.1; wheel SHA256 9f02305e1d016fa56a88c08dafb0729e92be9efb7e1c3452cf89cac4d08fb142. Prepared from local working bytes, before publication. URL identifies the intended release tag. Feature assessments are curated; automated observations cover only their documented checks.
    <span id="evidence-django-zero-settings-repo-candidate-2-0-1-9f02305e1d01"></span>

    - **django-zero-settings-repo-candidate-2-0-1-9f02305e1d01:** [django-zero-settings local candidate repo](https://github.com/aasmpro/django-zero-settings/tree/v2.0.1), evaluated Local candidate 2.0.1; wheel SHA256 9f02305e1d016fa56a88c08dafb0729e92be9efb7e1c3452cf89cac4d08fb142. Prepared from local working bytes, before publication. URL identifies the intended release tag. Feature assessments are curated; automated observations cover only their documented checks.
    <span id="evidence-django-zero-settings-repo2-candidate-2-0-1-9f02305e1d01"></span>

    - **django-zero-settings-repo2-candidate-2-0-1-9f02305e1d01:** [django-zero-settings local candidate repo2](https://github.com/aasmpro/django-zero-settings/blob/v2.0.1/.github/workflows/publish.yml), evaluated Local candidate 2.0.1; wheel SHA256 9f02305e1d016fa56a88c08dafb0729e92be9efb7e1c3452cf89cac4d08fb142. Prepared from local working bytes, before publication. URL identifies the intended release tag. Feature assessments are curated; automated observations cover only their documented checks.
    <span id="evidence-django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01"></span>

    - **django-zero-settings-repo3-candidate-2-0-1-9f02305e1d01:** [django-zero-settings local candidate repo3](https://github.com/aasmpro/django-zero-settings/blob/v2.0.1/.github/workflows/tests.yml), evaluated Local candidate 2.0.1; wheel SHA256 9f02305e1d016fa56a88c08dafb0729e92be9efb7e1c3452cf89cac4d08fb142. Prepared from local working bytes, before publication. URL identifies the intended release tag. Feature assessments are curated; automated observations cover only their documented checks.
    <span id="evidence-django-zero-settings-current-docs-candidate-2-0-1-9f02305e1d01"></span>

    - **django-zero-settings-current-docs-candidate-2-0-1-9f02305e1d01:** [django-zero-settings local candidate current-docs](https://github.com/aasmpro/django-zero-settings/tree/v2.0.1/docs), evaluated Local candidate 2.0.1; wheel SHA256 9f02305e1d016fa56a88c08dafb0729e92be9efb7e1c3452cf89cac4d08fb142. Prepared from local working bytes, before publication. URL identifies the intended release tag. Feature assessments are curated; automated observations cover only their documented checks.

<span id="verification-observations"></span>

??? note "Verification observations"

    <span id="verification-zero-probe"></span>

    <span id="verification-django-zero-settings-probe"></span>

    - **django-zero-settings-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; django-zero-settings 2.0.0. Isolated django-zero-settings assertions ran through --solution zero. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-appconf-probe"></span>

    <span id="verification-django-appconf-probe"></span>

    - **django-appconf-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; django-appconf 1.2.0. Isolated django-appconf assertions ran through --solution appconf. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-appsettings-probe"></span>

    <span id="verification-django-app-settings-probe"></span>

    - **django-app-settings-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; django-app-settings 0.7.2. Isolated django-app-settings assertions ran through --solution appsettings. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-typed-probe"></span>

    <span id="verification-typed-app-settings-probe"></span>

    - **typed-app-settings-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; typed-app-settings 0.4. Isolated typed-app-settings assertions ran through --solution typed. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-yaa-probe"></span>

    <span id="verification-django-yaa-settings-probe"></span>

    - **django-yaa-settings-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; django-yaa-settings 1.1.0. Isolated django-yaa-settings assertions ran through --solution yaa. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-pluggable-probe"></span>

    <span id="verification-django-pluggableappsettings-probe"></span>

    - **django-pluggableappsettings-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; django-pluggableappsettings 2.1.0. Isolated django-pluggableappsettings assertions ran through --solution pluggable. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-djappsettings-probe"></span>

    - **djappsettings-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; djappsettings 0.4.0. Isolated djappsettings assertions ran through --solution djappsettings. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-drf-probe"></span>

    <span id="verification-djangorestframework-probe"></span>

    - **djangorestframework-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; djangorestframework 3.18.3. Isolated djangorestframework assertions ran through --solution drf. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-pydantic-probe"></span>

    - **pydantic-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; pydantic 2.14.4. Isolated pydantic assertions ran through --solution pydantic. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-django-probe"></span>

    - **django-probe — passed (2026-12-28):** Python 3.12.16; Django 6.1.3; Django 6.1.3. Isolated django assertions ran through --solution django. Focused behavior and installed-file observations only; not a full upstream suite. Command: `./scripts/docs.py comparison verify`.
    <span id="verification-zero-matrix"></span>

    <span id="verification-django-zero-settings-matrix"></span>

    - **django-zero-settings-matrix — passed (2026-12-28):** ZeroSettings 2.0.0 wheel; observed Python 3.15.2 and Django 6.1.4 at the newest pair; 12 representative pairs total.. All 12 representative pairs passed the existing 98-test suite against the built working-tree wheel. Older Python environments skip one or two version-specific tests. This is not the complete CI matrix. Pairs are pinned to observed patch versions for reproduction. Command: `./scripts/docs.py comparison verify --zero-matrix`.
    <span id="verification-django-zero-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **django-zero-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; django-zero-settings 2.0.1. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-django-appconf-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **django-appconf-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; django-appconf 1.2.0. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-django-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **django-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; django-app-settings 0.7.2. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-typed-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **typed-app-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; typed-app-settings 0.4. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-django-yaa-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **django-yaa-settings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; django-yaa-settings 1.1.0. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-django-pluggableappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **django-pluggableappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; django-pluggableappsettings 2.1.0. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-djappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **djappsettings-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; djappsettings 0.4.0. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-djangorestframework-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **djangorestframework-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; djangorestframework 3.18.3. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-pydantic-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **pydantic-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; pydantic 2.14.4. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-django-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **django-probe-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Python 3.12.16; Django 6.1.3; django 6.1.3. Focused comparison assertions and installed-file observations only. Command: `./scripts/release.py 2.0.1`.
    <span id="verification-django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570"></span>

    - **django-zero-settings-matrix-candidate-9f02305e1d01-2026-12-30-be74beb18570 — passed (2026-12-30):** Local 2.0.1 wheel; 12 recorded Python/Django pairs.. Each recorded pair passed the installed-wheel regression suite. Command: `./scripts/release.py 2.0.1`.

<!-- comparison:references:end -->
