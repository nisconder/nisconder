"""Regression tests for data-driven Emergence project strips and SVG safety."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from emergence_theme import PALETTES, validate_svg
import generate_projects as proj


def project(**changes):
    value = {
        "name": "new-project",
        "description": "A project added after the profile was created.",
        "url": "https://github.com/nisconder/new-project",
        "stars": 1234,
        "forks": 56,
        "language": "Python",
        "pushedAt": "2026-11-07T20:30:00Z",
    }
    value.update(changes)
    return value


def text_nodes(source):
    return [node.text or "" for node in ET.fromstring(source).iter() if node.tag.endswith("}text")]


class ProjectStripTests(unittest.TestCase):
    def test_live_metadata_and_progressive_index_appear_in_all_variants(self):
        for mobile in (False, True):
            for theme in PALETTES:
                with self.subTest(mobile=mobile, theme=theme):
                    svg = proj.render_project(project(), theme, mobile, index=3)
                    validate_svg(svg)
                    words = " ".join(text_nodes(svg))
                    self.assertIn("new-project", words)
                    self.assertIn("Python", words)
                    self.assertIn("1,234★", words)
                    self.assertIn("56 Fork", words)
                    self.assertIn("03", words)
                    self.assertIn("更新 2026-11-08", words)
                    self.assertIn('viewBox="0 0 440 ' if mobile else 'viewBox="0 0 1000 ', svg)

    def test_asset_keys_and_path_traversal_guards(self):
        self.assertEqual(proj.asset_key(project(name="8086-step-lab")), "8086-lab")
        self.assertEqual(proj.asset_key(project(name="brand-new-tool")), "brand-new-tool")
        for name in ("../escape", ".", "..", "a/b"):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    proj.asset_key(project(name=name))

    def test_untrusted_metadata_cannot_inject_svg_elements(self):
        unsafe = 'repo <script>alert("x")</script> & href="x"'
        value = project(name='safe<&"name', description=unsafe + "\x00\ud800")
        for mobile in (False, True):
            for theme in PALETTES:
                svg = proj.render_project(value, theme, mobile, index=1)
                validate_svg(svg)
                root = ET.fromstring(svg)
                self.assertFalse(any(node.tag.endswith("}script") for node in root.iter()))
                self.assertEqual(root.find("{http://www.w3.org/2000/svg}title").text, 'safe<&"name')
                self.assertIn("&lt;script&gt;", svg)
                self.assertNotIn("\x00", svg)

    def test_long_names_and_empty_metadata_have_honest_fallbacks(self):
        long_proj = project(
            name="a-very-long-repository-name-with-more-than-a-normal-title-can-fit" * 2,
            description="计算机系统和项目记录 with-long-identifiers-and-English words " * 10,
        )
        empty_proj = project(description=None, language=None, pushedAt=None, stars=0, forks=0)
        for mobile in (False, True):
            validate_svg(proj.render_project(long_proj, "light", mobile, index=2))
            svg = proj.render_project(empty_proj, "dark", mobile, index=4)
            validate_svg(svg)
            words = " ".join(text_nodes(svg))
            self.assertIn("仓库暂无描述", words)
            self.assertIn("未标注", words)
            self.assertIn("0★", words)
            if not mobile:
                self.assertIn("暂无更新", words)

    def test_invalid_counts_raise_and_reviewed_summaries_yield_on_change(self):
        with self.assertRaises(ValueError):
            proj.render_project(project(stars=-1), "dark", False)
        with self.assertRaises(ValueError):
            proj.render_project(project(forks=True), "dark", True)
        snapshot = json.loads((proj.ROOT / "data/github-profile.json").read_text(encoding="utf-8"))
        for value in snapshot["projects"]:
            changed = dict(value, description="New capability published after redesign.")
            self.assertEqual(proj.display_copy(changed)[1], changed["description"])

    def test_contributed_strips_identify_upstream_owner_and_verified_prs(self):
        value = project(
            name="VisualLaTeX",
            fullName="Escap1ng/VisualLaTeX",
            owner="Escap1ng",
            relationship="contributor",
            contribution=dict(mergedPullRequests=4),
        )
        for mobile in (False, True):
            for theme in PALETTES:
                svg = proj.render_project(value, theme, mobile, index=1)
                validate_svg(svg)
                words = " ".join(text_nodes(svg))
                self.assertIn("VisualLaTeX", words)
                if not mobile:
                    self.assertIn("Escap1ng/VisualLaTeX", words)
                else:
                    self.assertIn("Escap1ng /", words)
                self.assertIn("贡献者 · 已核验 4 个合并 PR", words)
        self.assertEqual(proj.asset_key(value), "upstream/Escap1ng/VisualLaTeX")

    def test_main_prunes_stale_strips_when_projects_change_or_are_removed(self):
        first = project(
            name="AddedUpstream",
            fullName="Someone/AddedUpstream",
            owner="Someone",
            relationship="contributor",
            contribution=dict(mergedPullRequests=2),
        )
        second = project(name="fresh-owned", stars=99, forks=1)
        with tempfile.TemporaryDirectory() as directory:
            out_dir = Path(directory)
            proj.main({"projects": [first, second]}, out_dir=out_dir)
            self.assertTrue((out_dir / "upstream/Someone/AddedUpstream-dark.svg").exists())
            self.assertTrue((out_dir / "fresh-owned-dark.svg").exists())

            proj.main({"projects": [second]}, out_dir=out_dir)
            self.assertFalse((out_dir / "upstream/Someone/AddedUpstream-dark.svg").exists())
            self.assertFalse((out_dir / "upstream/Someone").exists())
            self.assertTrue((out_dir / "fresh-owned-dark.svg").exists())


if __name__ == "__main__":
    unittest.main()
