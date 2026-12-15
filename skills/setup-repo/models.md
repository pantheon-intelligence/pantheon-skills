# Model routing

Which model and effort each role uses. Skills that spawn agents read this file and pass `model` and `effort` on each `Agent` call. `model` takes `fable`, `opus`, `sonnet` or `haiku`; `effort` takes `low`, `medium`, `high`, `xhigh` or `max`.

| Role | Model | Effort | Used by |
| --- | --- | --- | --- |
| Design, spec, threat model | opus | high | `grill-with-docs`, `to-spec`, `threat-model` |
| Implementation | opus | high | `implement-spec`, `tdd` |
| Implementation on a guarded path | opus | xhigh | `implement-spec`, `tdd` |
| Mechanical edits | sonnet | medium | any |
| Review | opus | high | `code-review`, `verify-before-landing` |
| Interrogate panel | fable, opus, sonnet | high | `interrogate` |

The interrogate panel is three models from one vendor. That is weaker diversity than a multi-vendor panel, and a known limitation.

Edit a row to change a role. A skill whose role is missing here uses the default above.
