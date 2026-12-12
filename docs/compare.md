# Compare effective rules

```sh
python3 -m rulemap.compare ROOT LEFT RIGHT
```

Both targets must be existing files relative to `ROOT`. The command uses the same policy and resolver as `python3 -m rulemap`.

The JSON output contains only differing rules, sorted by key. Each side includes the effective `value`, `source` and `line`. A change in provenance alone counts as a difference. Missing rules appear as `null`. Override history is excluded.

## Examples

```sh
python3 -m rulemap.compare examples/shop services/cart/pricing.py web/cart.js
```

This exits with status 1. The `trace` entry in the output is

```json
{
  "trace": {
    "left": {
      "line": 4,
      "source": "services/AGENTS.md",
      "value": "required"
    },
    "right": null
  }
}
```

```sh
python3 -m rulemap.compare examples/shop README.md README.md
```

This prints `{}` and exits with status 0.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Identical effective rules and provenance |
| 1 | One or more differences |
| 2 | Invalid input, blocked target or resolution error |

Resolution errors produce a JSON error object on stderr and no diff on stdout.

Run the integration tests with `python3 -m unittest discover -s tests -p 'test_compare.py'`.
