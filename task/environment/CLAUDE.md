# Task Workflow

- Work only inside `/app`.
- Use Claude Code file editing tools for substantial code changes. Do not write large scripts via terminal heredocs.
- Start with a one-star smoke test before running the full dataset.
- If a search on one star produces no useful output for about 2 minutes, stop it and simplify the search.

# Detection Strategy

- Avoid exhaustive BLS/autoperiod searches that generate extremely large period grids.
- Prefer bounded or coarse-to-fine searches over a practical grid.
- Keep each individual period search comfortably below a few hundred thousand trial periods.
- Validate period-search runtime on one star before scaling to all stars.

# Completion

- Final output must be `/app/output/periods.csv` with header `star_id,period_days`.
- Before finishing, verify that the CSV exists and has at least the header row.
