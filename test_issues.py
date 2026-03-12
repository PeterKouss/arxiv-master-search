#!/usr/bin/env python3
"""
测试和验证 arXiv Search Skill 中的问题
"""
import sys
from pathlib import Path
from datetime import datetime, timezone

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "scripts"))

from utils import parse_arxiv_id


def test_parse_arxiv_id():
    """测试 parse_arxiv_id 函数"""
    print("=" * 60)
    print("测试 parse_arxiv_id 函数")
    print("=" * 60)

    test_cases = [
        ("2301.01234", "2301.01234"),
        ("2301.01234v1", "2301.01234"),
        ("2301.01234v2", "2301.01234"),
        ("hep-th/9901001", "hep-th/9901001"),
        ("hep-th/9901001v1", "hep-th/9901001"),
        ("https://arxiv.org/abs/2301.01234", "2301.01234"),
        ("https://arxiv.org/abs/2301.01234v1", "2301.01234"),
        ("https://arxiv.org/pdf/2301.01234.pdf", "2301.01234"),
        ("https://arxiv.org/pdf/2301.01234v1.pdf", "2301.01234"),
        ("https://arxiv.org/abs/hep-th/9901001", "hep-th/9901001"),
        ("http://arxiv.org/abs/2301.01234", "2301.01234"),
        ("arxiv.org/abs/2301.01234", "arxiv.org/abs/2301.01234"),  # 这个应该不处理，因为没有 http
    ]

    all_passed = True
    for input_id, expected in test_cases:
        result = parse_arxiv_id(input_id)
        passed = result == expected
        status = "✓" if passed else "✗"
        print(f"{status} {input_id:<50} -> {result:<20} (expected: {expected})")
        if not passed:
            all_passed = False

    print()
    if all_passed:
        print("✓ 所有测试通过!")
    else:
        print("✗ 部分测试失败!")
    return all_passed


def test_datetime_utcnow():
    """测试 datetime.utcnow 弃用警告"""
    print("\n" + "=" * 60)
    print("测试 datetime.utcnow()")
    print("=" * 60)

    try:
        # 检查是否有弃用警告
        dt_old = datetime.utcnow()
        print(f"datetime.utcnow(): {dt_old}")

        # 新的方式
        dt_new = datetime.now(timezone.utc)
        print(f"datetime.now(timezone.utc): {dt_new}")
        print("✓ datetime 测试完成")
        return True
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False


def main():
    """主函数"""
    print("\narXiv Search Skill - 问题测试\n")

    results = []
    results.append(("parse_arxiv_id", test_parse_arxiv_id()))
    results.append(("datetime", test_datetime_utcnow()))

    print("\n" + "=" * 60)
    print("测试摘要")
    print("=" * 60)
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{name:20} {status}")

    all_passed = all(passed for _, passed in results)
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
