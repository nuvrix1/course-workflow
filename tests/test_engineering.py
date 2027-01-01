"""Check the teaching decisions and build commands in the engineering walkthrough."""

import unittest
from argparse import Namespace
from itertools import product
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

from courseflow.__main__ import run
from courseflow.assets import FONT_FILES, typeface
from courseflow.build import compile_course
from courseflow.catalog import read_course
from courseflow.checks import Page, check_site
from courseflow.common import PACKAGE, Problem, file_hash, load, write_json
from courseflow.evidence import audit_timeline, route

PILOTS = PACKAGE.parent / "examples" / "pilots"


def answers(name):
    course = read_course(PILOTS / name)
    return {
        part["id"]: [field["key"] for field in part["fields"]]
        for activity in course.activities.values()
        for slide in activity["slides"]
        for part in slide.get("parts", [])
    }


class Engineering(unittest.TestCase):
    def test_switch_layout_and_refresh_menu(self):
        with TemporaryDirectory() as folder:
            site = Path(folder) / "site"
            project = copytree(PACKAGE / "examples/starter", Path(folder) / "project")
            catalog = project / "course.json"
            data = load(catalog)
            lesson = site / "pages/border.html"

            def rebuild():
                write_json(catalog, data)
                compile_course(project, site, strict=True)
                return lesson.read_text(encoding="utf-8")

            original = rebuild()
            self.assertNotIn("engineering.css", original)
            data["layout"] = "engineering"
            page = rebuild()
            self.assertIn('data-layout="engineering"', page)
            self.assertIn('id="assignments"', page)
            self.assertNotIn("Independent study edition", page)
            self.assertNotIn("UIUC", page)
            for path, pin in FONT_FILES.items():
                self.assertEqual(file_hash(site / path), pin)

            data["studyNotice"] = "For <learners> & teachers"
            data["disclaimer"] = "A <workshop> & lab"
            data["sections"][0]["title"] = "Shapes & sizes"
            page = rebuild()
            self.assertIn("Shapes &amp; sizes", page)
            self.assertIn("A &lt;workshop&gt; &amp; lab", page)
            outline = (site / "index.html").read_text(encoding="utf-8")
            self.assertIn("For &lt;learners&gt; &amp; teachers", outline)
            data["disclaimer"] = "Revised workshop"
            self.assertIn("Revised workshop", rebuild())
            data["sections"][0]["title"] = "New outline"
            self.assertIn("New outline", rebuild())

            data["layout"] = "default"
            self.assertEqual(rebuild(), original)
            self.assertFalse(list((site / "assets").glob("engineering*.css")))
            self.assertFalse(any((site / path).exists() for path in FONT_FILES))

    def test_layout_inputs(self):
        with TemporaryDirectory() as folder:
            project = copytree(PILOTS / "ece313", Path(folder) / "project")
            catalog = project / "course.json"
            data = load(catalog)
            for field, value in (("layout", "other"), ("studyNotice", 1), ("disclaimer", "")):
                with self.subTest(field=field), self.assertRaises(Problem):
                    write_json(catalog, {**data, field: value})
                    read_course(project)
            site = Path(folder) / "site"
            for field in ("studyNotice", "disclaimer"):
                with self.subTest(field=field), self.assertRaisesRegex(Problem, "private paths"):
                    write_json(catalog, {**data, field: "../notes.txt"})
                    compile_course(project, site)
            write_json(catalog, data)
            font = typeface(PACKAGE.parent / "examples/ece313/assets")
            for key in (*font, "assets/extra.txt"):
                with self.subTest(key=key), self.assertRaisesRegex(Problem, "reviewed Nunito"):
                    compile_course(project, site, font={**font, key: b"changed"})
            self.assertFalse(site.exists())

    def test_init_engineering_template(self):
        for name in ("ece110", "ece210", "ece313", "math416"):
            with self.subTest(name=name), TemporaryDirectory() as folder:
                project = Path(folder) / name
                args = Namespace(action="init", project=project, template=name)
                run(args)
                origin = (
                    PILOTS / name if name in ("ece210", "ece313") else PILOTS.parent / name / "source"
                )
                original = read_course(origin)
                copy = read_course(project)
                self.assertEqual(copy.data, original.data)
                self.assertEqual(copy.activities, original.activities)
                self.assertEqual(
                    {p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file()},
                    {"course.json", *(f"activities/{k}.json" for k in original.activities),
                     *(("models.css", "models.js", "LICENSE.txt", "CREDITS.txt")
                       if "noteModels" in copy.data else ())},
                )
                if "noteModels" in copy.data:
                    for asset in ("models.js", "models.css"):
                        self.assertEqual(file_hash(project / asset), file_hash(origin / asset))
                    self.assertEqual(file_hash(project / "LICENSE.txt"),
                                     file_hash(origin.parent / "site" / "LICENSE.txt"))
                    credits = (project / "CREDITS.txt").read_text(encoding="utf-8")
                    self.assertIn(f"examples/{name}/source", credits)
                    self.assertIn("Code under MIT", credits)
                    (project / "models.js").write_text("throw 1;")
                    with self.assertRaisesRegex(Problem, "Unreviewed Notes models"):
                        compile_course(project, Path(folder) / "site")
                with self.assertRaises(Problem):
                    run(args)

    def test_meter_loading(self):
        keys = answers("ece210")
        self.assertEqual(keys["change"], ["meter"])
        self.assertEqual(keys["direct"], ["one"])
        self.assertEqual(keys["buffer"], [4, 0])
        # Use the loop current in mA and the actual current available to the load.
        direct = 3 / (4 + 8) * 8
        buffered = min(3 / 8, 0.2) * 8
        self.assertLess(abs(3 - direct), abs(3 - buffered))
        self.assertEqual(keys["readings"], [direct, buffered, "direct"])
        self.assertEqual(direct, min(3 / 8, 0.25) * 8)  # Walkthrough edit

    def test_follower_closes_before_the_meter_connects(self):
        course = read_course(PILOTS / "ece210")
        film = next(s for s in course.activities["meter"]["slides"] if s["id"] == "sensor")
        items = film["scene"]["items"]
        feedback = items["feedback"]["points"]
        tip = max(items["amp"]["points"], key=lambda point: point[0])
        self.assertEqual(feedback[0], tip)
        left = min(x for x, y in items["amp"]["points"])
        self.assertEqual(feedback[-1], [left, items["minus"]["at"][1]])
        self.assertIn(items["junction"]["at"], feedback)
        self.assertEqual(items["output"]["points"][0], items["junction"]["at"])
        self.assertEqual(items["output"]["points"][-1], items["meter"]["points"][0])
        with TemporaryDirectory() as folder:
            site = Path(folder) / "site"
            compile_course(PILOTS / "ece210", site, strict=True)
            page = Page()
            page.feed((site / "pages/meter.html").read_text(encoding="utf-8"))
            page.close()
            events = next(f["events"] for f in page.films if f["base"] == "meter--sensor")
            traces = {e["id"]: e for e in events if e["op"] == "trace"}
            closed = traces["feedback"]["t"] + traces["feedback"]["ms"]
            self.assertLess(closed, traces["output"]["t"])

    def test_pattern_probabilities(self):
        keys = answers("ece313")
        self.assertEqual(keys["both"], ["both"])
        self.assertEqual(keys["on"], ["patterns"])
        flags = list(product((0, 1), repeat=3))
        hits = sum(sum(pattern) == 2 for pattern in flags)
        self.assertEqual(keys["uniform"], [hits / len(flags)])
        self.assertAlmostEqual(keys["weighted"][0], 0.5 * hits / (len(flags) - 1))

    def test_gain_and_current_budget(self):
        keys = answers("ece210")
        self.assertEqual(keys["change-load"], ["both"])
        self.assertAlmostEqual(keys["target"][0], 0.6 * (1 + 9 / 3))
        self.assertEqual(keys["supply"], ["total"])
        # Calculate currents from each circuit's parallel resistance in kilohms.
        networks = [1 / (1 / 6 + 1 / divider) for divider in (4, 40)]
        currents = [3 / resistance for resistance in networks]
        self.assertGreater(currents[0], 0.7)
        self.assertLess(currents[1], 0.7)
        for result, expected in zip(keys["scale"][:2], currents, strict=True):
            self.assertAlmostEqual(result, expected)
        self.assertEqual(keys["scale"][2], "large")
        self.assertAlmostEqual(keys["actual"][0], 0.7 * networks[0])
        self.assertEqual(keys["tap"], [0.5 / 2])
        self.assertEqual(keys["voltage"], [0.5 * (1 + 4 / 2)])
        self.assertEqual(keys["capacity"], [1.5 / 3 + 1.5 / 6])

    def test_gain_route(self):
        project = PILOTS / "ece210"
        unit = route(project, "gain", details=True)
        self.assertEqual(unit["requires"], ["loading"])
        self.assertEqual(unit["notes"], "gain-notes")
        lesson, checkpoint, homework = unit["required"]
        self.assertTrue(lesson["slides"][0]["ideas"][0]["prediction"])
        self.assertIn("0.5 mA", " ".join(checkpoint["slides"][0]["body"]))
        problem, guide = homework["slides"]
        self.assertTrue(guide["optional"])
        self.assertIn("0.7 mA", " ".join(problem["body"]))
        fields = problem["tasks"][0]["fields"]
        self.assertEqual(fields[0]["unit"], "mA")
        self.assertEqual(fields[2]["choices"]["large"], "B only")
        self.assertTrue(all("key" not in field for field in fields))
        self.assertNotIn("body", route(project, "gain")["required"][-1]["slides"][0])
        self.assertNotIn(("design", "guide"), list(read_course(project).path()))

    def test_silent_pilots(self):
        cases = [
            ("ece210", "loading", "meter", "sensor", "Circuits and Signals contributors"),
            ("ece313", "readings", "patterns", "lamps", "Engineering Probability contributors"),
        ]
        for name, unit, activity, slide, credit in cases:
            with self.subTest(course=name), TemporaryDirectory() as folder:
                project, site = PILOTS / name, Path(folder) / "site"
                stages = route(project, unit, details=True)["required"]
                self.assertEqual(
                    [s["activity"] for s in stages], ["prelecture", "checkpoint", "homework"]
                )
                compile_course(project, site, strict=True)
                result = check_site(site)
                self.assertEqual(result["voiced"], 0)
                self.assertEqual(result["films"], 2 if name == "ece210" else 1)
                timeline = audit_timeline(site, activity, slide)
                self.assertGreaterEqual(timeline[0]["quiet_ms"], 5000)
                predictions = []
                for path in (site / "pages").glob("*.html"):
                    page = Page()
                    page.feed(path.read_text(encoding="utf-8"))
                    page.close()
                    for film in page.films:
                        for cue in film["cues"]:
                            if cue["predict"]:
                                predictions.append(cue["id"])
                                last = next(
                                    c for c in reversed(film["captions"]) if c[0] < cue["end"]
                                )
                                self.assertEqual(last[1], cue["end"])
                                self.assertTrue(last[2].endswith("?"))
                self.assertEqual(len(predictions), result["films"])
                outline = (site / "index.html").read_text(encoding="utf-8")
                self.assertIn("Independent study", outline)
                self.assertIn('href="CREDITS.txt"', outline)
                credits = (site / "CREDITS.txt").read_text(encoding="utf-8")
                self.assertIn(credit, credits)
                self.assertIn("https://creativecommons.org/licenses/by/4.0/", credits)
                self.assertIn(f"examples/{name}", credits)
                repeat = compile_course(project, site, strict=True)
                self.assertEqual(repeat["totals"]["files_written"], 0)


