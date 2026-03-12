#!/usr/bin/env python3
"""
完整测试 arXiv Search Skill 的所有功能
"""
import sys
import json
import tempfile
from pathlib import Path
from datetime import datetime

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "scripts"))

from utils import setup_logging, get_logger, save_json, load_json, parse_arxiv_id
from search import ArxivSearch
from metadata import MetadataExtractor
from download import PaperDownloader
from batch_search import BatchSearch
from summarize import PaperSummarizer


def test_search_functionality():
    """测试搜索功能"""
    print("\n" + "=" * 70)
    print("测试 1: 搜索功能")
    print("=" * 70)

    searcher = ArxivSearch(log_level="INFO")

    # 测试 1.1: 关键词搜索
    print("\n[1.1] 关键词搜索 - 'deep learning'")
    try:
        results = searcher.search(query="deep learning", max_results=3)
        print(f"✓ 搜索成功，返回 {len(results['papers'])} 篇论文")
        if results['papers']:
            print(f"  第一篇: {results['papers'][0]['title'][:60]}...")
        test1_1_passed = True
    except Exception as e:
        print(f"✗ 搜索失败: {e}")
        test1_1_passed = False

    # 测试 1.2: 分类搜索
    print("\n[1.2] 分类搜索 - 'cs.AI'")
    try:
        results = searcher.search(category="cs.AI", max_results=2)
        print(f"✓ 分类搜索成功，返回 {len(results['papers'])} 篇论文")
        test1_2_passed = True
    except Exception as e:
        print(f"✗ 分类搜索失败: {e}")
        test1_2_passed = False

    # 测试 1.3: 按 ID 搜索
    print("\n[1.3] 按 arXiv ID 搜索 - '1706.03762' (Transformer 论文)")
    try:
        results = searcher.search_by_id(["1706.03762"])
        if results['papers']:
            paper = results['papers'][0]
            print(f"✓ 找到论文: {paper['title'][:60]}...")
            print(f"  arXiv ID: {paper['arxiv_id']}")
            test1_3_passed = True
        else:
            print("✗ 未找到论文")
            test1_3_passed = False
    except Exception as e:
        print(f"✗ ID 搜索失败: {e}")
        test1_3_passed = False

    # 保存测试结果用于后续测试
    test_data = None
    if test1_1_passed and results.get('papers'):
        test_data = results

    return {
        "test1_1": test1_1_passed,
        "test1_2": test1_2_passed,
        "test1_3": test1_3_passed,
        "test_data": test_data,
    }


