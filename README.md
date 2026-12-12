# Input-gatingz · Rule Map

**Trace which repository instructions apply to a file, where they came from, and which rules they replaced.**

[Rule Map](https://github.com/AIFrontiersLab/Input-gatingz) is a small Python teaching project that demonstrates how a coding assistant can resolve instructions across a monorepo containing multiple `AGENTS.md` files.

Imagine you are about to edit `services/cart/pricing.py`. The repository defines default testing, formatting, and review instructions. The services directory adds its own requirements, and the cart team specifies a different test command and reviewer.

Which instructions should you follow? How can you explain that decision?

Rule Map answers both questions by walking the target file's ancestor directories, combining applicable rules, and recording every override with its original source and line number.

The project also demonstrates a **fail-closed input check** that prevents instruction loading when the requested target is missing or blank.

## Table of contents

- [What you will learn](#what-you-will-learn)
- [Quick start](#quick-start)
- [How Rule Map works](#how-Input-gatingz-works)
- [Repository structure](#repository-structure)
- [Hands-on tutorial](#hands-on-tutorial)
- [Compare two files](#compare-two-files)
- [Understanding the output](#understanding-the-output)
- [Rule grammar](#rule-grammar)
- [CLI reference](#cli-reference)
- [Input policy](#input-policy)
- [Using the Python API](#using-the-python-api)
- [Testing and verification](#testing-and-verification)
- [Exercises and solutions](#exercises-and-solutions)
- [Limitations](#limitations)

## What you will learn

By working through this repository, you will learn how to:

- Validate required input before accessing repository instructions.
- Determine which instruction files apply to a particular target.
- Combine inherited rules with directory-specific overrides.
- Preserve the origin of every effective rule.
- Distinguish policy decisions from filesystem and parsing errors.
- Verify deterministic JSON output against reference files.

The implementation uses only the Python standard library, making it easy to inspect each step independently.

## Quick start

You need Python 3 and a local checkout of the repository. No third-party Python packages are required.

```sh
git clone https://github.com/AIFrontiersLab/Input-gatingz.git
cd Input-gatingz
```

Resolve the instructions for the example cart service.

```sh
python3 -m rulemap examples/shop services/cart/pricing.py
```

Compare them with the browser client's instructions.

```sh
python3 -m rulemap examples/shop web/cart.js
```

Run the standalone input-check demonstration and the test suite.

```sh
python3 demo.py sample.json
python3 -m unittest -v
```

Run these commands from the checkout root so Python can locate the package and the standalone demonstration can find `policy.json`.

Both example targets must exist as regular files. Their contents are irrelevant to resolution.

## How Rule Map works

Rule Map separates the initial permission decision from instruction discovery and rule resolution.

```mermaid
flowchart TD
    A["Receive repository root and target"] --> B["Load policy.json"]
    B --> C{"Nonblank input string?"}

    C -- No --> D["Block and request missing input"]
    D --> E["Exit 1"]

    C -- Yes --> F["Resolve repository root"]
    F --> G{"Valid relative file path?"}

    G -- No --> H["Report error on stderr"]
    H --> I["Exit 2"]

    G -- Yes --> J["Visit ancestors from root to target directory"]
    J --> K["Read AGENTS.md if present"]
    K --> L{"Valid instruction file?"}

    L -- No --> H
    L -- Yes --> M["Apply rules and record overrides"]
    M --> N{"More directories?"}

    N -- Yes --> K
    N -- No --> O["Print effective rules and override history"]
    O --> P["Exit 0"]

    F -. Filesystem error .-> H
    K -. Read error .-> H
```

The resolver processes directories from the repository root toward the target's parent. Each directory may contribute an `AGENTS.md` file.

When a deeper directory defines an existing key, its value becomes effective. The previous entry remains available in the override history.

This makes the result explainable even when several directories redefine the same instruction.

## Repository structure

```text
Input-gatingz/
├── README.md
├── demo.py
├── policy.json
├── sample.json
├── expected.json
├── rulemap/
│   ├── __init__.py
│   ├── __main__.py
│   ├── compare.py
│   ├── parser.py
│   ├── paths.py
│   └── resolve.py
├── tests/
├── docs/compare.md
└── examples/
    ├── cart.json
    ├── web.json
    └── shop/
        ├── AGENTS.md
        ├── services/
        │   ├── AGENTS.md
        │   └── cart/
        │       ├── AGENTS.md
        │       └── pricing.py
        └── web/
            ├── AGENTS.md
            └── cart.js
```

The tree shows the example layout required by the reference outputs, including the two target files.

| File | Responsibility |
|---|---|
| `demo.py` | Evaluates policy guards and produces decisions |
| `policy.json` | Configures the operation, guard, and recovery action |
| `rulemap/__main__.py` | Handles arguments, JSON output, and exit codes |
| `rulemap/paths.py` | Validates targets and identifies ancestor directories |
| `rulemap/parser.py` | Extracts and validates individual rules |
| `rulemap/resolve.py` | Combines rules and records overrides |
| `examples/*.json` | Provides reference results for example targets |

## Hands-on tutorial

### Step 1. Inspect the repository defaults

Open [examples/shop/AGENTS.md](examples/shop/AGENTS.md).

```markdown
# Shop defaults

- test: unittest
- review: platform
- format: black
```

These three instructions establish defaults for files throughout the example shop.

The heading and blank line count toward source line numbers. The first rule therefore appears on line 3.

### Step 2. Inspect the service instructions

Open [examples/shop/services/AGENTS.md](examples/shop/services/AGENTS.md).

```markdown
# Service defaults

- review: backend
- trace: required
```

The services directory replaces the inherited reviewer and introduces a tracing requirement.

At this point, a file directly inside `services/` would inherit `unittest` and `black` from the root while using the service-specific reviewer and tracing requirement.

### Step 3. Resolve the cart service

The [cart instructions](examples/shop/services/cart/AGENTS.md) introduce another level of specialization.

```markdown
# Cart owners

- review: checkout
- test: unittest discover -s services/cart
```

Run the resolver.

```sh
python3 -m rulemap examples/shop services/cart/pricing.py
```

The following excerpt contains the complete effective `rules` object from the supplied [cart reference output](examples/cart.json).

```json
{
  "test": {
    "value": "unittest discover -s services/cart",
    "source": "services/cart/AGENTS.md",
    "line": 4
  },
  "review": {
    "value": "checkout",
    "source": "services/cart/AGENTS.md",
    "line": 3
  },
  "format": {
    "value": "black",
    "source": "AGENTS.md",
    "line": 5
  },
  "trace": {
    "value": "required",
    "source": "services/AGENTS.md",
    "line": 4
  }
}
```

Four rules survive resolution. Two originate in the cart directory, one comes from the services directory, and one remains unchanged from the root.

### Step 4. Follow the override history

The cart result records three overrides in encounter order.

| Order | Key | Previous value | Replacement |
|---|---|---|---|
| 1 | `review` | `platform` | `backend` |
| 2 | `review` | `backend` | `checkout` |
| 3 | `test` | `unittest` | `unittest discover -s services/cart` |

The first override illustrates how Rule Map preserves both sides of a change.

```json
{
  "key": "review",
  "before": {
    "value": "platform",
    "source": "AGENTS.md",
    "line": 4
  },
  "after": {
    "value": "backend",
    "source": "services/AGENTS.md",
    "line": 3
  }
}
```

Following successive entries explains exactly how `checkout` became the effective reviewer.

### Step 5. Compare a sibling directory

Run the same operation for the browser client.

```sh
python3 -m rulemap examples/shop web/cart.js
```

The supplied [web reference output](examples/web.json) contains these effective instructions.

| Rule | Effective value | Source | Line |
|---|---|---|---|
| `test` | `npm test` | `web/AGENTS.md` | 3 |
| `review` | `platform` | `AGENTS.md` | 4 |
| `format` | `prettier` | `web/AGENTS.md` | 4 |

The browser client inherits the root reviewer. Its own instructions replace the test and formatting defaults.

The `trace` rule is absent because `services/` falls outside the browser file's ancestor chain. Rules remain scoped to their directory and descendants.

## Compare two files

A change touches both the shopping cart service and the browser client. Can one reviewer approve both files? Run the comparison before assigning the review.

```sh
python3 -m rulemap.compare examples/shop services/cart/pricing.py web/cart.js
```

Look at the `review` entry. The cart team selects `checkout` in `services/cart/AGENTS.md` on line 3. The browser client inherits `platform` from line 4 of the root file. The `trace` entry appears only on the service side, so the right side is `null`. A missing instruction leaves the question open. It does not imply that tracing is forbidden.

The comparison returns **1** when it finds differences, **0** for an exact match, and **2** for an invalid target or resolution error. The [comparison guide](docs/compare.md) explains how to interpret a difference when both values are identical but their sources differ.

## Understanding the output

A successful resolution produces one JSON object.

| Field | Meaning |
|---|---|
| `decision` | The policy decision, normally `allow` |
| `next` | The operation authorized by the policy |
| `target` | The original target string supplied by the caller |
| `rules` | Effective instructions indexed by key |
| `overrides` | Ordered history of replaced instructions |

Every effective rule contains three fields.

- `value` contains the instruction text after surrounding whitespace is removed.
- `source` identifies its instruction file relative to the repository root.
- `line` gives the one-based source line number.

Each override contains a `key`, a `before` entry, and an `after` entry. Redefining a key in a deeper file records an override even when both values are identical.

## Rule grammar

Rule Map recognizes a deliberately small subset of Markdown.

```text
rule       ::= "- " key ":" value
key        ::= lowercase { lowercase | digit | "_" | "-" }
lowercase  ::= "a" ... "z"
digit      ::= "0" ... "9"
value      ::= text containing a non-whitespace character
```

The key must match the regular expression `[a-z][a-z0-9_-]*`.

These examples are valid.

```markdown
- test: python3 -m unittest
- review_team: checkout
- python-version: 3.12
- endpoint: https://example.org:8443
- retries:3
```

The parser splits each rule at its first colon. Additional colons remain part of the value. All values are strings, including numbers and apparent Boolean literals.

These examples trigger parsing errors.

```markdown
- Test: unittest
- 2team: checkout
- review team: backend
- format:
- missing-colon
```

A key may appear only once within an individual instruction file. Repeating it in a deeper instruction file is allowed.

Lines that do not begin with the exact characters `- ` are ignored. This includes headings, ordinary prose, indented bullets, and blank lines. A matching bullet inside a fenced code block is still interpreted as a rule.

## CLI reference

```sh
python3 -m rulemap ROOT [TARGET]
```

| Argument | Description |
|---|---|
| `ROOT` | Existing repository root |
| `TARGET` | File path relative to that root |
| `-h`, `--help` | Display command-line help |

### Exit codes

| Code | Meaning | Output |
|---|---|---|
| `0` | Successful resolution | JSON on standard output |
| `1` | Policy blocked the request | JSON on standard output |
| `2` | Handled filesystem, validation, or parsing error | JSON on standard error |
| `2` | Invalid CLI arguments | Standard `argparse` diagnostic on standard error |

The help option also exits successfully.

Omitting the target triggers the configured recovery action.

```sh
python3 -m rulemap examples/shop
```

```json
{
  "decision": "block",
  "next": "request missing input"
}
```

A parent-directory traversal attempt produces a validation error.

```sh
python3 -m rulemap examples/shop ../outside.py
```

```json
{"error": "expected a relative file path without '..'"}
```

Check the previous command's exit status in a POSIX shell.

```sh
echo $?
```

## Input policy

The supplied [policy.json](policy.json) configures the required-input guard.

```json
{
  "operation": "load repository instructions",
  "guard": "required-input",
  "field": "input_present",
  "recovery": "request missing input"
}
```

The guard checks whether `request["input"]` is a string containing at least one non-whitespace character. Missing values, empty strings, whitespace-only strings, and non-string values fail.

The `field` property is present in the configuration but unused by this guard.

Run the standalone demonstration.

```sh
python3 demo.py sample.json
```

The supplied [expected.json](expected.json) contains the complete expected output.

```json
[
  {
    "decision": "allow",
    "next": "load repository instructions"
  },
  {
    "decision": "block",
    "next": "request missing input"
  },
  {
    "decision": "block",
    "next": "request missing input"
  }
]
```

The demonstration evaluates requests independently and stops after each decision. The resolver continues into filesystem validation whenever the guard allows a request.

## Using the Python API

Import `resolve` directly to integrate the teaching example into another Python program.

```python
import json
from pathlib import Path

from rulemap import resolve

policy = json.loads(Path("policy.json").read_text())

result = resolve(
    Path("examples/shop"),
    {"input": "services/cart/pricing.py"},
    policy,
)

if result["decision"] == "allow":
    for key, entry in result["rules"].items():
        print(f"{key}: {entry['value']}")
else:
    print(result["next"])
```

API callers should handle `OSError` and `ValueError` themselves. The CLI translates these exceptions into error responses.

## Testing and verification

Run the repository's unittest discovery command.

```sh
python3 -m unittest -v
```

Compare generated output with the supplied reference files.

```sh
python3 demo.py sample.json | diff -u expected.json -

python3 -m rulemap examples/shop services/cart/pricing.py \
  | diff -u examples/cart.json -

python3 -m rulemap examples/shop web/cart.js \
  | diff -u examples/web.json -
```

An empty `diff` result indicates matching text.

The following expectations come directly from the supplied fixtures and implementation.

| Case | Expected result |
|---|---|
| Cart target | Four rules, three overrides |
| Web target | Three rules, two overrides |
| Standalone sample | One allowance, two blocks |
| Blank target | Block, exit `1` |
| Missing target file | Error, exit `2` |
| Duplicate key in one file | Error, exit `2` |

## Exercises and solutions

### Exercise 1. Test whitespace-only input

Predict the decision and exit code.

```sh
python3 -m rulemap examples/shop "   "
echo $?
```

<details>
<summary>Solution</summary>

The guard strips whitespace before checking whether the string contains any characters. The result is `block`, the recovery action is `request missing input`, and the exit code is `1`.

No instruction files are read.

</details>

### Exercise 2. Change the cart formatter

Add this line to the end of `examples/shop/services/cart/AGENTS.md`.

```markdown
- format: ruff
```

Predict the effective formatter and override count.

<details>
<summary>Solution</summary>

The effective formatter becomes `ruff`, originating from line 5 of `services/cart/AGENTS.md` when appended directly after the existing test rule.

The override count increases from three to four. The additional entry replaces the root's `black` instruction. The browser client's result remains unchanged.

</details>

### Exercise 3. Introduce a duplicate

Starting from the original web instructions, append another `test` rule.

```markdown
- test: npm run test:unit
```

<details>
<summary>Solution</summary>

The parser detects the repeated key within the same file. When appended on line 5, the CLI reports the following error and exits with code `2`.

```json
{"error": "web/AGENTS.md:5 repeated key test"}
```

Remove the added line before comparing against the original reference output.

</details>

## Limitations

Rule Map is an educational implementation with a deliberately narrow scope.

- **Markdown support** is limited to single-line rules using the documented grammar. Nested lists, multiline values, and Markdown context receive no special handling.
- **Path handling** rejects absolute targets, parent traversal, symbolic links along the target path, and symbolic-link instruction files. The repository root itself is resolved first.
- **Filesystem access** requires existing target files and readable UTF-8 instruction files. Missing ancestor instruction files are skipped.
- **Policy support** in the resolver assumes a usable target after approval. Other guards implemented in `demo.py` may require additional configuration and request fields.
- **Execution** stops after resolving instructions. Rule Map never runs test commands, applies formatters, or contacts reviewers.
- **Security** depends on a stable filesystem. Path checks alone do not establish a sandbox or prevent concurrent filesystem changes.

The central lesson is that repository instruction handling becomes easier to understand and audit when input validation, directory scope, precedence, and source attribution are explicit.