class NativeMath(unittest.TestCase):
    def test_partial_reveals_keep_operator_layout(self):
        from courseflow.mathtext import math

        partial = math(r"x\phantom{=2y}")
        hidden = ' aria-hidden="true" style="visibility:hidden"'
        self.assertEqual(partial.count(hidden), 3)
        self.assertEqual(partial.replace(hidden, ""), math("x=2y"))
        for expr in (r"\phantom", r"\phantom{", r"\phantom{}"):
            with self.assertRaises(Problem):
                math(expr)

    def test_short_arguments_and_units(self):
        from courseflow.mathtext import math

        self.assertIn("<mfrac><mn>3</mn><mn>8</mn></mfrac>", math(r"\tfrac38"))
        self.assertIn("<mn>120</mn>", math(r"\frac{120}5"))
        self.assertIn("<mn>0.25</mn>", math(r"\frac{0.25}{v}"))
        line = math(r"I'_{\rm load}=2\,\mathrm{mA/V^2}")
        self.assertIn("<msubsup>", line)
        self.assertIn("<mo>′</mo>", line)
        self.assertIn('<mi mathvariant="normal">A</mi>', line)
        self.assertIn('<msup><mi mathvariant="normal">V</mi><mn>2</mn></msup>', line)
        self.assertIn("<mi>Ω</mi>", math(r"3\,\Omega"))

    def test_matrices_and_dividers(self):
        from courseflow.mathtext import math

        augmented = math(r"\left[\begin{array}{cc|c}2&1&0\\0&1&-2\end{array}\right]")
        self.assertEqual(augmented.count("<mtr>"), 2)
        self.assertEqual(augmented.count("<mtd"), 6)
        self.assertEqual(augmented.count("border-left"), 2)
        self.assertIn('<mo stretchy="true">[</mo>', augmented)
        matrix = math(r"\begin{pmatrix}a&\frac12\\b&\sqrt c\end{pmatrix}\binom20")
        self.assertIn("<mrow><mo>(</mo><mtable>", matrix)
        self.assertIn("</mtable><mo>)</mo></mrow>", matrix)
        self.assertIn('<mfrac linethickness="0"><mn>2</mn><mn>0</mn>', matrix)

    def test_notation_and_annotations(self):
        from xml.etree.ElementTree import fromstring

        from courseflow.mathtext import math

        for source, readable in (
            (r"\operatorname{span}\{a,b\}\subseteq\mathbb{R}", "span{a,b}⊆ℝ"),
            (r"\mathcal M\in\mathbb F", "ℳ∈𝔽"),
            (r"\langle x,y\rangle=\overline{\langle y,x\rangle}", "⟨x,y⟩=⟨y,x⟩¯"),
            (r"A^{\mathsf T}\mathbf0=\mathbf0", "A𝖳𝟎=𝟎"),
            (r"\|v\|\ge0\iff x\notin\varnothing", "‖v‖≥0⟺x∉∅"),
        ):
            with self.subTest(source=source):
                self.assertEqual("".join(fromstring(math(source)).itertext()), readable)
        self.assertIn("<munder>", math(r"\underbrace{x+y}_{u}"))
        self.assertIn('<mover accent="false">', math(r"u\xrightarrow{T}v"))
        self.assertIn("<mo>=</mo></mrow><mrow><mo>?</mo>", math(r"a\stackrel{?}{=}b"))

    def test_escaped_text_and_rejected_constructs(self):
        from courseflow.mathtext import math

        cell = math(r"\begin{pmatrix}\text{<img src=x> & y}\end{pmatrix}")
        self.assertIn("&lt;img src=x&gt; &amp; y", cell)
        self.assertNotIn("<img", cell)
        for value in (
            r"\begin{array}{cc|c}1&2\end{array}",
            r"\begin{pmatrix}1&2\\3\end{pmatrix}",
            r"\begin{pmatrix}1&2\end{array}",
            r"\begin{pmatrix}x",
            r"\begin{script}x\end{script}",
            r"\operatorname{<img>}",
            r"\mathbb{\input}",
            r"\left[1",
            r"\left\foo x\right]",
            r"\xrightarrow{\href{a}{b}}",
            r"\frac1",
            r"\mathrm" * 40 + "A",
            r"\text{" + "a" * 9000 + "}",
        ):
            with self.subTest(value=value[:50]), self.assertRaises(Problem):
                math(value)
