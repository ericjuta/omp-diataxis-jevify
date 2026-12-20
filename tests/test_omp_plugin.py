"""Oh My Pi plugin packaging checks: manifest, skill discovery layout, and packed files."""

from __future__ import annotations

import fnmatch
import json
from pathlib import Path
import re
import subprocess
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
PACKAGE = json.loads((REPO_ROOT / "package.json").read_text(encoding="utf-8"))
SKILLS = {"omp-diataxis-jevify", "diataxis"}


def _frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "---", f"{path} must start with ---"
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


def _packed(rel: str) -> bool:
    for entry in PACKAGE["files"]:
        if any(c in entry for c in "*?["):
            if fnmatch.fnmatch(rel, entry):
                return True
        elif rel == entry or rel.startswith(entry.rstrip("/") + "/"):
            return True
    return False


class OmpPluginPackagingTests(unittest.TestCase):
    def test_manifest_marks_package_as_omp_plugin(self) -> None:
        # OMP's plugin loader treats any package.json with an `omp` (or legacy `pi`) object as a plugin.
        self.assertEqual(PACKAGE["name"], "@ericjuta/omp-diataxis-jevify")
        self.assertIsInstance(PACKAGE.get("omp"), dict)
        self.assertIn("omp-plugin", PACKAGE["keywords"])
        self.assertRegex(PACKAGE["version"], r"^\d+\.\d+\.\d+$")

    def test_skills_directory_holds_exactly_the_shipped_skills(self) -> None:
        # OMP discovers `<plugin>/skills/<dir>/SKILL.md` and requires a description.
        skills_dir = REPO_ROOT / "skills"
        found = {p.name for p in skills_dir.iterdir() if not p.name.startswith(".")}
        self.assertEqual(found, SKILLS)
        for name in SKILLS:
            fields = _frontmatter(skills_dir / name / "SKILL.md")
            self.assertEqual(fields.get("name"), name)
            self.assertTrue(fields.get("description"))

    def test_skills_are_real_directories(self) -> None:
        # Package tarballs drop symlinks, so a symlinked skill would vanish on install.
        for name in SKILLS:
            path = REPO_ROOT / "skills" / name
            self.assertFalse(path.is_symlink(), f"skills/{name} must not be a symlink")
            self.assertTrue(path.is_dir())

    def test_release_version_is_consistent(self) -> None:
        # The README install pin and the skill metadata must name the version being released.
        version = PACKAGE["version"]
        skill = (REPO_ROOT / "skills" / "omp-diataxis-jevify" / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(skill, rf"(?m)^  version: {re.escape(version)}$")
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        pins = set(re.findall(r"omp-diataxis-jevify\.git#(v[^'\s]+)", readme))
        self.assertEqual(pins, {f"v{version}"})
        install = (REPO_ROOT / "docs" / "how-to" / "install-in-omp.md").read_text(encoding="utf-8")
        install_pins = set(re.findall(r"omp-diataxis-jevify\.git#(v[^'\s]+)", install))
        self.assertEqual(install_pins, {f"v{version}"})
        changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"## [{version}]", changelog)

    def test_every_tracked_skill_and_license_file_is_packed(self) -> None:
        tracked = subprocess.run(
            ["git", "ls-files", "skills", "vendor", "licenses", "LICENSE", "README.md", "package.json"],
            cwd=REPO_ROOT, check=True, capture_output=True, text=True,
        ).stdout.split()
        missing = [rel for rel in tracked if rel != "package.json" and not _packed(rel)]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
