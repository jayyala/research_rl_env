# Kepler Period Recovery Environment

> A compact RL environment for agentic scientific research on noisy, real-world time-series data.

This repository packages a realistic signal-extraction task built from NASA Kepler light curves. It simulates an astrophysics research workflow: an agent is given anonymized FITS files and must recover exoplanet orbital periods by building an end-to-end detection pipeline under finite compute and time constraints.

The environment sits at the intersection of scientific computing, noisy time-series analysis, and agent evaluation. The astronomy setting is interesting on its own, and it also overlaps with quant-style research workflows where weak signal must be extracted from large datasets full of noise under practical search and runtime constraints.

The emphasis is on reproducibility, deterministic scoring, and an agent-facing workflow that is hard in the right way.

## Why This Is Relevant

- It uses real observational data rather than synthetic toy arrays.
- It requires full-pipeline reasoning: file parsing, filtering, normalization, search, ranking, and structured output.
- It is deterministic and scoreable, which makes it suitable for benchmarking agent behavior.
- It mirrors quant-style research workflows where useful signal is sparse, noise is heavy, and compute budgets matter.
- It tests real research behavior rather than superficial command execution.
- Astronomy is a strong source domain for this style of task because astronomers routinely work on weak-signal detection over massive datasets with imperfect measurements.

## Task Snapshot

| Item | Value |
| --- | --- |
| Domain | Astronomy, time-series signal extraction |
| Objective | Recover orbital periods from Kepler transit light curves |
| Input data | 8 anonymized star systems, 96 FITS files, about 39 MB |
| Output | `/app/output/periods.csv` |
| Scoring | Hidden-label F1 with 2% relative tolerance |
| Pass threshold | `F1 >= 0.80` |
| Environment budget | 2 CPUs, 4 GB RAM, 2 hour agent timeout |
| Evaluation style | Deterministic hidden-label scoring |

## Workflow

```mermaid
flowchart LR
    A[Kepler FITS files] --> B[Quality filtering]
    B --> C[NaN removal and normalization]
    C --> D[Bounded period search]
    D --> E[Multi-signal candidate recovery]
    E --> F[CSV predictions]
    F --> G[Deterministic hidden-label scoring]
```

The agent must:

1. Parse all FITS files under `/app/data/lightcurves/`.
2. Drop rows with nonzero quality flags.
3. Remove NaNs and normalize flux.
4. Search for one or more periodic transit signals per star.
5. Write `star_id,period_days` predictions to `/app/output/periods.csv`.

## Why This Makes a Good RL Environment

This environment is useful for evaluating more than code generation. It tests whether an agent can operate like a research system:

- form and revise a search strategy instead of brute-forcing the full space
- work with scientific file formats and messy numerical data
- balance recall against precision under hidden evaluation
- make runtime-aware decisions in a constrained environment
- produce a clean final artifact from an ambiguous, noisy problem

That is closer to real research work than benchmark tasks that mostly reward syntax recall or format matching.

## Why It Matters Beyond Astronomy

The workflow here transfers naturally to quant-relevant capability:

- large datasets must be filtered before any search is useful
- the signal of interest is weak relative to the background noise
- naive exhaustive search is too expensive, so bounded search matters
- false positives are costly, but missing real signal is also costly
- practical success comes from combining domain intuition with robust engineering

That makes the environment interesting beyond its source domain. Improvements here should matter not just for astrophysics-style tasks, but for a broader class of research problems where extracting signal from noisy time-series is the core challenge.

## Repository Layout

- `task/`: packaged evaluation environment
- `task/instruction.md`: agent-facing task statement
- `task/tests/`: visible checks and hidden-label evaluator
- `task/environment/`: Docker image definition and environment hints
- `download_kepler_lightcurves.py`: downloader for the raw Kepler subset
- `run_harbor_claude_code.sh`: run the environment with Harbor's `claude-code` agent
- `run_harbor_opus.sh`: run the environment with Harbor's `terminus-2` agent

## Running It

If you already use Harbor, the fastest local entry points are:

```bash
./run_harbor_claude_code.sh
./run_harbor_opus.sh
```

To refresh the top-level raw data copy:

```bash
python3 download_kepler_lightcurves.py
```

Both run scripts expect `ANTHROPIC_API_KEY` or `CLAUDE_API_KEY` to be set.

## What This Repo Demonstrates

- turning a real scientific workflow into a reproducible agent environment
- packaging that workflow as a clean, reproducible research environment
- designing deterministic scoring around hidden ground truth
- evaluating signal recovery instead of shallow formatting compliance
- building tasks that sit at the intersection of research, engineering, and decision-making under noise

This repository explores how to turn an interesting astrophysics workflow into a compact environment with real data, meaningful failure modes, and scoring that reflects actual problem solving.
