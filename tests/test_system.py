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


def test_advanced_algorithm():
    """测试高级算法模块"""
    print("\n🤖 测试深度学习模块...")
    try:
        from sklearn_vectorization import SklearnVectorizer
        print("  ✅ sklearn TF-IDF向量化器")
    except Exception as e:
        print(f"  ❌ sklearn向量化器错误: {e}")
        return False

    try:
        from word2vec_model import Word2VecModel
        print("  ✅ Word2Vec词向量模型")
    except Exception as e:
        print(f"  ❌ Word2Vec模型错误: {e}")
        return False

    try:
        from text_classifier import TextClassifier
        print("  ✅ 文本分类器")
    except Exception as e:
        print(f"  ❌ 文本分类器错误: {e}")
        return False

    try:
        from textcnn_model import TextCNNClassifier
        print("  ✅ TextCNN深度模型")
    except Exception as e:
        print(f"  ❌ TextCNN模型错误: {e}")
        return False

    try:
        from advanced_matching import AdvancedQuestionMatcher
        print("  ✅ 高级融合匹配器")
        return True
    except Exception as e:
        print(f"  ❌ 高级匹配器错误: {e}")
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


def test_sklearn_tfidf():
    """测试sklearn TF-IDF"""
    print("\n📊 测试sklearn TF-IDF...")
    try:
        from sklearn_vectorization import SklearnVectorizer
        vectorizer = SklearnVectorizer()
        corpus = ["如何申请奖学金", "宿舍门禁时间", "选课系统使用方法"]
        vectorizer.fit(corpus)
        scores = vectorizer.get_similarity_scores("怎么申请奖学金")
        print(f"  ✅ TF-IDF训练完成，相似度分数: {[round(s, 4) for s in scores]}")
        return True
    except Exception as e:
        print(f"  ❌ sklearn TF-IDF错误: {e}")
        return False


def test_word2vec():
    """测试Word2Vec模型"""
    print("\n🧠 测试Word2Vec模型...")
    try:
        from word2vec_model import Word2VecModel
        model = Word2VecModel(vector_size=50)
        corpus = ["如何申请奖学金", "奖学金申请流程", "宿舍门禁时间", "选课系统使用方法"]
        model.fit(corpus)
        scores = model.get_similarity_scores("怎么申请奖学金")
        print(f"  ✅ Word2Vec训练完成，相似度分数: {[round(s, 4) for s in scores]}")
        return True
    except Exception as e:
        print(f"  ❌ Word2Vec错误: {e}")
        return False


def test_textcnn():
    """测试TextCNN模型"""
    print("\n🔥 测试TextCNN模型...")
    try:
        from textcnn_model import TextCNNClassifier
        model = TextCNNClassifier(vocab_size=1000, embed_dim=32, max_len=20)
        corpus = ["如何申请奖学金", "奖学金申请流程", "宿舍门禁时间", "选课系统使用方法"]
        labels = ["奖学金", "奖学金", "宿舍", "选课"]
        model.fit(corpus, labels, epochs=5)
        category, confidence = model.predict("怎么申请奖学金")
        print(f"  ✅ TextCNN训练完成，预测: {category}, 置信度: {confidence:.4f}")
        return True
    except Exception as e:
        print(f"  ❌ TextCNN错误: {e}")
        return False


def main():
    """主测试函数"""
    print("=" * 60)
    print("  校园FAQ智能问答系统 - 测试")
    print("=" * 60)

    tests = [
        test_database,
        test_algorithm,
        test_advanced_algorithm,
        test_preprocessing,
        test_sklearn_tfidf,
        test_word2vec,
        test_textcnn,
    ]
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