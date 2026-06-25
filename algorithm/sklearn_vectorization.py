"""
算法匹配层 - 基于sklearn的TF-IDF向量化
"""
import os
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from preprocessing import TextPreprocessor


class SklearnVectorizer:
    """基于sklearn的TF-IDF向量化器"""

    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.vectorizer = None
        self.corpus_tfidf = None
        self.is_fitted = False
        self.model_path = os.path.join(os.path.dirname(__file__), 'sklearn_vectorizer.pkl')

    def _tokenize(self, text):
        """分词函数供sklearn使用"""
        tokens = self.preprocessor.segment(text)
        return ' '.join(tokens)

    def fit(self, corpus):
        """训练TF-IDF模型"""
        # 对语料库进行分词处理
        tokenized_corpus = [self._tokenize(doc) for doc in corpus]

        # 创建sklearn TF-IDF向量化器
        self.vectorizer = TfidfVectorizer(
            max_features=10000,      # 最大特征数
            ngram_range=(1, 2),      # 使用unigram和bigram
            min_df=1,                # 最小文档频率
            max_df=0.95,             # 最大文档频率，去除过于常见的词
            sublinear_tf=True,       # 使用对数TF
            norm='l2',               # L2归一化
        )

        # 训练并转换语料库
        self.corpus_tfidf = self.vectorizer.fit_transform(tokenized_corpus)
        self.is_fitted = True
        print(f"[SklearnVectorizer] 训练完成，词汇表大小: {len(self.vectorizer.vocabulary_)}")

    def transform_one(self, text):
        """转换单条文本为TF-IDF向量"""
        if not self.is_fitted:
            raise RuntimeError("向量化器未训练")
        tokenized = self._tokenize(text)
        return self.vectorizer.transform([tokenized])

    def get_similarity_scores(self, query):
        """计算查询与所有文档的相似度分数"""
        if not self.is_fitted:
            return []
        query_vec = self.transform_one(query)
        scores = cosine_similarity(query_vec, self.corpus_tfidf).flatten()
        return scores.tolist()

    def save(self):
        """保存模型到文件"""
        data = {
            'vectorizer': self.vectorizer,
            'corpus_tfidf': self.corpus_tfidf,
        }
        with open(self.model_path, 'wb') as f:
            pickle.dump(data, f)
        print(f"[SklearnVectorizer] 模型已保存到 {self.model_path}")

    def load(self):
        """从文件加载模型"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
            self.vectorizer = data['vectorizer']
            self.corpus_tfidf = data['corpus_tfidf']
            self.is_fitted = True
            print(f"[SklearnVectorizer] 模型已从 {self.model_path} 加载")
            return True
        return False
