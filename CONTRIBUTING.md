# Contributing

Start with a working copy and a short, invented learning task. Keep source documents, instructor keys, draft sites, caches and reports outside the checkout. The [production guide](docs/production.md) describes the directory layout. A Python installation is sufficient for most changes.

## Change a lesson

1. State the independent decision and describe an error that a reasonable learner could make. Work the task by a second method.
2. Edit the smallest activity or table that owns the change. Keep stable IDs. When a decision changes meaning, check that previous answers remain separate from new fields.
3. Run a rehearsal and inspect its required path, optional help and print version. For a spoken change, regenerate and check the affected passages and cues. Keep recordings and models out of source control.
4. Add a test for the error or boundary case. Prefer a calculation independent of the stored key. One acceptable drawing or explanation rarely covers all defensible responses.

## Change the compiler or player

Keep the ordinary build local and dependency-free. Add optional libraries behind the relevant command. Check generated HTML, SVG, MathML and JavaScript on untrusted text. When an input affects a page or a recording, include it in the corresponding cache key. Change the speech profile revision for incompatible synthesis changes. Compare a small edit against a fresh build and run the [verification steps](docs/verification.md) appropriate to the change.

Test local files and the loopback server. Prefer isolated browser contexts, fixture data and semantic layout checks. Verify keyboard operation, motion preferences, playback, storage failures and at least one narrow viewport when changing controls. Never attach a personal browser profile or real learner data to a test.

## Prepare reviewed source

Read the [license and privacy review](docs/rights.md). Describe any change to rights, dependencies, public file contents or saved learner work. Add reviewed paths and parent directories explicitly to `.gitignore`. Keep reports private. In a clean source tree, run `python -B tools/release.py --strict`. Inspect every changed file even if the scan passes. Use a disposable copy for a package build. No command in this workflow uploads a release.

The complete web editions in `examples/ece210` and `examples/ece313` are reviewed snapshots. Work on a separate copy. For a new edition, review the changes and licenses, check the silent streams and inspect the generated material. Update [the explicit course paths](examples/.gitignore) and the corresponding pin in [the packer](tools/release.py) only after review. Each pin is `courseflow.common.digest` of a dictionary mapping every file path relative to that edition to its lowercase SHA-256 hex digest. Do not import a working directory or another repository's history.
