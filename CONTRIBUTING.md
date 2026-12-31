# Contributing

Thanks for taking an interest. This project welcomes issues and pull requests.

## Workflow

1. Open an issue first (story, bug or change request) so the change is agreed.
2. Branch from `main`: `feature/<short-name>` or `fix/<short-name>`.
3. Keep the checks green locally:

   ```bash
   pip install -e ".[dev]"
   ruff check src tests && ruff format --check src tests && mypy src && pytest
   ```

4. Open a pull request using the template; the code owner reviews every change.

## Conventions

- Python: typed, formatted with ruff, tests for every behaviour change
- Commits: imperative mood, e.g. `Add province breakdown to the API`
- Data: synthetic only - never commit real customer information
- Changelog: add a line under the next version in `CHANGELOG.md`

<!-- SPDX-License-Identifier: MIT -->
