# Contributing

This repository is organized as a sequence of project phases. A phase pull
request is merged only after its prerequisites, and each phase's changes should
stay independently reviewable.

## Branches and pull requests

- Keep `main` as the shared, runnable integration branch. Do not commit phase
  work directly to `main`.
- Create each phase branch from the latest `origin/main` after its prerequisites
  have merged. Use names such as `feat/phase-05-final-evaluation` or
  `fix/phase-05-test-metrics`.
- If a prerequisite pull request is still open, a dependent branch may start
  from that phase branch. Target its pull request at the prerequisite branch so
  the review shows only the dependent phase's changes. Link the prerequisite
  pull request in the description.
- After the prerequisite merges into `main`, make sure the dependent branch is
  based on the new `origin/main`, then retarget its pull request to `main`.
  Rebase or cherry-pick the dependent phase's commits if the merge method
  requires it, and verify the pull request diff no longer repeats earlier phase
  changes. Merge phases in order.
- When all prerequisites are already in `main`, create the phase branch from
  `origin/main` and target its pull request at `main`.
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
