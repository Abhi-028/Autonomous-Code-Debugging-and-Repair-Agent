# Autonomous Code Debugging and Repair Agent

An AI-powered debugging tool under development that analyzes Python errors, identifies potential root causes, generates targeted code patches, and validates them through automated testing in an isolated Docker environment.

The project combines **Agentic AI and Big Data Analytics (BDA)** to automate software debugging while collecting telemetry to evaluate and improve the repair process.

[Requirements (SRS v3)](Documents/SRS_CDAC_Project_Finalized_v3.pdf) · [How it works](#how-it-works) · [Architecture](#system-architecture) · [Setup](#development-setup) · [Usage](#usage) · [Evaluation](#evaluation-metrics)

> **Implementation status**  
> The [CLI](src/autonomous_code_debugger/cli.py) supports help and argument parsing. Both commands currently echo their inputs and exit with code 1. The repair loop, Docker execution and telemetry analysis described below are planned.

## Overview

Debugging is an essential part of software development, but identifying the root cause of an error and testing potential fixes can be time-consuming.

Large Language Models (LLMs) can suggest code corrections, but generated fixes are not necessarily correct or executable.

This project addresses that limitation by building an autonomous debugging agent that doesn't simply generate a fix — it **generates, executes, tests, and iteratively refines its proposed solution.**

The system operates through a command-line interface (CLI). A developer provides a buggy Python file, its test file, and optionally an error traceback. The agent analyzes the relevant code, identifies the likely cause of failure, and generates a minimal code patch.

The proposed patch is checked for syntax and security issues before being executed inside an isolated Docker container. If the tests fail, the execution results are fed back to the AI agent, allowing it to refine its solution and try again.

Alongside the debugging process, the system records structured telemetry for every repair attempt. This data is stored in Apache Parquet files and analyzed using PySpark to evaluate repair success rates, common error patterns, retry counts, and system performance.

## How It Works

The system follows a hybrid AI and Big Data architecture consisting of two major components.

### 1. Autonomous Debugging and Repair (AI)

The AI component handles the actual debugging and code repair process.

**Step 1 — Code Ingestion**

The developer provides:

- The buggy Python source file.
- The associated test file (pytest or unittest).
- An optional error traceback.
- A configurable maximum retry limit.

**Step 2 — Error Analysis and Code Extraction**

The system parses the error traceback to identify the failing location.

Python's Abstract Syntax Tree (AST) module is then used to extract the relevant function or class instead of sending the entire source file to the LLM.

Static analysis tools such as Ruff and Bandit are also used during preprocessing and patch validation.

**Step 3 — Root Cause Analysis**

The extracted code and relevant error information are passed to a Llama-based LLM.

The model analyzes the issue and produces a structured explanation of the suspected root cause using Pydantic schemas.

**Step 4 — Patch Generation**

Based on the root cause analysis, the LLM generates a minimal code correction in Unified Diff format.

The patch targets the relevant lines while preserving the existing functionality and unrelated code.

**Step 5 — Static and Safety Validation**

Before execution, the proposed patch passes through validation checks:

- Python syntax validation using `ast.parse()`.
- Security scanning using Bandit.
- AST Regression Guard to detect accidental deletion of existing functions or classes.

Patches that fail these checks are rejected before execution.

**Step 6 — Sandboxed Execution and Testing**

Valid patches are applied to a temporary working copy and executed inside an isolated Docker container.

The sandbox runs the modified Python code and its test suite while enforcing security restrictions, including:

- Disabled network access.
- Non-root execution.
- Memory and CPU limits.
- Execution timeouts.

The system captures the execution exit code, standard output, and standard error.

**Step 7 — Self-Correction Loop**

A candidate qualifies for review when it passes the supplied tests. Passing those tests alone cannot establish correctness for untested inputs.

If tests fail, the agent receives the new error information and attempts to generate an improved patch.

This process is orchestrated using LangGraph and continues until the tests pass or the maximum retry limit is reached (5 attempts by default).

**Step 8 — Final Result**

After successful validation, the CLI displays:

- The identified root cause.
- The proposed code changes.
- A color-coded diff.
- An explanation of the fix.
- Test execution results.

The developer can review the changes and approve them before the original file is overwritten.

### 2. Big Data Telemetry and Analytics (BDA)

The BDA component collects and analyzes information generated during debugging sessions.

Every repair iteration produces a structured telemetry record containing information such as:

- Session ID and timestamp.
- Exception type.
- Extracted AST node count.
- Iteration number.
- Static validation status.
- Sandbox execution exit code.
- LLM token usage.
- Execution latency.
- Repair resolution status.

These records are stored in Apache Parquet format.

PySpark processes the collected telemetry to generate analytical reports, including:

- Pass@1 and Pass@5 repair success rates.
- Average iterations required to fix an error.
- Common error categories and failure patterns.
- Static validation failure rates.
- API token consumption and execution performance.

This allows the system to evaluate not only whether a bug was fixed, but also how efficiently and reliably the agent performs across multiple debugging sessions.

## System Architecture

The planned repair loop keeps candidate changes in a temporary copy until the developer approves a patch.

```mermaid
flowchart TD
    A[Source file and tests] --> B[Analyze failure and extract context]
    B --> C[Propose patch]
    C --> D{Static checks pass?}
    D -->|Yes| E{Sandbox tests pass?}
    D -->|No| F{Attempts left?}
    E -->|No| F
    F -->|Yes, with failure details| C
    F -->|No| G[Report unresolved failure]
    E -->|Yes| H[Show diff and results for review]
    H -->|Approved| I[Apply patch]
    H -->|Declined| J[Keep original file]
```

The five layers divide responsibilities as follows.

| Layer                   | Components                                 | Responsibility                                                |
| ----------------------- | ------------------------------------------ | ------------------------------------------------------------- |
| 1. Terminal Interface   | Typer, Rich                                | Developer interaction and CLI commands                        |
| 2. Static Preprocessing | Traceback Parser, Python AST, Ruff, Bandit | Error analysis, code extraction and validation                |
| 3. Agentic Core         | LangGraph, Llama API, Pydantic             | Root cause analysis, patch generation and retry orchestration |
| 4. Execution Layer      | Docker, pytest                             | Isolated execution and automated testing                      |
| 5. BDA Analytics        | Apache Parquet, SQLite, PySpark            | Telemetry storage and historical analytics                    |

## Technology Stack

| Component            | Technology             |
| -------------------- | ---------------------- |
| Programming Language | Python 3.11+           |
| CLI                  | Typer, Rich            |
| Agent Orchestration  | LangGraph              |
| LLM                  | Meta Llama API         |
| Structured Outputs   | Pydantic               |
| Code Analysis        | Python AST             |
| Static Analysis      | Ruff, Bandit           |
| Patch Management     | Unified Diff           |
| Sandboxed Execution  | Docker, docker-py      |
| Automated Testing    | pytest, unittest       |
| Telemetry Storage    | Apache Parquet, SQLite |
| Big Data Processing  | Apache Spark / PySpark |

## Development Setup

The package supports Python 3.11+ and the repository pins Python 3.12. From the repository root, use [uv](https://docs.astral.sh/uv/) to install the locked dependencies and check the CLI.

```bash
uv sync --locked
uv run debug-agent --help
uv run pytest -q
uv run ruff check src tests
```

The [smoke tests](tests/test_cli_smoke.py) check the package version and CLI help. They require no model credentials or running Docker daemon.

## Usage

Use `uv run debug-agent fix --help` and `uv run debug-agent analytics --help` to inspect the current options. The commands below show the intended workflow once the pipelines are implemented.

### Debug and Repair

Run the debugging agent against a Python file and its associated test suite:

```bash
uv run debug-agent fix \
    --file path/to/source.py \
    --test path/to/test_source.py \
    --max-iters 5
```

The agent will analyze the code, generate a patch, validate it, and execute the tests in the Docker sandbox.

### Run Analytics

Generate an analytical report from previously collected debugging telemetry:

```bash
uv run debug-agent analytics \
    --logs data/telemetry.parquet \
    --report summary
```

## Evaluation Metrics

The system will be evaluated using a curated collection of buggy Python programs, including selected QuixBugs and BugsInPy examples, along with custom test cases.

For each bug, first confirm that the original code fails its test suite. Keep the tests fixed across attempts. Count each reproducible bug once, including unresolved cases in the denominator for both success rates.

| Metric                  | Description                                                                    |
| ----------------------- | ------------------------------------------------------------------------------ |
| Pass@1                  | Percentage of bugs successfully fixed on the first attempt                     |
| Pass@5                  | Percentage of bugs fixed within five attempts                                  |
| Mean Iterations-to-Fix  | Average attempts among resolved bugs                                   |
| Safety Guard Catch Rate | Percentage of known invalid or destructive patches rejected before execution |

The complete hybrid system will also be compared against a Zero-Shot Llama baseline to evaluate the contribution of AST analysis, validation, and iterative repair.

## Project Scope

**Initial target:** Python 3.x programs with pytest or unittest test suites.

The system is designed as a standalone, terminal-based developer tool running on Linux or WSL2 Ubuntu.

## Future Scope

Potential extensions include:

- Repository-level debugging and multi-file code analysis.
- Support for additional programming languages.
- Automated regression test generation.
- Integration with GitHub repositories and pull requests.
- Advanced repair analytics and historical bug-pattern analysis.

## Research Inspiration

The project draws inspiration from research in Automated Program Repair (APR), particularly:

- [AutoCodeRover: Autonomous Program Improvement (ISSTA 2024)](https://doi.org/10.1145/3650212.3680384)
- [Debug Like a Human: A Large Language Model Debugger via Verifying Runtime Execution Step by Step](https://arxiv.org/abs/2402.16906)

---

**Autonomous Code Debugging and Repair Agent**

*Combining intelligent code analysis, execution-guided repair, and data-driven evaluation to make debugging more autonomous and reliable.*

## Contributors

- Bantupalli Lakshit Rahul
- Pranav Narwade
- Abhishek Gangwar
- Saumya Bajpai
