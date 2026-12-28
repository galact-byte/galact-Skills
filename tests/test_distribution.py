"""验证可分发 Skill 的本地依赖，不联网、不执行目标测试。"""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def distribution_errors(root: Path) -> list[str]:
    errors = []
    for skill in sorted(root.glob("*/SKILL.md")):
        for nested in skill.parent.glob("**/SKILL.md"):
            if nested != skill:
                errors.append(f"{nested.relative_to(root).as_posix()}: 嵌套 Skill 入口")
    for doc in sorted(root.rglob("*.md")):
        text = doc.read_text(encoding="utf-8")
        errors.extend(f"{doc.relative_to(root).as_posix()}: {error}"
                      for error in private_metadata_errors(text))
        for dependency in re.findall(r"_knowledge/[\w.-]+|rules/[\w.-]+\.md|config\.local\.txt", text):
            errors.append(f"{doc.relative_to(root).as_posix()}: 依赖宿主私有文件 {dependency}")
        visible = re.sub(r"```.*?```", "", text, flags=re.S)
        visible = re.sub(r"`[^`\n]*`", "", visible)
        for target in re.findall(r"\[[^\]\n]*\]\(([^)\s]+)(?:\s+[^)]*)?\)", visible):
            if re.match(r"[a-zA-Z][\w+.-]*:", target) or target.startswith("#"):
                continue
            local = target.split("#", 1)[0]
            if local and not (doc.parent / local).exists():
                errors.append(f"{doc.relative_to(root).as_posix()}: 本地链接不存在 {local}")
    return errors


def private_metadata_errors(text: str) -> list[str]:
    patterns = {
        "个人机器路径": r"(?i)(?<![\w:])[a-z]:(?:/+|\\+)(?:Users|Tools|Software|work|DevData|tmp)(?:/+|\\+)",
        "个人主目录": r"(?<![\w/:])/(?:Users|home)/(?!user/|example/|vsphere-ui/)[A-Za-z0-9_.-]+/",
        "Git Bash 机器路径": r"(?i)(?<![\w/])/[c-z]/(?:work|Tools|Software|Users)/",
        "私有来源元数据": ("来源："
                     r"[^\n]*提交 `[^`]+`[^\n]*\.agents/skills/"),
        "内部验证记录引用": r"docs/verification/[\w.-]+\.md",
    }
    return [label for label, pattern in patterns.items() if re.search(pattern, text)]


class DistributionTests(unittest.TestCase):
    def test_portable_skill_tree(self):
        self.assertEqual(distribution_errors(SKILLS), [])

    def test_public_tree_has_no_private_metadata(self):
        tracked = subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT
        ).decode("utf-8").split("\0")
        errors = []
        for name in filter(None, tracked):
            if name.startswith((".trellis/tasks/", ".trellis/workspace/")):
                errors.append(f"{name}: 内部任务或会话记录不应分发")
                continue
            path = ROOT / name
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            errors.extend(f"{name}: {error}" for error in private_metadata_errors(text))
        self.assertFalse(errors, "\n".join(errors))

    def test_expected_hunt_entries(self):
        for name in ("hunt-subdomain-takeover", "hunt-source-exposure", "hunt-jndi",
                     "hunt-graphql", "hunt-websocket"):
            with self.subTest(skill=name):
                entry = SKILLS / name / "SKILL.md"
                self.assertTrue(entry.is_file(), f"缺少 {entry}")
                self.assertTrue((entry.parent / "reference.md").is_file())


class DistributionFixtureTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / "example"
        self.skill.mkdir()

    def write(self, name: str, text: str):
        path = self.skill / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_existing_relative_link_and_external_url_are_allowed(self):
        self.write("SKILL.md", "[参考](reference.md#details) [官方](https://example.com/guide)")
        self.write("reference.md", "# details")
        self.assertEqual(distribution_errors(self.root), [])

    def test_missing_local_reference_is_rejected(self):
        self.write("SKILL.md", "[参考](missing.md)")
        self.assertEqual(distribution_errors(self.root), ["example/SKILL.md: 本地链接不存在 missing.md"])

    def test_link_like_text_in_code_is_ignored(self):
        self.write("SKILL.md", "匹配 `[a-z]{2}-[a-z]+-[0-9]:[0-9a-f-]{36}` 模式。\n\n```\n[示例](../../docs/missing.md)\n```\n")
        self.assertEqual(distribution_errors(self.root), [])

    def test_private_dependencies_are_rejected(self):
        for dependency in ("_knowledge/test.md", "rules/contract.md", "config.local.txt"):
            with self.subTest(dependency=dependency):
                self.write("SKILL.md", f"读取 `{dependency}`")
                self.assertEqual(distribution_errors(self.root), [
                    f"example/SKILL.md: 依赖宿主私有文件 {dependency}"
                ])

    def test_private_metadata_is_rejected_in_prose_and_code(self):
        drive = "C:" + "/" + "Users/local-user/project"
        for text in (drive, f"```\n{drive}\n```", drive.replace("/", "\\"),
                     "/" + "home/local-user/project",
                     "来源：" +
                     "内部副本，提交 `abcdef`，原文件 `.agents/skills/example/SKILL.md`。",
                     "/d/" + "work/private-project/",
                     "docs/" + "verification/private-run.md"):
            with self.subTest(text=text):
                self.assertTrue(private_metadata_errors(text))

    def test_personal_path_in_skill_is_rejected(self):
        path = "D:" + "/" + "Users/local-user/project"
        self.write("SKILL.md", f"```text\n{path}\n```")
        self.assertEqual(distribution_errors(self.root), [
            "example/SKILL.md: 个人机器路径"
        ])

    def test_public_sources_and_generic_paths_are_allowed(self):
        self.assertEqual(private_metadata_errors(
            "https://github.com/example/project/blob/abcdef/skills/example/SKILL.md\n"
            "Copyright (c) Example Authors\n"
            "C:" + "\\Windows\\win.ini\n/api/users/example/profile\n"
            "~/project/skills /home/*/.ssh /home/user/project /home/vsphere-ui/.ssh/"
        ), [])

    def test_nested_entry_is_rejected(self):
        self.write("SKILL.md", "# Entry")
        self.write("nested/SKILL.md", "# Duplicate")
        self.assertEqual(distribution_errors(self.root), ["example/nested/SKILL.md: 嵌套 Skill 入口"])


if __name__ == "__main__":
    unittest.main()
