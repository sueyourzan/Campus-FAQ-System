"""
管理员管理层 - 知识库维护
"""
import sys
import os

# 添加路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, 'data'))

from models import db, FAQ


class FAQManager:
    """FAQ管理器"""

    @staticmethod
    def get_all(page=1, page_size=10, keyword='', category=''):
        """获取FAQ列表"""
        query = FAQ.query

        if keyword:
            query = query.filter(
                db.or_(
                    FAQ.question.contains(keyword),
                    FAQ.answer.contains(keyword)
                )
            )

        if category:
            query = query.filter(FAQ.category == category)

        pagination = query.order_by(FAQ.id.desc()).paginate(
            page=page, per_page=page_size, error_out=False
        )

        return {
            'items': [f.to_dict() for f in pagination.items],
            'total': pagination.total,
            'page': page,
            'page_size': page_size,
        }

    @staticmethod
    def create(question, answer, category='其他', keywords='', is_hot=False):
        """新增FAQ"""
        faq = FAQ(
            question=question,
            answer=answer,
            category=category,
            keywords=keywords,
            is_hot=is_hot,
        )
        db.session.add(faq)
        db.session.commit()
        return faq.to_dict()

    @staticmethod
    def update(faq_id, data):
        """修改FAQ"""
        faq = FAQ.query.get_or_404(faq_id)

        faq.question = data.get('question', faq.question)
        faq.answer = data.get('answer', faq.answer)
        faq.category = data.get('category', faq.category)
        faq.keywords = data.get('keywords', faq.keywords)
        faq.is_hot = data.get('is_hot', faq.is_hot)

        db.session.commit()
        return faq.to_dict()

    @staticmethod
    def delete(faq_id):
        """删除FAQ"""
        faq = FAQ.query.get_or_404(faq_id)
        db.session.delete(faq)
        db.session.commit()
        return True

    @staticmethod
    def get_categories():
        """获取所有分类"""
        categories = db.session.query(FAQ.category).distinct().all()
        return [c[0] for c in categories]

    @staticmethod
    def get_stats():
        """获取统计信息"""
        from models import Feedback, ChatLog

        faq_count = FAQ.query.count()
        feedback_count = Feedback.query.count()
        chat_count = ChatLog.query.count()

        matched_count = ChatLog.query.filter_by(is_matched=True).count()
        match_rate = round(matched_count / chat_count * 100, 1) if chat_count > 0 else 0

        categories = db.session.query(FAQ.category, db.func.count(FAQ.id)).group_by(FAQ.category).all()

        return {
            'faq_count': faq_count,
            'feedback_count': feedback_count,
            'chat_count': chat_count,
            'match_rate': match_rate,
            'category_stats': [{'name': cat, 'count': count} for cat, count in categories],
        }