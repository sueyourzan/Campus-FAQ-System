"""
数据持久层 - 数据库模型
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class FAQ(db.Model):
    """FAQ知识库"""
    __tablename__ = 'faqs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(64), default='其他')
    keywords = db.Column(db.String(256), default='')
    is_hot = db.Column(db.Boolean, default=False)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    update_time = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'category': self.category,
            'keywords': self.keywords,
            'is_hot': self.is_hot,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class Feedback(db.Model):
    """反馈库"""
    __tablename__ = 'feedback'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question = db.Column(db.Text, nullable=False)
    contact = db.Column(db.String(128), default='')
    status = db.Column(db.String(32), default='待处理')
    remark = db.Column(db.Text, default='')
    create_time = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'contact': self.contact,
            'status': self.status,
            'remark': self.remark,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }


class ChatLog(db.Model):
    """聊天日志"""
    __tablename__ = 'chat_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_question = db.Column(db.Text, nullable=False)
    matched_question = db.Column(db.Text, default='')
    answer = db.Column(db.Text, default='')
    similarity = db.Column(db.Float, default=0.0)
    is_matched = db.Column(db.Boolean, default=False)
    ip = db.Column(db.String(45), default='')
    create_time = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_question': self.user_question,
            'matched_question': self.matched_question,
            'answer': self.answer,
            'similarity': round(self.similarity, 4),
            'is_matched': self.is_matched,
            'ip': self.ip,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
        }