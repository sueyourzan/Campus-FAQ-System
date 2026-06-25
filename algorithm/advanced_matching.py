"""
算法匹配层 - 高级匹配器
融合TF-IDF、Word2Vec、TextCNN、文本分类的多维度匹配
"""
import math
import re
import jieba
import numpy as np
from difflib import SequenceMatcher
from sklearn_vectorization import SklearnVectorizer
from word2vec_model import Word2VecModel
from text_classifier import TextClassifier
from textcnn_model import TextCNNClassifier


class AdvancedQuestionMatcher:
    """高级多维度问题匹配器"""

    # 各维度权重
    WEIGHT_TFIDF = 0.25
    WEIGHT_WORD2VEC = 0.25
    WEIGHT_TEXTCNN = 0.20
    WEIGHT_KEYWORD = 0.15
    WEIGHT_EDIT = 0.10
    WEIGHT_CLASSIFIER = 0.05

    def __init__(self):
        self.tfidf_vectorizer = SklearnVectorizer()
        self.word2vec_model = Word2VecModel(vector_size=100)
        self.textcnn_model = TextCNNClassifier(vocab_size=5000, embed_dim=64, max_len=30)
        self.classifier = TextClassifier(classifier_type='svm')
        self.faq_list = []
        self.is_fitted = False

    def fit(self, faq_list):
        """
        训练所有模型
        faq_list: FAQ列表，每个元素包含question, category, keywords等字段
        """
        self.faq_list = faq_list

        if not faq_list:
            print("[AdvancedMatcher] 警告：FAQ列表为空")
            return

        questions = [faq['question'] for faq in faq_list]
        categories = [faq.get('category', '其他') for faq in faq_list]

        print("[AdvancedMatcher] 开始训练模型...")

        # 训练TF-IDF模型
        print("[AdvancedMatcher] 训练TF-IDF模型...")
        self.tfidf_vectorizer.fit(questions)

        # 训练Word2Vec模型
        print("[AdvancedMatcher] 训练Word2Vec模型...")
        self.word2vec_model.fit(questions)

        # 训练TextCNN模型（如果有足够多的数据）
        unique_categories = list(set(categories))
        if len(unique_categories) > 1 and len(faq_list) >= 10:
            print("[AdvancedMatcher] 训练TextCNN模型...")
            self.textcnn_model.fit(questions, categories, epochs=15)
        else:
            print("[AdvancedMatcher] 跳过TextCNN训练（类别数据不足）")

        # 训练文本分类器（如果有足够多的类别数据）
        if len(unique_categories) > 1 and len(faq_list) >= 10:
            print("[AdvancedMatcher] 训练文本分类器...")
            self.classifier.fit(questions, categories)
        else:
            print("[AdvancedMatcher] 跳过分类器训练（类别数据不足）")

        self.is_fitted = True
        print("[AdvancedMatcher] 所有模型训练完成")

    @staticmethod
    def extract_keywords(text):
        """提取关键词"""
        keywords = set()
        keywords.update(re.findall(r'[a-zA-Z]{2,}', text.lower()))
        words = jieba.lcut(text)
        for w in words:
            w = w.strip()
            if len(w) >= 2:
                keywords.add(w)
        return keywords

    def keyword_score(self, user_question, candidate_keywords):
        """关键词匹配得分"""
        if not candidate_keywords:
            return 0.0
        user_kw = self.extract_keywords(user_question)
        candidate_set = set(k.strip() for k in candidate_keywords.split(','))
        intersection = user_kw & candidate_set
        union = user_kw | candidate_set
        return len(intersection) / len(union) if union else 0.0

    @staticmethod
    def edit_similarity(text1, text2):
        """编辑距离相似度"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

    def classifier_score(self, user_question, faq_category):
        """分类器匹配得分"""
        if not self.classifier.is_fitted:
            return 0.0

        predicted_category, confidence = self.classifier.predict(user_question)
        if predicted_category == faq_category:
            return confidence
        return 0.0

    def textcnn_score(self, user_question, faq_category):
        """TextCNN匹配得分"""
        if not self.textcnn_model.is_fitted:
            return 0.0

        predicted_category, confidence = self.textcnn_model.predict(user_question)
        if predicted_category == faq_category:
            return confidence
        return 0.0

    def match(self, user_question, top_k=3):
        """多维度融合匹配"""
        if not self.faq_list or not self.is_fitted:
            return []

        # 获取各维度的相似度分数
        tfidf_scores = self.tfidf_vectorizer.get_similarity_scores(user_question)
        word2vec_scores = self.word2vec_model.get_similarity_scores(user_question)

        results = []
        for i, faq_item in enumerate(self.faq_list):
            # 各维度分数
            tfidf_val = tfidf_scores[i] if i < len(tfidf_scores) else 0.0
            word2vec_val = word2vec_scores[i] if i < len(word2vec_scores) else 0.0
            kw_score = self.keyword_score(user_question, faq_item.get('keywords', ''))
            edit_score = self.edit_similarity(user_question, faq_item['question'])
            cls_score = self.classifier_score(user_question, faq_item.get('category', '其他'))
            cnn_score = self.textcnn_score(user_question, faq_item.get('category', '其他'))

            # 加权融合
            final_score = (
                self.WEIGHT_TFIDF * tfidf_val
                + self.WEIGHT_WORD2VEC * word2vec_val
                + self.WEIGHT_TEXTCNN * cnn_score
                + self.WEIGHT_KEYWORD * kw_score
                + self.WEIGHT_EDIT * edit_score
                + self.WEIGHT_CLASSIFIER * cls_score
            )

            # 语义相似度提升：如果Word2Vec分数很高，给予额外奖励
            if word2vec_val > 0.8:
                final_score = min(1.0, final_score * 1.1)

            results.append({
                'faq': faq_item,
                'score': round(final_score, 4),
                'detail': {
                    'tfidf': round(tfidf_val, 4),
                    'word2vec': round(word2vec_val, 4),
                    'textcnn': round(cnn_score, 4),
                    'keyword': round(kw_score, 4),
                    'edit': round(edit_score, 4),
                    'classifier': round(cls_score, 4),
                }
            })

        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]

    def match_best(self, user_question, threshold=0.25):
        """返回最佳匹配"""
        results = self.match(user_question, top_k=1)
        if not results:
            return None, 0.0, False

        best = results[0]
        # 确保返回Python原生类型，避免NumPy类型序列化问题
        score = float(best['score'])
        is_matched = bool(score >= threshold)
        return best['faq'], score, is_matched

    def save_models(self):
        """保存所有模型"""
        self.tfidf_vectorizer.save()
        self.word2vec_model.save()
        if self.textcnn_model.is_fitted:
            self.textcnn_model.save()
        if self.classifier.is_fitted:
            self.classifier.save()

    def load_models(self):
        """加载所有模型"""
        tfidf_loaded = self.tfidf_vectorizer.load()
        word2vec_loaded = self.word2vec_model.load()
        textcnn_loaded = self.textcnn_model.load()
        classifier_loaded = self.classifier.load()
        self.is_fitted = tfidf_loaded and word2vec_loaded
        return self.is_fitted
