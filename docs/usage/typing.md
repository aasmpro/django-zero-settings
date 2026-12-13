---
icon: lucide/file-code
description: Check ZeroSettings constructor arguments with type checkers and annotate dynamic setting values with typing.cast.
---

# Typing

`ZeroSettings` ships type annotations so type checkers can check constructor arguments, such as requiring a boolean for `use_cache`. Dynamic setting attributes have type `Any`, because their names and value types are defined by each app.

Use `typing.cast` to state the expected type where a value is read. A cast does not validate or convert the value at runtime; add a runtime check if your app needs one.

<a id="use-settings-in-typed-code"></a>
<a id="example"></a>
## Polls app example

Use the Polls instance from [Configuration](configuration.md):

```python
from typing import cast
from polls.app_settings import poll_settings

question_limit = cast(int, poll_settings.QUESTION_LIMIT)
assert question_limit == 10
```

## Behavior

`cast` tells a type checker the expected type; it does not check or convert the value at runtime. Validate values at their point of use when runtime checking is needed. There are no additional constructor options for typing.