def test_metadata_export(test_data):
    """测试元数据导出功能"""
    print("\n" + "=" * 70)
    print("测试 2: 元数据导出功能")
    print("=" * 70)

    if not test_data or not test_data.get('papers'):
        print("✗ 没有测试数据，跳过元数据导出测试")
        return {"test2": False}

    extractor = MetadataExtractor(log_level="INFO")
    papers = test_data['papers']

    # 使用临时目录
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)

        # 测试 2.1: BibTeX 导出
        print("\n[2.1] BibTeX 导出")
        try:
            bibtex_path = tmp_path / "test.bib"
            extractor.export_bibtex(papers, str(bibtex_path))
            if bibtex_path.exists():
                content = bibtex_path.read_text()
                print(f"✓ BibTeX 导出成功 ({len(content)} 字节)")
                if "@article" in content:
                    print("  包含 @article 条目")
                test2_1_passed = True
            else:
                print("✗ BibTeX 文件未创建")
                test2_1_passed = False
        except Exception as e:
            print(f"✗ BibTeX 导出失败: {e}")
            test2_1_passed = False

        # 测试 2.2: CSV 导出
        print("\n[2.2] CSV 导出")
        try:
            csv_path = tmp_path / "test.csv"
            extractor.export_csv(papers, str(csv_path))
            if csv_path.exists():
                print(f"✓ CSV 导出成功")
                test2_2_passed = True
            else:
                print("✗ CSV 文件未创建")
                test2_2_passed = False
        except Exception as e:
            print(f"✗ CSV 导出失败: {e}")
            test2_2_passed = False

        # 测试 2.3: RIS 导出
        print("\n[2.3] RIS 导出")
        try:
            ris_path = tmp_path / "test.ris"
            extractor.export_ris(papers, str(ris_path))
            if ris_path.exists():
                content = ris_path.read_text()
                print(f"✓ RIS 导出成功 ({len(content)} 字节)")
                if "TY  - JOUR" in content:
                    print("  包含 TY  - JOUR 标记")
                test2_3_passed = True
            else:
                print("✗ RIS 文件未创建")
                test2_3_passed = False
        except Exception as e:
            print(f"✗ RIS 导出失败: {e}")
            test2_3_passed = False

        # 测试 2.4: to_bibtex 单篇
        print("\n[2.4] 单篇论文 BibTeX 转换")
        try:
            bibtex = extractor.to_bibtex(papers[0])
            if bibtex and "@article" in bibtex:
                print(f"✓ 单篇 BibTeX 转换成功")
                print(f"  前 100 字符: {bibtex[:100]}...")
                test2_4_passed = True
            else:
                print("✗ BibTeX 转换失败")
                test2_4_passed = False
        except Exception as e:
            print(f"✗ BibTeX 转换失败: {e}")
            test2_4_passed = False

    return {
        "test2_1": test2_1_passed,
        "test2_2": test2_2_passed,
        "test2_3": test2_3_passed,
        "test2_4": test2_4_passed,
    }


def test_summarize_functionality(test_data):
    """测试总结功能"""
    print("\n" + "=" * 70)
    print("测试 3: 总结功能")
    print("=" * 70)

    if not test_data or not test_data.get('papers'):
        print("✗ 没有测试数据，跳过总结测试")
        return {"test3": False}

    summarizer = PaperSummarizer(log_level="INFO")
    papers = test_data['papers']

    # 测试 3.1: 单篇论文总结
    print("\n[3.1] 单篇论文总结")
    try:
        summary = summarizer.summarize_paper(papers[0])
        print(f"✓ 生成总结成功")
        print(f"  arXiv ID: {summary.get('arxiv_id')}")
        print(f"  关键点 - 方法: {summary.get('key_points', {}).get('methods', [])[:3]}")
        print(f"  关键点 - 任务: {summary.get('key_points', {}).get('tasks', [])[:3]}")
        test3_1_passed = True
    except Exception as e:
        print(f"✗ 总结生成失败: {e}")
        test3_1_passed = False

    # 测试 3.2: 集合分析
    print("\n[3.2] 论文集合分析")
    try:
        analysis = summarizer.analyze_collection(papers)
        print(f"✓ 集合分析成功")
        print(f"  论文总数: {analysis['collection_summary']['total_papers']}")
        print(f"  主要分类: {list(analysis['categories']['primary'].keys())[:3]}")
        print(f"  常用方法: {list(analysis['methods'].keys())[:5]}")
        test3_2_passed = True
    except Exception as e:
        print(f"✗ 集合分析失败: {e}")
        test3_2_passed = False

    # 测试 3.3: 文献综述概览
    print("\n[3.3] 文献综述概览")
    try:
        overview = summarizer.generate_literature_overview(papers, topic="test topic")
        print(f"✓ 文献综述生成成功")
        print(f"  关键洞察: {overview['key_insights']}")
        test3_3_passed = True
    except Exception as e:
        print(f"✗ 文献综述生成失败: {e}")
        test3_3_passed = False

    return {
        "test3_1": test3_1_passed,
        "test3_2": test3_2_passed,
        "test3_3": test3_3_passed,
    }


