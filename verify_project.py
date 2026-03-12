#!/usr/bin/env python3
"""
验证 arXiv 检索 Skill 项目结构
"""

import sys
from pathlib import Path


def verify_file_structure():
    """验证文件结构"""
    base_dir = Path(__file__).parent

    required_files = [
        "skill.md",
        "README.md",
        "requirements.txt",
        "scripts/__init__.py",
        "scripts/utils.py",
        "scripts/search.py",
        "scripts/download.py",
        "scripts/metadata.py",
        "scripts/batch_search.py",
        "scripts/summarize.py",
        "examples/example_queries.jsonl",
        "examples/ids.txt",
    ]

    print("=" * 60)
    print("arXiv 检索 Skill - 项目验证")
    print("=" * 60)
    print()

    missing_files = []
    for filepath in required_files:
        full_path = base_dir / filepath
        if full_path.exists():
            print(f"  ✓ {filepath}")
        else:
            print(f"  ✗ {filepath} (缺失)")
            missing_files.append(filepath)

    print()

    # 检查输出目录
    output_dirs = ["output/pdfs", "output/metadata", "output/summaries"]
    for dirpath in output_dirs:
        full_path = base_dir / dirpath
        if full_path.exists():
            print(f"  ✓ {dirpath}/")
        else:
            print(f"  - {dirpath}/ (需要时会自动创建)")

    print()

    # 确认 config 目录已删除
    config_dir = base_dir / "config"
    if config_dir.exists():
        print(f"  ✗ config/ 目录应该被删除")
        missing_files.append("config_dir_exists")
    else:
        print(f"  ✓ config/ 目录已移除（无配置文件模式）")

    print()
    return len(missing_files) == 0


def verify_skill_documentation():
    """验证 skill.md 文档"""
    base_dir = Path(__file__).parent
    skill_path = base_dir / "skill.md"

    if not skill_path.exists():
        print("  ✗ skill.md 缺失")
        return False

    content = skill_path.read_text(encoding="utf-8")

    required_sections = [
        "概述",
        "目录结构",
        "安装与配置",
        "核心功能",
        "命令行参数",
        "API 使用示例",
        "输出规范",
    ]

    print("\nSkill 文档检查:")
    all_found = True
    for section in required_sections:
        if section in content:
            print(f"  ✓ 包含章节: {section}")
        else:
            print(f"  ✗ 缺少章节: {section}")
            all_found = False

    # 检查是否有提到"配置文件"已移除
    if "无需配置文件" in content or "所有配置均通过命令行参数" in content:
        print(f"  ✓ 文档说明无配置文件模式")
    else:
        print(f"  - 建议在文档中强调无配置文件模式")

    return True


def print_summary():
    """打印项目摘要"""
    print("\n" + "=" * 60)
    print("项目摘要")
    print("=" * 60)
    print()
    print("本项目包含以下模块 (无需配置文件):")
    print()
    print("  1. search.py        - 论文检索（关键词、作者、分类、日期）")
    print("  2. download.py      - 论文 PDF 下载（单个/批量）")
    print("  3. metadata.py      - 元数据处理（BibTeX/CSV/RIS 导出）")
    print("  4. batch_search.py  - 批量检索（JSONL 输入）")
    print("  5. summarize.py     - 论文总结与文献综述")
    print()
    print("所有配置均通过命令行参数传入，无需配置文件！")
    print()
    print("快速开始:")
    print()
    print("  # 安装依赖")
    print("  pip install -r requirements.txt")
    print()
    print("  # 检索论文")
    print("  cd scripts")
    print("  python search.py --query \"deep learning\" --max-results 10")
    print()
    print("  # 查看帮助")
    print("  python search.py --help")
    print()
    print("详细文档请参考 skill.md")
    print()


def main():
    """主函数"""
    all_ok = True

    if not verify_file_structure():
        all_ok = False

    if not verify_skill_documentation():
        all_ok = False

    print_summary()

    if all_ok:
        print("✓ 项目验证通过！")
        return 0
    else:
        print("✗ 项目存在问题，请检查上述内容")
        return 1


if __name__ == "__main__":
    sys.exit(main())
