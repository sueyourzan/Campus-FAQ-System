"""
算法匹配层 - 文本分类器
使用sklearn进行问题分类，提高匹配准确性
"""
import os
import pickle
import numpy as np
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import cross_val_score
from preprocessing import TextPreprocessor


class TextClassifier:
    """文本分类器"""

    def __init__(self, classifier_type='svm'):
        """
        初始化分类器
        classifier_type: 'svm', 'nb', 'logistic'
        """
        self.preprocessor = TextPreprocessor()
        self.classifier_type = classifier_type
        self.vectorizer = None
        self.classifier = None
        self.label_encoder = {}  # 类别 -> 编码
        self.label_decoder = {}  # 编码 -> 类别
        self.is_fitted = False
        self.model_path = os.path.join(os.path.dirname(__file__), f'text_classifier_{classifier_type}.pkl')

    def _tokenize(self, text):
        """分词"""
        tokens = self.preprocessor.segment(text)
        return ' '.join(tokens)

    def _create_classifier(self):
        """创建分类器"""
        if self.classifier_type == 'svm':
            return LinearSVC(
                C=1.0,
                class_weight='balanced',
                max_iter=10000,
                random_state=42
            )
        elif self.classifier_type == 'nb':
            return MultinomialNB(alpha=0.1)
        elif self.classifier_type == 'logistic':
            return LogisticRegression(
                C=1.0,
                class_weight='balanced',
                max_iter=1000,
                random_state=42
            )
        else:
            raise ValueError(f"不支持的分类器类型: {self.classifier_type}")

    def fit(self, texts, labels):
        """
        训练分类器
        texts: 问题列表
        labels: 类别列表
        """
        if len(texts) < 2:
            print("[TextClassifier] 警告：训练数据太少")
            return

        # 编码标签
        unique_labels = list(set(labels))
        self.label_encoder = {label: idx for idx, label in enumerate(unique_labels)}
        self.label_decoder = {idx: label for label, idx in self.label_encoder.items()}
        encoded_labels = [self.label_encoder[label] for label in labels]

        # 分词处理
        tokenized_texts = [self._tokenize(text) for text in texts]

        # 创建TF-IDF向量化器
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95,
            sublinear_tf=True,
        )

        # 训练向量化器
        X = self.vectorizer.fit_transform(tokenized_texts)

        # 创建并训练分类器
        self.classifier = self._create_classifier()
        self.classifier.fit(X, encoded_labels)

        # 交叉验证评估
        if len(texts) >= 5:
            scores = cross_val_score(self.classifier, X, encoded_labels, cv=min(5, len(texts)))
            print(f"[TextClassifier] 交叉验证准确率: {scores.mean():.4f} (+/- {scores.std():.4f})")

        self.is_fitted = True
        print(f"[TextClassifier] 训练完成，分类器类型: {self.classifier_type}")
        print(f"[TextClassifier] 类别数量: {len(unique_labels)}")

    def predict(self, text):
        """
        预测文本类别
        返回: (类别, 置信度分数)
        """
        if not self.is_fitted:
            return None, 0.0

        tokenized = self._tokenize(text)
        X = self.vectorizer.transform([tokenized])

        # 获取预测结果
        prediction = self.classifier.predict(X)[0]
        category = self.label_decoder[prediction]

        # 获取置信度分数
        if hasattr(self.classifier, 'decision_function'):
            scores = self.classifier.decision_function(X)[0]
            # 转换为概率分布
            if len(scores.shape) if hasattr(scores, 'shape') else 1 > 1:
                confidence = np.max(scores)
            else:
                confidence = abs(float(scores))
                # 归一化到0-1范围
                confidence = min(1.0, max(0.0, confidence / 5.0))
        elif hasattr(self.classifier, 'predict_proba'):
            proba = self.classifier.predict_proba(X)[0]
            confidence = np.max(proba)
        else:
            confidence = 0.5  # 默认置信度

        return category, confidence

    def predict_proba(self, text):
        """预测所有类别的概率"""
        if not self.is_fitted:
            return {}

        tokenized = self._tokenize(text)
        X = self.vectorizer.transform([tokenized])

        if hasattr(self.classifier, 'predict_proba'):
            proba = self.classifier.predict_proba(X)[0]
            return {self.label_decoder[i]: float(proba[i]) for i in range(len(proba))}
        else:
            # 对于没有predict_proba的分类器（如SVM），返回决策函数分数
            category, score = self.predict(text)
            return {category: score}

    def save(self):
        """保存模型"""
        data = {
            'vectorizer': self.vectorizer,
            'classifier': self.classifier,
            'label_encoder': self.label_encoder,
            'label_decoder': self.label_decoder,
        }
        with open(self.model_path, 'wb') as f:
            pickle.dump(data, f)
        print(f"[TextClassifier] 模型已保存到 {self.model_path}")

    def load(self):
        """加载模型"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
            self.vectorizer = data['vectorizer']
            self.classifier = data['classifier']
            self.label_encoder = data['label_encoder']
            self.label_decoder = data['label_decoder']
            self.is_fitted = True
            print(f"[TextClassifier] 模型已从 {self.model_path} 加载")
            return True
        return False
