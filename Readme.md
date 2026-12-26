# Autonomous Code Debugging and Repair Agent

The goal is to repair failing Python programs by generating a small patch, testing it in Docker and using test failures to guide the next attempt. The team plans to analyze repair attempts with PySpark.

**Current status** — The CLI accepts arguments and displays help. Both `fix` and `analytics` currently print their inputs and exit with code 1. Repair and analytics are still under development.

## Get started

From the repository root, use [uv](https://docs.astral.sh/uv/) with the pinned Python version.

```bash
uv sync --locked
uv run debug-agent --help
uv run pytest -q
uv run ruff check src tests examples
```

## Try the CLI

The [calculator example](examples/calculator/) contains a deliberate subtraction error. Its failing test lives outside the project's smoke tests.

```bash
uv run debug-agent fix --file examples/calculator/calculator.py --test examples/calculator/test_calculator.py --max-iters 5
uv run debug-agent analytics --logs data/telemetry.parquet --report summary
```

To reproduce the bug directly, run `uv run pytest -q examples/calculator`. The test expects 5 minus 2 to equal 3. The function returns 7.

## Repository guide

| Path | Contents |
| --- | --- |
| [src/autonomous_code_debugger/](src/autonomous_code_debugger/) | Python package and Typer CLI |
| [tests/](tests/) | Project smoke tests |
| [examples/](examples/) | Buggy inputs and their tests |
| [data/](data/) | Local telemetry output. Generated Parquet files are ignored by Git. |
| [Documents/](Documents/) | [Finalized SRS v3](Documents/SRS_CDAC_Project_Finalized_v3.pdf) and [proposed architecture, stack and evaluation](Documents/design.md) |

## Contributors

- Bantupalli Lakshit Rahul
- Pranav Narwade
- Abhishek Gangwar
