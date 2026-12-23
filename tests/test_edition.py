"""Source-only checks for the independent research edition."""

import json
import math
import re
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"


class ManuscriptTests(unittest.TestCase):
    def test_followup_recomputes(self) -> None:
        from scripts.robustness import recompute

        current = recompute()
        expected = (ROOT / "evidence/robustness.json").read_bytes()
        self.assertEqual(current, expected, "Follow-up changed. Review sh run.sh robustness and the evidence diff.")

    def test_publication_inputs(self) -> None:
        pilot = json.loads((ROOT / "evidence/pilot.json").read_text())
        publication = json.loads((ROOT / "publication.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())[
            "figures"
        ]
        expected = [
            "fig:panel1",
            "fig:panel2",
            "fig:panel3",
            "fig:panel4",
            "fig:design",
            "fig:evidence",
            "fig:panel5",
            "fig:panel6",
            "fig:paired",
            "fig:sensitivity",
            "fig:panel7",
        ]
        self.assertEqual([row["label"] for row in rows], expected)
        self.assertEqual(len(pilot["panels"]), 4)
        for panel in pilot["panels"]:
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(panel["values"])
            self.assertTrue(
                all(
                    type(n) in (int, float) and math.isfinite(n)
                    for n in panel["values"]
                )
            )
        chapter_for = {
            "fig:panel1": "00a_plate.md",
            "fig:panel2": "00b_plate.md",
            "fig:panel3": "00c_plate.md",
            "fig:panel4": "00d_plate.md",
            "fig:design": "02_methods.md",
            "fig:evidence": "03_results.md",
            "fig:panel5": "03_results.md",
            "fig:panel6": "03_results.md",
            "fig:paired": "04_discussion.md",
            "fig:sensitivity": "04_discussion.md",
            "fig:panel7": "05_reproducibility.md",
        }
        body = "\n".join(path.read_text() for path in sorted(PAPER.glob("0*.md")))
        for row in rows:
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            self.assertGreater(
                (PAPER / "figures" / row["filename"]).stat().st_size, 3000
            )
            chapter = (PAPER / chapter_for[row["label"]]).read_text()
            self.assertIn(row["label"], chapter)
            self.assertIn(row["caption"], chapter)
            self.assertIn(row["metadata"]["alt_text"], chapter)
            self.assertIn(f"figures/{row['filename']}", chapter)
            self.assertRegex(body, re.escape(f"[@{row['label']}]"))
        self.assertTrue((PAPER / "figures/cover.png").is_file())
        self.assertGreater((PAPER / "figures/cover.png").stat().st_size, 3000)
        cfg = (PAPER / "config.yaml").read_text()
        self.assertIn(publication["alt"], cfg)

    def test_cover_alt_matches_evidence(self) -> None:
        public = json.loads((ROOT / "evidence/public-summary.json").read_text())
        robust = json.loads((ROOT / "evidence/robustness.json").read_text())
        alt = json.loads((ROOT / "publication.json").read_text())["alt"]
        p = public["studies"]["primary"]
        s = public["studies"]["second"]
        p_stress = p["phases"]["stress"]
        s_stress = s["phases"]["stress"]
        tie = float(Fraction(robust["overall"]["finite_nonnegative_tie_seconds"]))
        lo = min(
            float(Fraction(row["finite_nonnegative_tie_seconds"]))
            for row in robust["leave_one_world_out"]
        )
        hi = max(
            float(Fraction(row["finite_nonnegative_tie_seconds"]))
            for row in robust["leave_one_world_out"]
        )
        for fragment in [
            f"{p_stress['gain'][0]:.2f}",
            f"{p_stress['gain'][1]:.2f}",
            f"n={p_stress['n']}",
            f"{p_stress['wins']} wins",
            f"{p_stress['ties']} ties",
            f"{p_stress['losses']} loss",
            f"{s_stress['gain'][0]:,.0f}",
            f"{s_stress['gain'][1]:.1f}",
            f"{s_stress['wins']} wins",
            f"{s_stress['losses']} losses",
            f"{p['restoration'][0]:.2f}",
            f"{p['restoration'][1]:.2f}",
            f"{tie:.1f}",
            f"{lo:,.1f} to {hi:,.1f}",
        ]:
            self.assertIn(fragment, alt)

    def test_formal_blocks_and_equation_refs(self) -> None:
        from scripts.number_equations import prepare

        body = "\n".join(path.read_text() for path in sorted(PAPER.glob("0*.md")))
        divs = re.findall(
            r"::: \{\.(definition|proposition|theorem|lemma|corollary|remark|axiom|claim|example) "
            r"#((?:def|prop|thm|lem|cor|rem|ax|claim|ex):[\w-]+) title=\"[^\"]+\"\}",
            body,
        )
        labels = {key for _, key in divs}
        self.assertEqual(
            labels,
            {
                "def:dispatcher-information",
                "def:recovery-delay",
                "prop:transit-successor-expectation",
                "prop:recovery-penalty",
                "prop:transit-caught-hold",
                "prop:nominal-gross-bias",
                "ex:seed17-hold",
            },
        )
        for _, key in divs:
            self.assertRegex(body, r"\[@" + re.escape(key) + r"(?:\]|;|,)")
        self.assertNotRegex(
            body, r"\b(?:Definition|Proposition|Theorem|Lemma|Corollary|Example)\s+\d+"
        )
        keys = prepare()
        self.assertEqual(len(keys), 14)
        for key in keys:
            self.assertIn(f"{{#eq:{key}}}", body)
            self.assertIn(f"[@eq:{key}]", body)
        for key in re.findall(r"\{#tbl:([\w-]+)\}", body):
            self.assertIn(f"[@tbl:{key}]", body)

    def test_followup_evidence_and_exhibit(self) -> None:
        extra = json.loads((ROOT / "evidence/robustness.json").read_text())
        for key in ("question", "finding", "limitation"):
            self.assertGreater(len(extra[key].strip()), 12)
        registry = json.loads((ROOT / "data/measurements.json").read_text())
        self.assertEqual(registry["inputs"]["evidence/robustness.json"]["data"], extra)
        self.assertEqual((PAPER / "03_results.md").read_text().count("#fig:panel5"), 1)
        self.assertTrue((ROOT / "scripts/robustness.py").is_file())
        self.assertEqual(
            len(
                json.loads((ROOT / "scripts/edition.json").read_text())[
                    "interpretation"
                ]
            ),
            4,
        )

    def test_chapters_and_references(self) -> None:
        files = sorted(PAPER.glob("[0-9][0-9]_*.md"))
        self.assertEqual([p.name[:2] for p in files], [f"{n:02d}" for n in range(6)])
        body = "\n".join(path.read_text() for path in files)
        self.assertIn("Daniel Ari Friedman", (PAPER / "config.yaml").read_text())
        self.assertIn("AI assistance", body)
        self.assertNotRegex(body, r"\{\{[A-Z][A-Z0-9_]*\}\}")
        keys = set(
            re.findall(r"@\w+\s*\{\s*([^,\s]+)", (PAPER / "references.bib").read_text())
        )
        citations = set(re.findall(r"(?<!\w)@([a-zA-Z][\w-]*)(?![\w:-])", body))
        self.assertTrue(keys & citations)
        self.assertFalse(citations - keys, citations - keys)

    def test_local_domain_digest(self) -> None:
        from hashlib import sha256

        if not (ROOT / "reference.py").exists():
            self.assertTrue(
                (ROOT / "dispatch.py").is_file() or (ROOT / "benchmark.py").is_file()
            )
            return
        records = json.loads((ROOT / "models/domain-reader.json").read_text())
        self.assertTrue(records)
        for record in records:
            source = ROOT / record["file"]
            self.assertEqual(
                sha256(source.read_bytes()).hexdigest(), record["source_sha256"]
            )
            self.assertTrue(record["axes"])
            self.assertGreater(record["edge_count"], 0)

    def test_registered_measurement_inputs(self) -> None:
        from hashlib import sha256

        registry = json.loads((ROOT / "data/measurements.json").read_text())
        self.assertIn("evidence/pilot.json", registry["inputs"])
        for name, value in registry["inputs"].items():
            source = ROOT / name
            self.assertTrue(source.resolve().is_relative_to(ROOT))
            self.assertEqual(
                sha256(source.read_bytes()).hexdigest(), value["sha256"], name
            )
            self.assertEqual(json.loads(source.read_bytes()), value["data"], name)


if __name__ == "__main__":
    unittest.main()
