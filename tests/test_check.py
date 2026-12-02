import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "mcp-release-notes" / "scripts" / "check.py"
spec = importlib.util.spec_from_file_location("notes", SCRIPT)
notes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notes)

START = "# Changelog\n\n## Unreleased\n"
ONE = "[#12](https://github.com/example/server/pull/12)"
TWO = "[#13](https://github.com/example/server/pull/13)"
VALID = f"### Fixed\n\n- Retry a failed read. ({ONE}, {TWO})\n"
HISTORY = "## v1.0.0\n\n### Old format\n\n- Original release.\n"


class ReleaseNotesTest(unittest.TestCase):
    def test_unreleased_needs_no_network_and_preserves_historical_formats(self):
        self.assertEqual(notes.check(START + VALID + HISTORY, notes.sections(HISTORY)), ["Unreleased"])
        self.assertEqual(notes.check(START + HISTORY), ["Unreleased"])

    def test_pending_entry_requires_pr_at_end(self):
        for entry in ["Fix it.", "[#12](https://github.com/example/server/issues/12)",
                      ONE, f"Fix it. {ONE} then read the docs.", f"Fix it. {ONE.replace('#12]', '#9]')}"]:
            with self.subTest(entry=entry), self.assertRaisesRegex(notes.NotesError, "CHANGELOG.md:"):
                notes.check(f"{START}### Fixed\n- {entry}")

    def test_release_cut_checks_each_unique_merged_pr(self):
        seen = []
        new = "## v1.1.0\n\n**Upgrade note.** Restart the process.\n\n" + VALID + f"- Another fix. {ONE}\n"
        result = notes.check(START + new + HISTORY, notes.sections(START + VALID + HISTORY),
                             release="v1.1.0", merged=lambda *ref: seen.append(ref) or True)
        self.assertEqual(result, ["Unreleased", "v1.1.0"])
        self.assertEqual(seen, [("example/server", "12"), ("example/server", "13")])

    def test_explicit_release_checks_previously_prepared_version(self):
        document = START + "## v1.1.0\n" + VALID + HISTORY
        with self.assertRaisesRegex(notes.NotesError, "must be merged"):
            notes.check(document, notes.sections(document), "v1.1.0", lambda *ref: False)
        def offline(*ref):
            raise notes.NotesError("network unavailable")
        with self.assertRaisesRegex(notes.NotesError, "could not verify.*network unavailable"):
            notes.check(document, release="v1.1.0", merged=offline)

    def test_prerelease_and_build_tags_keep_the_exact_identity(self):
        for version in ["v0.2.0-rc.1", "v1.0.0-beta.0+build.001", "v1.0.0+git.123"]:
            with self.subTest(version=version):
                doc = START + f"## {version}\n" + VALID
                self.assertEqual(notes.check(doc, release=version, merged=lambda *ref: True),
                                 ["Unreleased", version])
        for version in ["v01.0.0", "v1.0.0-rc.01", "v1.0.0-beta..1", "v1.0.0+"]:
            with self.subTest(version=version), self.assertRaises(notes.NotesError):
                notes.check(START + f"## {version}\n" + VALID, release=version)

    def test_heading_and_category_diagnostics(self):
        for doc in [HISTORY, START + START, START + "### Fixed\n", START + "### Tooling\n- Hi",
                    START + f"- Text. {ONE}", START + f"### Added\n- A. {ONE}\n### Added\n- B. {ONE}",
                    START + f"### Fixed\n- Main. {ONE}\n  - nested"]:
            with self.subTest(doc=doc), self.assertRaises(notes.NotesError):
                notes.check(doc)
        for version in ["v1.1.0", "1.0.0"]:
            with self.subTest(version=version), self.assertRaises(notes.NotesError):
                notes.check(START, release=version)
        with self.assertRaisesRegex(notes.NotesError, "write the heading exactly"):
            notes.check(START + "##   v2.0.0\n" + VALID, prior={})
        with self.assertRaisesRegex(notes.NotesError, "at least one"):
            notes.check(START + "## v2.0.0\n\nRelease summary.\n", release="v2.0.0")

    def test_wrapped_bullet_and_old_markdown_example(self):
        doc = START + f"### Changed\n- Expose accessible\n  settings. {ONE}\n\n" + HISTORY
        doc += "\n~~~md\n## Unreleased\n~~~\n"
        self.assertEqual(notes.check(doc), ["Unreleased"])

    def test_cli_compares_real_git_history_and_rejects_missing_base(self):
        with tempfile.TemporaryDirectory() as temp:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                *args], cwd=temp, check=True, capture_output=True)
            def cli(base):
                return subprocess.run([sys.executable, str(SCRIPT), "--base", base],
                                      cwd=temp, capture_output=True, text=True)
            git("init")
            git("commit", "--allow-empty", "-m", "Initial commit")
            file = Path(temp, "CHANGELOG.md")
            file.write_text(START + VALID)
            self.assertEqual(cli("HEAD").returncode, 0)
            file.write_text(START + HISTORY)
            git("add", "CHANGELOG.md")
            git("commit", "-m", "Old release")
            file.write_text(START + VALID + HISTORY)
            self.assertEqual(cli("HEAD").returncode, 0)
            self.assertNotEqual(cli("absent").returncode, 0)
            file.write_text(START + "## 2.0.0\n" + HISTORY)
            self.assertNotEqual(cli("HEAD").returncode, 0)


if __name__ == "__main__":
    unittest.main()
