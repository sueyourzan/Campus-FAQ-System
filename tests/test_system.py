"""
系统测试脚本
"""
import os
import sys

# 添加项目根目录到路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'algorithm'))


def test_database():
    """测试数据库"""
    print("🔧 测试数据库...")
    db_path = os.path.join(project_root, 'data', 'campus_faq.db')
    if os.path.exists(db_path):
        print(f"  ✅ 数据库存在: {db_path}")
        return True
    else:
        print(f"  ❌ 数据库不存在: {db_path}")
        return False


def test_algorithm():
    """测试算法模块"""
    print("\n📦 测试算法模块...")
    try:
        from preprocessing import TextPreprocessor
        from vectorization import Vectorizer
        from matching import QuestionMatcher
        print("  ✅ 预处理模块")
        print("  ✅ 向量化模块")
        print("  ✅ 匹配模块")
        return True
    except Exception as e:
        print(f"  ❌ 算法模块错误: {e}")
        return False


def test_preprocessing():
    """测试预处理功能"""
    print("\n🔤 测试预处理...")
    try:
        from preprocessing import TextPreprocessor
        preprocessor = TextPreprocessor()
        result = preprocessor.segment("奖学金怎么申请？")
        print(f"  ✅ 分词结果: {result}")
        return True
    except Exception as e:
        print(f"  ❌ 预处理错误: {e}")
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("  系统测试")
    print("=" * 60)

    tests = [test_database, test_algorithm, test_preprocessing]
    results = [t() for t in tests]

    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)

    if passed == total:
        print(f"  ✅ 所有测试通过 ({passed}/{total})")
    else:
        print(f"  ⚠️ 部分测试失败 ({passed}/{total})")

    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)