"""Every skill and agent is well formed, installs and uninstalls cleanly, and
nothing personal (local paths, email addresses, phone numbers) leaks into them."""
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import install  # noqa: E402

FILES = sorted((REPO / "skills").glob("*/SKILL.md")) + sorted((REPO / "agents").glob("*.md"))


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path.name}: no frontmatter"
    return dict(line.split(": ", 1) for line in m.group(1).splitlines())


@pytest.mark.parametrize("path", FILES, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_frontmatter_names_and_describes(path):
    fm = frontmatter(path)
    expected = path.parent.name if path.name == "SKILL.md" else path.stem
    assert fm["name"] == expected
    assert 40 <= len(fm["description"]) <= 1024


def test_every_agent_the_panel_names_exists():
    panel = (REPO / "skills" / "resume-panel" / "SKILL.md").read_text(encoding="utf-8")
    named = set(re.findall(r"^\| (resume-[a-z-]+) \|", panel, re.M))
    assert named == {p.stem for p in (REPO / "agents").glob("*.md")}


PERSONAL = [
    (r"[A-Za-z]:[\\/]+Users[\\/]", "a Windows user path"),
    (r"/(home|Users)/[a-z]", "a home-directory path"),
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "an email address"),
    (r"\+?\d[\d ()-]{8,}\d", "a phone number"),
]


@pytest.mark.parametrize("path", [p for p in REPO.rglob("*") if p.is_file() and p.suffix in {".md", ".json", ".py"}
                                  and ".git" not in p.parts and "tests" not in p.parts],
                         ids=lambda p: str(p.relative_to(REPO)))
def test_nothing_personal_leaks(path):
    text = path.read_text(encoding="utf-8")
    for pattern, what in PERSONAL:
        assert not re.search(pattern, text), f"{path.name} contains {what}"


def test_install_and_uninstall_touch_only_these_files(tmp_path):
    (tmp_path / "agents").mkdir()
    keep = tmp_path / "agents" / "someone-elses-agent.md"
    keep.write_text("x", encoding="utf-8")
    assert install.main(["--target", str(tmp_path)]) == 0           # dry run
    assert not (tmp_path / "skills").exists()
    assert install.main(["--install", "--target", str(tmp_path)]) == 0
    assert (tmp_path / "skills" / "project-audit" / "SKILL.md").exists()
    assert install.main(["--install", "--target", str(tmp_path)]) == 1  # no silent overwrite
    assert install.main(["--uninstall", "--target", str(tmp_path)]) == 0
    assert not (tmp_path / "skills" / "project-audit").exists()
    assert keep.exists()


def test_uninstall_keeps_a_file_the_user_changed(tmp_path):
    assert install.main(["--install", "--target", str(tmp_path)]) == 0
    mine = tmp_path / "skills" / "project-audit" / "SKILL.md"
    mine.write_text("my own version", encoding="utf-8")
    assert install.main(["--uninstall", "--target", str(tmp_path)]) == 1
    assert mine.read_text(encoding="utf-8") == "my own version"
    assert not list((tmp_path / "agents").glob("*.md"))              # the unchanged ones are gone
    assert install.main(["--uninstall", "--force", "--target", str(tmp_path)]) == 0
    assert not mine.exists()
