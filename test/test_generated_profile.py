"""Lint the checked-in profile against the offline renderer, without rewriting it."""
from itertools import zip_longest
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class GeneratedProfileTests(unittest.TestCase):
    def test_profile_matches_local_snapshots(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            # Render with the real entry point so asset hashes use the generator's
            # LF output even when Git checks out the original SVGs with CRLF.
            for pattern in ('README.md', 'scripts/*.py', 'data/*.json', 'assets/**/*.svg'):
                for source in ROOT.glob(pattern):
                    dest = work / source.relative_to(ROOT)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, dest)
            subprocess.run([sys.executable, '-B', 'scripts/update_profile.py'], cwd=work, check=True)

            assets = list((work / 'assets').rglob('*.svg'))
            self.assertTrue(assets, 'No profile SVGs found after rendering')
            for output in [work / 'README.md', work / 'data/github-profile.json', *assets]:
                path = output.relative_to(work)
                with self.subTest(path=str(path)):
                    current = ROOT / path
                    fix = 'run python scripts/update_profile.py and review the generated changes'
                    self.assertTrue(current.is_file(), f'{path} missing: {fix}')
                    actual = current.read_text(encoding='utf-8').splitlines(keepends=True)
                    expected = output.read_text(encoding='utf-8').splitlines(keepends=True)
                    for line, (before, after) in enumerate(zip_longest(actual, expected), 1):
                        if before != after:
                            self.fail(f'{path}:{line} differs from the local snapshots: {fix}')
