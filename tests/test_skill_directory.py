"""Check exactly the directory that an agent installs, without building a package."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/easy-github"
EN = SKILL / "SKILL.md"
ZH = SKILL / "references/zh-CN/skill.md"
UI = SKILL / "agents/openai.yaml"


class SkillDirectoryTests(unittest.TestCase):
    def test_installation_contents(self):
        files = {EN, ZH, UI, SKILL / "LICENSE"}
        directories = {UI.parent, ZH.parent, ZH.parent.parent}
        self.assertEqual(SKILL.resolve(), SKILL)
        self.assertEqual(set(SKILL.rglob("*")), files | directories)
        for path in sorted(files | directories):
            self.assertFalse(path.is_symlink(), path)
            self.assertTrue(path.is_file() if path in files else path.is_dir(), path)
        self.assertEqual((SKILL / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_entrypoint_and_display_metadata(self):
        header, metadata, _ = EN.read_text(encoding="utf-8").split("---\n", 2)
        self.assertEqual(header, "")
        self.assertRegex(metadata, r"(?m)^name: easy-github$")
        self.assertRegex(metadata, r"(?m)^license: MIT$")
        self.assertRegex(metadata, r"(?m)^description: \S")
        ui = UI.read_text(encoding="utf-8")
        self.assertRegex(ui, r"(?m)^interface:$")
        for key in ("display_name", "short_description"):
            self.assertRegex(ui, rf'(?m)^  {key}: "[^"\n]+"$')
        self.assertRegex(ui, r'(?m)^  default_prompt: ".*\$easy-github\b.*"$')

    def test_recovery_links_use_the_same_archive(self):
        archive = "https://github.com/ai-shifu/easy-github/blob/5150104e27c2ac9c694fe4ed3aff57e67e9d7ef2"
        for guide, locale in ((EN, ""), (ZH, "zh-CN/")):
            targets = re.findall(r"\[[^\]]*\]\(([^)]*)\)", guide.read_text(encoding="utf-8"))
            for name in ("local", "workflow", "github"):
                self.assertIn(f"{archive}/skills/easy-github/references/{locale}{name}.md", targets)

    def test_local_links_and_language_switches(self):
        for guide, other in ((EN, ZH), (ZH, EN)):
            targets = re.findall(r"\[[^\]]*\]\(([^)]*)\)", guide.read_text(encoding="utf-8"))
            links = set()
            for target in targets:
                if target.startswith(("https://", "#")):
                    continue
                path = Path(target.split("#", 1)[0])
                self.assertFalse(path.is_absolute(), target)
                linked = (guide.parent / path).resolve()
                self.assertIn(SKILL, linked.parents, (guide, target))
                self.assertTrue(linked.is_file(), (guide, target))
                links.add(linked)
            self.assertIn(other, links, guide)
