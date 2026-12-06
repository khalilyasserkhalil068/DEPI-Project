# Contributing

This repository is organized as a sequence of project phases. Each phase should
be reviewable on its own and merged into `main` before the next dependent phase
starts.

## Branches and pull requests

- Keep `main` as the shared, runnable integration branch. Do not commit phase
  work directly to `main`.
- Create each phase branch from the latest `origin/main` after its prerequisites
  have merged. Use names such as `feat/phase-05-final-evaluation` or
  `fix/phase-05-test-metrics`.
- Open one pull request per phase and target `main`. State the prerequisite
  phases and link their pull requests when relevant.
- Merge phases in order. If an older phase is still under review, keep later
  work in a separate branch and update it from `main` after the prerequisite
  merges; do not leave earlier phase commits duplicated in a later pull request.
- Keep pull requests focused. Include the reason, the files or outputs changed,
  reproducibility steps, and the evidence reviewers need to check the result.
- Do not commit raw dataset files, local environments, credentials, or model
  checkpoints. Share large artifacts through the team's agreed artifact
  storage and document their location and integrity metadata in the pull
  request.

## Phase 5 handoff

1. Update the local checkout from `main` only after Phase 3 and Phase 4 are
   merged:

   ```bash
   git switch main
   git pull --ff-only origin main
   git switch -c feat/phase-05-final-evaluation
   ```

2. Follow the setup and data preparation steps in `README.md`. Dataset files,
   split manifests, and normalization statistics are generated locally and are
   not fetched from Git.
3. Use `reports/tables/phase4_selection_summary.json` to identify the validation
   selection. Retrieve its checkpoint from the team's artifact storage; verify
   the model, class order, band order, and normalization metadata before use.
4. Evaluate the chosen checkpoint on `data/splits/test.csv` once. Do not use
   test results to choose a model or tune parameters. Commit reproducible code,
   configuration, and small report tables; keep the checkpoint itself out of
   Git.
5. Open a pull request titled `Phase 5: final test evaluation` and fill in the
   Phase 5 handoff, evaluation details, and review checklist in the pull
   request template.

## Pull request checklist

- The branch starts from current `main`, and the pull request targets `main`.
- The change follows the agreed class order, band order, split definitions,
  and project configuration.
- Dataset files, checkpoints, credentials, and machine-specific paths are not
  included.
- The description explains setup, commands, outputs, and any artifact needed
  to reproduce the work.
- The applicable acceptance criteria in `PROJECT_PLAN.md` are addressed.
