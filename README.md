# Idea Infra

**Turn research ideas into traceable experiments.**

A small, local-first experiment foundation for researchers working with existing codebases.
Start with a baseline and a variant. Keep their commands, configurations, logs, and metrics together.

**Status: early prototype.** The local runner and metric comparison work. Automated code changes,
remote execution, training orchestration, and VLN integration are roadmap items, not shipped features.

## Quick start

Use Python 3.10 or newer. The runner uses only the standard library. Run either
example from the repository root. Each command captures the new run directory,
so you can compare the two results without looking up their IDs.

**PowerShell**

```powershell
$baseline = python -m idea_infra run examples/toy/baseline.json
$variant = python -m idea_infra run examples/toy/variant.json
python -m idea_infra compare "$baseline" "$variant"
```

**Bash**

```bash
baseline=$(python -m idea_infra run examples/toy/baseline.json)
variant=$(python -m idea_infra run examples/toy/variant.json)
python -m idea_infra compare "$baseline" "$variant"
```

You should see the following comparison for the eight synthetic samples.

| Metric | Baseline | Variant | Delta |
|---|---:|---:|---:|
| accuracy | 0.75 | 1.0 | 0.25 |
| samples | 8 | 8 | 0 |

The toy experiment changes the classification threshold from 0.7 to 0.5.
These numbers demonstrate how the comparison works on a fixed fixture.
Each run keeps its files under `runs/`. To use the shorter `idea` command,
install the project with `python -m pip install -e .`.

## Bring your experiment

Write a JSON specification with a `name`, `hypothesis`, `cwd`, and `command` array.
`cwd` is relative to the specification file. `{python}` resolves to the current interpreter.
The command runs without a shell. Specifications are executable instructions: run only trusted ones.

Your program receives `IDEA_RUN_DIR`. Write a flat JSON object of finite numeric metrics to
`$IDEA_RUN_DIR/metrics.json` and other artifacts to that directory. Environment variables are
inherited but not dumped into the record. Avoid putting secrets in commands, specifications, or logs.

```text
runs/<timestamp-id>/
  spec.json       # original experiment specification
  run.json        # resolved command, timing, status, Git commit and working-tree status
  stdout.log
  stderr.log
  metrics.json    # written by the experiment
```

## What the prototype guarantees—and what it does not

- Nonzero command exits are recorded as failures and propagated to the caller.
- Comparison refuses failed runs and reports numeric differences, not statistical significance.
- Git commit and dirty status are recorded. Uncommitted files, datasets, dependencies, and
  external services are **not** snapshotted. A record alone does not guarantee reproducibility.
- Commands execute in the specified working directory, without sandboxing or resource limits.
- Interrupt handling terminates the direct child; descendant process cleanup is not guaranteed.
- A zero exit code means execution succeeded, not that the hypothesis was supported.

## Roadmap

1. Harden local execution: validation, timeouts, process-tree cancellation, environment provenance.
2. Add experiment groups, repeated seeds, comparable configurations, and saved reports.
3. Translate idea documents into reviewable experiment specifications.
4. Introduce adapters for remote execution and a public VLN evaluation example.
5. Extend to training jobs, checkpoints, and dependency-aware ablations.

The core stays domain-independent. Research-specific models, metrics, and simulators belong in adapters.
Private research notes, datasets, credentials, and model weights should stay outside this repository.

## Development

```bash
python -m unittest discover -s tests -v
```

Contributions are welcome. Start with a small issue describing the workflow and a reproducible example.
See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).
