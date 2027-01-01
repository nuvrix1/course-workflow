# Contributing

Use fictional examples. Keep source documents, answer keys, reports, models and builds [outside the checkout](docs/production.md).

## Change a lesson

Solve the problem independently and add a test for a likely mistake. Keep IDs stable unless the meaning of a saved answer changes. Check hints, print and any revised [narration](docs/narration.md).

## Change the compiler or player

Keep the core build local and dependency-free. Test untrusted text in generated pages. Update cache keys when inputs change. Bump the speech profile revision for incompatible changes. Compare incremental and clean builds.

Run the relevant [checks](docs/verification.md). Use isolated browser contexts and fictional data for both local files and HTTP.

## Prepare reviewed source

Review [rights and privacy](docs/rights.md). List new files and parent directories explicitly in [.gitignore](.gitignore). Describe changes to dependencies, licenses and saved work. Run `python -B tools/release.py --strict` in a clean checkout.

Work on separate copies of the four courses. For ECE 110 and MATH 416, build from `source/` in a new directory outside the checkout and compare it with `site/`. Copy only the verified offline files to `site/` after review. For ECE 210 and ECE 313, use the Node and Python builders in each course. Preserve old bookmarks, work IDs and media timing whenever possible.

Review files, licenses and media before updating [course paths](examples/.gitignore) and [release pins](tools/release.py). Each pin is `courseflow.common.digest` of a dictionary mapping each file’s path relative to its edition to its lowercase SHA-256 hex digest.
