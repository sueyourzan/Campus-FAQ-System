"""
算法匹配层 - 相似度匹配
"""
import math
import re
import jieba
from difflib import SequenceMatcher


class QuestionMatcher:
    """多维度问题匹配器"""

    WEIGHT_TFIDF = 0.50
    WEIGHT_KEYWORD = 0.25
    WEIGHT_EDIT = 0.10

    def __init__(self, vectorizer):
        self.vectorizer = vectorizer

    @staticmethod
    def cosine_similarity(vec, matrix):
        """计算余弦相似度"""
        norm_vec = math.sqrt(sum(x * x for x in vec))
        if norm_vec == 0:
            return [0.0] * len(matrix)
        results = []
        for v in matrix:
            norm_v = math.sqrt(sum(x * x for x in v))
            if norm_v == 0:
                results.append(0.0)
            else:
                dot_product = sum(a * b for a, b in zip(vec, v))
                results.append(round(dot_product / (norm_vec * norm_v), 6))
        return results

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

    def match(self, user_question, faq_list, top_k=3):
        """多维度融合匹配"""
        if not faq_list:
            return []

        questions = [item['question'] for item in faq_list]

        # TF-IDF相似度
        user_vec = self.vectorizer.transform_one(user_question)
        tfidf_scores = self.cosine_similarity(user_vec, self.vectorizer.corpus_matrix)

        results = []
        for i, faq_item in enumerate(faq_list):
            kw_score = self.keyword_score(user_question, faq_item.get('keywords', ''))
            edit_score = self.edit_similarity(user_question, questions[i])
            tfidf_val = tfidf_scores[i] if i < len(tfidf_scores) else 0.0

            final_score = (
                self.WEIGHT_TFIDF * tfidf_val
                + self.WEIGHT_KEYWORD * kw_score
                + self.WEIGHT_EDIT * edit_score
            )
            results.append((faq_item, round(final_score, 4)))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]

    def match_best(self, user_question, faq_list, threshold=0.3):
        """返回最佳匹配"""
        results = self.match(user_question, faq_list, top_k=1)
        if not results:
            return None, 0.0, False
        best_item, best_score = results[0]
        return best_item, best_score, best_score >= threshold