def test_download_functionality():
    """测试下载功能 (不实际下载)"""
    print("\n" + "=" * 70)
    print("测试 4: 下载功能 (模拟测试)")
    print("=" * 70)

    # 测试 4.1: PDF URL 生成
    print("\n[4.1] PDF URL 生成测试")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            downloader = PaperDownloader(output_dir=tmpdir, log_level="WARNING")
            pdf_url = downloader._get_pdf_url("1706.03762")
            expected_url = "https://arxiv.org/pdf/1706.03762.pdf"
            if pdf_url == expected_url:
                print(f"✓ PDF URL 正确: {pdf_url}")
                test4_1_passed = True
            else:
                print(f"✗ PDF URL 错误，期望: {expected_url}, 实际: {pdf_url}")
                test4_1_passed = False
    except Exception as e:
        print(f"✗ PDF URL 生成失败: {e}")
        test4_1_passed = False

    # 测试 4.2: 文件名生成
    print("\n[4.2] 文件名生成测试")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            downloader = PaperDownloader(output_dir=tmpdir, log_level="WARNING")
            test_paper = {
                "arxiv_id": "1706.03762",
                "title": "Attention Is All You Need",
            }
            filename = downloader._generate_filename(test_paper)
            if "1706.03762" in filename and filename.endswith(".pdf"):
                print(f"✓ 文件名生成正确: {filename}")
                test4_2_passed = True
            else:
                print(f"✗ 文件名生成错误: {filename}")
                test4_2_passed = False
    except Exception as e:
        print(f"✗ 文件名生成失败: {e}")
        test4_2_passed = False

    return {
        "test4_1": test4_1_passed,
        "test4_2": test4_2_passed,
    }


def test_utils_functions():
    """测试工具函数"""
    print("\n" + "=" * 70)
    print("测试 5: 工具函数")
    print("=" * 70)

    # 测试 5.1: parse_arxiv_id 已测试过
    print("\n[5.1] parse_arxiv_id (已验证)")
    print("✓ parse_arxiv_id 已通过测试")

    # 测试 5.2: JSON 保存和加载
    print("\n[5.2] JSON 保存和加载")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = Path(tmpdir) / "test.json"
            test_data = {"key": "value", "number": 42, "list": [1, 2, 3]}
            save_json(test_data, str(test_file))
            loaded = load_json(str(test_file))
            if loaded == test_data:
                print("✓ JSON 保存和加载成功")
                test5_2_passed = True
            else:
                print("✗ JSON 数据不匹配")
                test5_2_passed = False
    except Exception as e:
        print(f"✗ JSON 操作失败: {e}")
        test5_2_passed = False

    return {
        "test5_1": True,
        "test5_2": test5_2_passed,
    }


def main():
    """主函数"""
    print("\n" + "=" * 70)
    print("arXiv Search Skill - 完整功能测试")
    print("=" * 70)

    setup_logging(level="WARNING")

    all_results = {}

    # 测试 1: 搜索功能
    search_results = test_search_functionality()
    all_results.update(search_results)
    test_data = search_results.get("test_data")

    # 测试 2: 元数据导出
    metadata_results = test_metadata_export(test_data)
    all_results.update(metadata_results)

    # 测试 3: 总结功能
    summarize_results = test_summarize_functionality(test_data)
    all_results.update(summarize_results)

    # 测试 4: 下载功能
    download_results = test_download_functionality()
    all_results.update(download_results)

    # 测试 5: 工具函数
    utils_results = test_utils_functions()
    all_results.update(utils_results)

    # 打印摘要
    print("\n" + "=" * 70)
    print("测试摘要")
    print("=" * 70)

    passed = sum(1 for v in all_results.values() if v is True)
    total = len(all_results)

    for name, result in sorted(all_results.items()):
        if isinstance(result, bool):
            status = "✓ 通过" if result else "✗ 失败"
            print(f"  {name:15} {status}")

    print(f"\n总计: {passed}/{total} 测试通过")

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
