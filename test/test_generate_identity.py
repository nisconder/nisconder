"""Regression tests for the profile artwork and its public data sources."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from emergence_theme import load_profile_config, validate_svg
from generate_identity import (
    INKS, banner, event_date, history, main, project_pin, resolve_sections,
    symbol, weekly_totals,
)


def calendar(*values):
    return {
        "snapshotDate": "2026-12-12",
        "totalContributions": sum(values),
        "weeks": [{"contributionDays": [{"contributionCount": value}]} for value in values],
    }


def paths(svg):
    return list(ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}path"))


class IdentityDataTests(unittest.TestCase):
    def setUp(self):
        self.profile = {"user": {"login": "nisconder"}, "repositories": [], "projects": []}
        self.config = load_profile_config()

    def test_weekly_paths_and_peaks_match_on_both_sizes_and_both_themes(self):
        data = calendar(2, 0, 9, 1)
        data["weeks"][0]["contributionDays"].append({"contributionCount": 7})
        data["totalContributions"] += 7
        self.assertEqual(weekly_totals(data), [9, 0, 9, 1])
        for mobile in (False, True):
            for p in INKS.values():
                hero = banner(p, self.profile, data, self.config, mobile)
                graph = history(p, data, mobile)
                for svg in (hero, graph):
                    validate_svg(svg)
                    self.assertIn('viewBox="0 0 440 ' if mobile else 'viewBox="0 0 1000 ', svg)
                    self.assertEqual(sum(el.get("stroke") == p["peak"] for el in paths(svg)), 2)
                self.assertEqual(len(paths(graph)), 4)
                self.assertEqual(sum(el.get("stroke") == "url(#wire)" for el in paths(hero)), 2)
                self.assertIn("19 次贡献", graph)
                self.assertIn("9 次", graph)

    def test_changing_the_distribution_changes_the_drawing_even_at_the_same_total(self):
        first = calendar(5, 0, 2)
        second = calendar(0, 5, 2)
        p = INKS["dark"]
        self.assertNotEqual(banner(p, self.profile, first, self.config),
                            banner(p, self.profile, second, self.config))
        self.assertNotEqual(history(p, first), history(p, second))
        for data in (calendar(0), calendar(0, 0), calendar(*range(53))):
            validate_svg(banner(p, self.profile, data, self.config, True))
            svg = history(p, data, True)
            validate_svg(svg)
            self.assertEqual(len(paths(svg)), len(data["weeks"]))
            if not data["totalContributions"]:
                self.assertFalse(any(el.get("stroke") == p["peak"] for el in paths(svg)))

    def test_signals_follow_only_the_latest_active_week_and_newest_peak(self):
        for mobile in (False, True):
            for p in INKS.values():
                svg = banner(p, self.profile, calendar(9, 2, 9, 1, 0), self.config, mobile)
                validate_svg(svg)
                self.assertIn("prefers-reduced-motion:no-preference", svg)
                root = ET.fromstring(svg)
                peaks = [line for line in paths(svg) if line.get("stroke") == p["peak"]]
                others = [line for line in paths(svg) if line.get("stroke") == "url(#wire)"]
                signals = root.findall('.//{*}g[@aria-hidden="true"]')
                self.assertEqual(len(signals), 2)
                for role, color, week in (("peak", p["peak"], peaks[1]),
                                          ("recent", p["trace"], others[1])):
                    group = next(g for g in signals if role in g.get("class").split())
                    self.assertIn("kinetic", group.get("class").split())
                    self.assertEqual(group.get("stroke"), color)
                    self.assertEqual({path.get("d") for path in group.findall("{*}path")},
                                     {week.get("d")})
                    self.assertTrue(all(el.get("opacity") == "0" for el in group))
                self.assertNotIn("@keyframes", history(p, calendar(9, 2, 9, 1, 0), mobile))

    def test_same_week_pulses_once_and_empty_calendar_stays_static(self):
        p = INKS["dark"]
        for counts in [(4,), (2, 4, 0), (4, 4, 0)]:
            svg = banner(p, self.profile, calendar(*counts), self.config)
            self.assertEqual(svg.count('class="kinetic signal peak"'), 1)
            self.assertNotIn('class="kinetic signal recent"', svg)
        for counts in [(), (0,), (0, 0)]:
            svg = banner(p, self.profile, calendar(*counts), self.config)
            self.assertNotIn("kinetic signal", svg)
            self.assertNotIn("@keyframes", svg)

    def test_login_and_bio_override_are_safe_and_bounded(self):
        profile = {"user": {"login": "new-user", "bio": "a <b> & " + "长" * 200}}
        config = dict(self.config, useGithubBio=True)
        for p in INKS.values():
            svg = banner(p, profile, calendar(5), config, True)
            validate_svg(svg)
            self.assertIn("new-user", svg)
            self.assertIn("&lt;b&gt; &amp;", svg)
            self.assertNotIn("<b>", svg)

    def test_symbols_and_section_labels_use_push_or_verified_merge_as_appropriate(self):
        project = {"name": "sample", "language": "Rust", "pushedAt": "2026-11-11T19:00:00Z"}
        upstream = dict(project, owner="Example", fullName="Example/sample", relationship="contributor",
                        contribution={"mergedPullRequests": 2, "pullRequests": [
                            {"mergedAt": "2026-11-03T23:00:00Z"}, {"mergedAt": "2026-11-02T09:00:00Z"}]})
        self.assertEqual(event_date(project), "2026-11-12")
        self.assertEqual(event_date(upstream), "2026-11-04")
        self.assertNotEqual(project_pin(upstream), project_pin(project))
        with self.assertRaises(ValueError):
            project_pin(dict(project, name="../out"))
        self.profile["projects"] = [project, upstream]
        config = {"sections": {"owned": {"subtitle": "{date}"}, "contrib": {"subtitle": "{merged}"}}}
        sections = resolve_sections(config, self.profile)
        self.assertEqual(sections["owned"]["subtitle"], "2026-11-12")
        self.assertEqual(sections["contrib"]["subtitle"], "2")
        for p in INKS.values():
            large = symbol(p, "merge", upstream, False)
            small = symbol(p, "merge", upstream, True)
            validate_svg(large)
            validate_svg(small)
            self.assertIn("Rust", large)
            self.assertIn("2026-11-04", large)
            self.assertNotIn("2026-11-12", large)
            self.assertNotIn("Rust", small)

    def test_main_prunes_retired_and_removed_pins_without_touching_other_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            (target / "custom.svg").write_text("<svg/>")
            (target / "emergence-dark.svg").write_text("<svg/>")
            (target / "projects" / "old").mkdir(parents=True)
            (target / "projects" / "old" / "stale.svg").write_text("<svg/>")
            config = copy.deepcopy(self.config)
            config["onlineTools"] = [{"id": "new", "url": "https://example.test/tool"}]
            main(self.profile, calendar(8), config, target)
            for variant in ("dark", "light", "mobile-dark", "mobile-light"):
                for element in ("traces", "traces-still", "activity", "section-online", "pin-web-new"):
                    self.assertTrue((target / f"{element}-{variant}.svg").exists())
                still = (target / f"traces-still-{variant}.svg").read_text(encoding="utf-8")
                self.assertNotIn("@keyframes", still)
                self.assertNotIn("kinetic signal", still)
                self.assertIn("峰值为 8 次", still)
            config["onlineTools"].clear()
            main(self.profile, calendar(0), config, target)
            self.assertFalse(any(target.glob("pin-web-new*.svg")))
            self.assertFalse((target / "emergence-dark.svg").exists())
            self.assertFalse((target / "projects").exists())
            self.assertTrue((target / "custom.svg").exists())


if __name__ == "__main__":
    unittest.main()
