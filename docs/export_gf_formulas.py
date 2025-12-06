from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
SOURCE_MD = ROOT_DIR / "docs" / "舌象知识库.md"
OUTPUT_JSONC = ROOT_DIR / "docs" / "gf_formulas.jsonc"


def extract_section4_jsonc_blocks(md_path: Path) -> list[str]:
    """从舌象知识库第 4 章中提取所有 ```jsonc 代码块的内容（不含反引号）。"""
    blocks: list[str] = []
    in_section4 = False
    in_code = False
    current_lines: list[str] = []

    with md_path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.rstrip("\n")
            stripped = line.lstrip()

            # 只根据二级标题切换章：## 4. ... / ## 5. ...
            if stripped.startswith("## ") and not stripped.startswith("###"):
                # 进入 / 离开 第 4 章
                in_section4 = stripped.startswith("## 4.")
                # 不在第 4 章时，确保代码块状态关闭
                if not in_section4:
                    in_code = False
                    current_lines = []

            # 只在第 4 章内识别 jsonc 代码块
            if in_section4 and stripped.startswith("```jsonc"):
                in_code = True
                current_lines = []
                continue

            if in_code and stripped.startswith("```"):
                # 结束一个 jsonc 代码块
                in_code = False
                # 去掉首尾空行
                while current_lines and current_lines[0].strip() == "":
                    current_lines.pop(0)
                while current_lines and current_lines[-1].strip() == "":
                    current_lines.pop()
                if current_lines:
                    blocks.append("\n".join(current_lines))
                current_lines = []
                continue

            if in_code:
                current_lines.append(line)

    return blocks


def build_jsonc_array(blocks: list[str]) -> str:
    """将若干 jsonc 对象文本拼成一个顶层数组形式的 jsonc 字符串。"""
    lines: list[str] = []
    lines.append("// 自动从 docs/舌象知识库.md 第 4 章提取的膏方结构化数据\n")
    lines.append("// 每个对象字段结构参见文档第 3.1 节《字段设计建议》\n\n")
    lines.append("[\n")

    for idx, block in enumerate(blocks):
        # 缩进对象内容两格
        for bl in block.splitlines():
            lines.append(f"  {bl}\n")
        # 对象之间加逗号分隔
        if idx != len(blocks) - 1:
            lines.append(",\n")
        else:
            lines.append("\n")

    lines.append("]\n")
    return "".join(lines)


def main() -> None:
    if not SOURCE_MD.exists():
        raise SystemExit(f"源 Markdown 文件不存在: {SOURCE_MD}")

    blocks = extract_section4_jsonc_blocks(SOURCE_MD)
    if not blocks:
        raise SystemExit("未在第 4 章中找到任何 jsonc 代码块")

    jsonc_text = build_jsonc_array(blocks)
    OUTPUT_JSONC.write_text(jsonc_text, encoding="utf-8")

    print(f"导出 {len(blocks)} 个膏方条目到 {OUTPUT_JSONC}")


if __name__ == "__main__":
    main()
