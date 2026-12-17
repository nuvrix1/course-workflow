# Course workflow

Turn a set of teaching materials into a navigable course with lessons, checkpoints and independent practice. The [workflow](convert-course/SKILL.md) guides authoring and review. Two read-only command-line tools trace static pages and inspect caption timing. You supply the materials and build the site with your chosen tools.

## Start a pilot

1. Pick one task a learner should be able to solve unaided. Fill in the [unit brief](convert-course/assets/unit-brief.md).
2. Design a short demonstration and a checkpoint that prepare the learner for that task. Follow the [production guide](convert-course/references/production.md) for an example, file formats and acceptance checks.
3. Trace the path in both directions. Check a wrong answer, a hint, a retry and an old link after a revision.

The `convert-course` directory is also a standalone agent skill. To use it with a compatible tool, copy that directory intact into the tool's skills directory. The workflow and templates can be used independently of any agent.

## Run the tools

Use Python 3.10 or newer. Only the unit tracer requires `lxml`. Run from this directory in an environment with the dependency installed.

```sh
python -m pip install -r requirements.txt
python -B convert-course/scripts/trace_unit.py --help
python -B convert-course/scripts/cue_sheet.py --help
```

Keep inputs, reports and generated sites outside this repository. Both tools print information from the supplied files, potentially including copyrighted or private text. They do not anonymize inputs. Review rights, identifiers and metadata before sharing any output.
