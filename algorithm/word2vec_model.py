"""
算法匹配层 - Word2Vec词向量模型
用于语义相似度计算，支持同义词识别
"""
import os
import pickle
import numpy as np
from gensim.models import Word2Vec
from preprocessing import TextPreprocessor


class Word2VecModel:
    """Word2Vec词向量模型"""

    def __init__(self, vector_size=100, window=5, min_count=1, epochs=100):
        self.preprocessor = TextPreprocessor()
        self.vector_size = vector_size
        self.window = window
        self.min_count = min_count
        self.epochs = epochs
        self.model = None
        self.corpus_vectors = None
        self.is_fitted = False
        self.model_path = os.path.join(os.path.dirname(__file__), 'word2vec_model.pkl')

    def _tokenize(self, text):
        """分词"""
        return self.preprocessor.segment(text)

    def fit(self, corpus):
        """训练Word2Vec模型"""
        # 对语料库进行分词
        tokenized_corpus = [self._tokenize(doc) for doc in corpus]

        # 过滤空文档
        tokenized_corpus = [doc for doc in tokenized_corpus if len(doc) > 0]

        if len(tokenized_corpus) == 0:
            print("[Word2VecModel] 警告：没有有效的文档用于训练")
            return

        # 训练Word2Vec模型
        self.model = Word2Vec(
            sentences=tokenized_corpus,
            vector_size=self.vector_size,
            window=self.window,
            min_count=self.min_count,
            workers=4,
            epochs=self.epochs,
            sg=1,  # 使用Skip-gram
        )

        # 为每个文档计算平均词向量
        self.corpus_vectors = []
        for tokens in tokenized_corpus:
            doc_vec = self._document_vector(tokens)
            self.corpus_vectors.append(doc_vec)
        self.corpus_vectors = np.array(self.corpus_vectors)

        self.is_fitted = True
        print(f"[Word2VecModel] 训练完成，词汇表大小: {len(self.model.wv)}")

    def _document_vector(self, tokens):
        """计算文档的平均词向量"""
        vectors = []
        for token in tokens:
            if token in self.model.wv:
                vectors.append(self.model.wv[token])
        if vectors:
            return np.mean(vectors, axis=0)
        else:
            return np.zeros(self.vector_size)

    def get_document_vector(self, text):
        """获取单个文档的向量"""
        tokens = self._tokenize(text)
        return self._document_vector(tokens)

    def get_similarity_scores(self, query):
        """计算查询与所有文档的语义相似度"""
        if not self.is_fitted:
            return []

        query_vec = self.get_document_vector(query)

        # 计算余弦相似度
        if np.linalg.norm(query_vec) == 0:
            return [0.0] * len(self.corpus_vectors)

        scores = []
        for doc_vec in self.corpus_vectors:
            if np.linalg.norm(doc_vec) == 0:
                scores.append(0.0)
            else:
                similarity = np.dot(query_vec, doc_vec) / (
                    np.linalg.norm(query_vec) * np.linalg.norm(doc_vec)
                )
                scores.append(round(float(similarity), 6))
        return scores

    def find_similar_words(self, word, topn=5):
        """查找相似词（同义词扩展）"""
        if self.model and word in self.model.wv:
            return self.model.wv.most_similar(word, topn=topn)
        return []

    def save(self):
        """保存模型"""
        data = {
            'model': self.model,
            'corpus_vectors': self.corpus_vectors,
        }
        with open(self.model_path, 'wb') as f:
            pickle.dump(data, f)
        print(f"[Word2VecModel] 模型已保存到 {self.model_path}")

    def load(self):
        """加载模型"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
            self.model = data['model']
            self.corpus_vectors = data['corpus_vectors']
            self.is_fitted = True
            print(f"[Word2VecModel] 模型已从 {self.model_path} 加载")
            return True
        return False
