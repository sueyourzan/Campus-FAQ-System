"""
算法匹配层 - 向量化引擎
"""
import math
from collections import Counter
from preprocessing import TextPreprocessor


class Vectorizer:
    """TF-IDF 向量化器"""

    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.vocabulary = {}
        self.idf = {}
        self.corpus_matrix = []
        self.is_fitted = False

    def _build_vocabulary(self, tokenized_docs, max_features=5000):
        """构建词汇表"""
        term_counts = Counter()
        for tokens in tokenized_docs:
            term_counts.update(tokens)
        top_terms = term_counts.most_common(max_features)
        self.vocabulary = {term: idx for idx, (term, _) in enumerate(top_terms)}

    def _compute_tf(self, tokens):
        """计算词频"""
        counts = Counter(tokens)
        tf = {}
        for term, count in counts.items():
            tf[term] = 1.0 + math.log(count) if count > 0 else 0.0
        return tf

    def _compute_idf(self, tokenized_docs):
        """计算逆文档频率"""
        N = len(tokenized_docs)
        df = Counter()
        for tokens in tokenized_docs:
            df.update(set(tokens))

        self.idf = {}
        for term in self.vocabulary:
            self.idf[term] = math.log(1.0 + N / (1.0 + df.get(term, 0)))

    def _doc_to_vector(self, tf):
        """转为TF-IDF向量"""
        vec = [0.0] * len(self.vocabulary)
        for term, tf_val in tf.items():
            if term in self.vocabulary and term in self.idf:
                idx = self.vocabulary[term]
                vec[idx] = tf_val * self.idf[term]
        return vec

    def fit(self, corpus):
        """训练"""
        tokenized = [self.preprocessor.segment(doc) for doc in corpus]
        self._build_vocabulary(tokenized)
        self._compute_idf(tokenized)
        self.corpus_matrix = [self._doc_to_vector(self._compute_tf(tokens)) for tokens in tokenized]
        self.is_fitted = True

    def transform_one(self, text):
        """转换单条文本为向量"""
        tokens = self.preprocessor.segment(text)
        tf = self._compute_tf(tokens)
        return self._doc_to_vector(tf)