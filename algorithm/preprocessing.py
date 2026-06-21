"""
算法匹配层 - 文本预处理
"""
import re
import jieba


class TextPreprocessor:
    """文本预处理器"""

    def __init__(self):
        self.stopwords = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一',
            '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着',
            '没有', '看', '好', '自己', '这', '他', '她', '它', '们', '那', '些',
            '还', '被', '把', '吗', '吧', '呢', '啊', '哦', '嗯', '哈', '呀',
            '请问', '想问', '问一下', '我想', '想知道', '咨询', '问题', '什么',
            '怎么', '怎样', '如何', '为什么', '哪里', '哪个', '多少',
            '可以', '能不能', '是否', '应该', '需要', '麻烦', '请',
            '谢谢', '感谢', '你好', '您好',
        }

    def clean_text(self, text):
        """文本清洗"""
        if not text:
            return ''
        text = re.sub(r'http\S+|www\S+', '', text)
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'[^一-龥a-zA-Z0-9\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def segment(self, text):
        """中文分词"""
        cleaned = self.clean_text(text)
        words = jieba.lcut(cleaned)
        return [w.strip() for w in words if w.strip() not in self.stopwords and len(w.strip()) > 1]