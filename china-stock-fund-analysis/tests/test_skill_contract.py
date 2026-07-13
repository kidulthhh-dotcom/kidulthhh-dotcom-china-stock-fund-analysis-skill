from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_skill_frontmatter_and_progressive_references():
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")

    assert text.startswith("---\nname: china-stock-fund-analysis\n")
    assert "references/量化研究方法论.md" in text
    assert "references/数据源注册表.md" in text
    assert "references/投资小白解释层.md" in text
    assert "references/金融知识卡片模型.md" in text


def test_required_reference_files_exist():
    for name in [
        "数据源注册表.md",
        "量化研究方法论.md",
        "投资小白解释层.md",
        "金融知识卡片模型.md",
    ]:
        assert (ROOT / "references" / name).is_file()
