from __future__ import annotations

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlparse

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "execution-envelope": {
        "execution-envelope-format.md",
        "inheritance-and-delegation.md",
        "profiles-and-examples.md",
    },
    "surface-charter": {
        "surface-constitution-format.md",
        "reference-decomposition.md",
        "distinctiveness-and-exceptions.md",
    },
    "specimen-first": {
        "specimen-protocol.md",
        "direction-comparison-format.md",
        "system-extraction.md",
    },
    "surface-genealogy": {
        "genealogy-format.md",
        "default-debt-format.md",
        "exception-and-lineage-format.md",
    },
    "statewright": {
        "state-matrix-format.md",
        "workflow-state-protocol.md",
        "responsive-and-accessible-states.md",
    },
    "surface-witness": {
        "surface-audit-format.md",
        "convergence-tests.md",
        "evidence-and-human-verdicts.md",
    },
    "voicekeeper": {
        "voice-constitution-format.md",
        "interface-copy-inventory.md",
        "errors-states-and-naming.md",
    },
}


def repository_files(suffix: str | None = None):
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in {".git", ".venv", "__pycache__"} for part in path.parts):
            continue
        if suffix is None or path.suffix.lower() == suffix:
            yield path


class RepositoryIntegrityTests(unittest.TestCase):
    def test_all_skill_packages_are_complete_and_discoverable(self) -> None:
        for name, expected_references in SKILLS.items():
            with self.subTest(skill=name):
                directory = ROOT / "skills" / name
                self.assertTrue((directory / "SKILL.md").is_file())
                self.assertTrue((directory / "README.md").is_file())
                self.assertEqual(expected_references, {path.name for path in (directory / "references").glob("*.md")})

                text = (directory / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                _, frontmatter_text, _ = text.split("---", 2)
                frontmatter = yaml.safe_load(frontmatter_text)
                self.assertEqual({"name", "description"}, set(frontmatter))
                self.assertEqual(name, frontmatter["name"])
                self.assertGreater(len(frontmatter["description"]), 80)

                agent_metadata = yaml.safe_load((directory / "agents" / "openai.yaml").read_text(encoding="utf-8"))
                interface = agent_metadata["interface"]
                self.assertIn(f"${name}", interface["default_prompt"])
                self.assertGreaterEqual(len(interface["short_description"]), 25)
                self.assertLessEqual(len(interface["short_description"]), 64)

    def test_all_relative_markdown_links_resolve(self) -> None:
        failures: list[str] = []
        pattern = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
        for path in repository_files(".md"):
            text = path.read_text(encoding="utf-8")
            for raw in pattern.findall(text):
                destination = raw.strip().split(maxsplit=1)[0].strip("<>")
                parsed = urlparse(destination)
                if parsed.scheme or destination.startswith("#"):
                    continue
                relative = unquote(destination.split("#", 1)[0])
                if not relative:
                    continue
                resolved = (path.parent / relative).resolve()
                if not resolved.exists():
                    failures.append(f"{path.relative_to(ROOT)} -> {destination}")
        self.assertEqual([], failures)

    def test_public_files_contain_no_local_paths_or_placeholders(self) -> None:
        forbidden = {
            "/" + "Users" + "/": "local macOS path",
            "rainbow" + "sparkle": "local username",
            "CONTACT@" + "EXAMPLE.COM": "placeholder email",
            "TO" + "DO": "unfinished marker",
            "FIX" + "ME": "unfinished marker",
        }
        failures: list[str] = []
        for path in repository_files():
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for token, label in forbidden.items():
                if token in text:
                    failures.append(f"{path.relative_to(ROOT)}: {label} {token!r}")
        self.assertEqual([], failures)

    def test_shipped_examples_leave_operator_status_pending(self) -> None:
        forbidden_statuses = {"operator_decided", "operator_confirmed", "approved", "selected"}

        def walk(value, path: str):
            if isinstance(value, dict):
                if value.get("status") in forbidden_statuses:
                    yield f"{path}.status={value['status']}"
                for key, child in value.items():
                    yield from walk(child, f"{path}.{key}")
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    yield from walk(child, f"{path}[{index}]")

        failures: list[str] = []
        for path in (ROOT / "examples").rglob("*.yaml"):
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            failures.extend(f"{path.relative_to(ROOT)}:{location}" for location in walk(data, "$"))
        self.assertEqual([], failures)


if __name__ == "__main__":
    unittest.main()
