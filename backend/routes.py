"""
后端业务服务层 - API路由
"""
import os
import sys

# 添加路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, 'algorithm'))

from flask import render_template, jsonify, request
from models import db, FAQ, Feedback, ChatLog
from advanced_matching import AdvancedQuestionMatcher


# 高级匹配器
_matcher = None


def get_matcher():
    """获取匹配器"""
    global _matcher
    if _matcher is None:
        _matcher = AdvancedQuestionMatcher()
        faqs = FAQ.query.all()
        if faqs:
            faq_list = [f.to_dict() for f in faqs]
            _matcher.fit(faq_list)
            # 尝试加载已保存的模型
            _matcher.load_models()
    return _matcher


def reset_matcher():
    """重置匹配器"""
    global _matcher
    _matcher = None


def register_routes(app):
    """注册所有路由"""

    # ==================== 页面路由 ====================

    @app.route('/')
    def index_page():
        """首页"""
        return render_template('index.html')

    @app.route('/admin')
    def admin_page():
        """管理后台"""
        return render_template('admin.html')

    # ==================== 智能问答接口 ====================

    @app.route('/api/qa', methods=['POST'])
    def ask():
        """智能问答"""
        data = request.get_json(silent=True)
        if not data or 'question' not in data:
            return jsonify({'code': 400, 'message': '请输入问题'}), 400

        user_question = data['question'].strip()

        # 获取所有FAQ
        all_faqs = FAQ.query.all()
        if not all_faqs:
            return jsonify({
                'code': 200,
                'data': {
                    'question': user_question,
                    'answer': '知识库暂未录入问题，请联系管理员补充。',
                    'similarity': 0.0,
                    'is_matched': False,
                }
            })

        # 调用高级匹配器
        matcher = get_matcher()
        best_item, best_score, is_matched = matcher.match_best(user_question, threshold=0.25)

        # 组装结果
        if is_matched and best_item:
            answer = best_item['answer']
            match_q = best_item['question']
        else:
            answer = '抱歉，我暂时无法回答这个问题。您可以点击"反馈"按钮提交该问题。'
            match_q = ''

        # 写入数据持久层
        log = ChatLog(
            user_question=user_question,
            matched_question=match_q,
            answer=answer,
            similarity=best_score,
            is_matched=is_matched,
            ip=request.headers.get('X-Forwarded-For', request.remote_addr or ''),
        )
        db.session.add(log)
        db.session.commit()

        return jsonify({
            'code': 200,
            'data': {
                'question': user_question,
                'answer': answer,
                'similarity': best_score,
                'is_matched': is_matched,
                'match_question': match_q,
            }
        })

    # ==================== 热门问题接口 ====================

    @app.route('/api/hot-questions', methods=['GET'])
    def get_hot_questions():
        """获取热门问题"""
        hot_faqs = FAQ.query.filter_by(is_hot=True).order_by(FAQ.id.desc()).all()
        questions = [{'id': f.id, 'question': f.question, 'category': f.category} for f in hot_faqs]
        return jsonify({'code': 200, 'data': {'questions': questions}})

    @app.route('/api/categories', methods=['GET'])
    def get_categories():
        """获取分类"""
        categories = db.session.query(FAQ.category).distinct().all()
        return jsonify({'code': 200, 'data': {'categories': [c[0] for c in categories]}})

    # ==================== 反馈接口 ====================

    @app.route('/api/feedback', methods=['POST'])
    def submit_feedback():
        """提交反馈"""
        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({'code': 400, 'message': '请输入问题'}), 400

        feedback = Feedback(question=data['question'], contact=data.get('contact', ''))
        db.session.add(feedback)
        db.session.commit()
        return jsonify({'code': 200, 'message': '反馈已提交'})

    # ==================== 管理员接口 ====================

    @app.route('/api/admin/faqs', methods=['GET'])
    def list_faqs():
        """FAQ列表"""
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        keyword = request.args.get('keyword', '')
        category = request.args.get('category', '')

        query = FAQ.query
        if keyword:
            query = query.filter(db.or_(FAQ.question.contains(keyword), FAQ.answer.contains(keyword)))
        if category:
            query = query.filter(FAQ.category == category)

        pagination = query.order_by(FAQ.id.desc()).paginate(page=page, per_page=page_size, error_out=False)

        return jsonify({
            'code': 200,
            'data': {
                'items': [f.to_dict() for f in pagination.items],
                'total': pagination.total,
                'page': page,
                'page_size': page_size,
            }
        })

    @app.route('/api/admin/faqs', methods=['POST'])
    def create_faq():
        """新增FAQ"""
        data = request.get_json()
        faq = FAQ(
            question=data['question'],
            answer=data['answer'],
            category=data.get('category', '其他'),
            keywords=data.get('keywords', ''),
            is_hot=data.get('is_hot', False),
        )
        db.session.add(faq)
        db.session.commit()
        reset_matcher()
        return jsonify({'code': 200, 'message': '新增成功', 'data': faq.to_dict()})

    @app.route('/api/admin/faqs/<int:id>', methods=['PUT'])
    def update_faq(id):
        """修改FAQ"""
        faq = FAQ.query.get_or_404(id)
        data = request.get_json()

        faq.question = data.get('question', faq.question)
        faq.answer = data.get('answer', faq.answer)
        faq.category = data.get('category', faq.category)
        faq.keywords = data.get('keywords', faq.keywords)
        faq.is_hot = data.get('is_hot', faq.is_hot)

        db.session.commit()
        reset_matcher()
        return jsonify({'code': 200, 'message': '修改成功', 'data': faq.to_dict()})

    @app.route('/api/admin/faqs/<int:id>', methods=['DELETE'])
    def delete_faq(id):
        """删除FAQ"""
        faq = FAQ.query.get_or_404(id)
        db.session.delete(faq)
        db.session.commit()
        reset_matcher()
        return jsonify({'code': 200, 'message': '删除成功'})

    @app.route('/api/admin/stats', methods=['GET'])
    def get_stats():
        """统计数据"""
        faq_count = FAQ.query.count()
        feedback_count = Feedback.query.count()
        chat_count = ChatLog.query.count()

        matched_count = ChatLog.query.filter_by(is_matched=True).count()
        match_rate = round(matched_count / chat_count * 100, 1) if chat_count > 0 else 0

        categories = db.session.query(FAQ.category, db.func.count(FAQ.id)).group_by(FAQ.category).all()

        return jsonify({
            'code': 200,
            'data': {
                'faq_count': faq_count,
                'feedback_count': feedback_count,
                'chat_count': chat_count,
                'match_rate': match_rate,
                'category_stats': [{'name': cat, 'count': count} for cat, count in categories],
            }
        })

    # ==================== 反馈管理接口 ====================

    @app.route('/api/admin/feedback', methods=['GET'])
    def list_feedback():
        """反馈列表"""
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)

        pagination = Feedback.query.order_by(Feedback.id.desc()).paginate(
            page=page, per_page=page_size, error_out=False
        )

        return jsonify({
            'code': 200,
            'data': {
                'items': [f.to_dict() for f in pagination.items],
                'total': pagination.total,
                'page': page,
                'page_size': page_size,
            }
        })

    @app.route('/api/admin/feedback/<int:id>', methods=['PUT'])
    def update_feedback(id):
        """更新反馈状态"""
        feedback = Feedback.query.get_or_404(id)
        data = request.get_json()

        feedback.question = data.get('question', feedback.question)
        feedback.status = data.get('status', feedback.status)
        feedback.remark = data.get('remark', feedback.remark)

        db.session.commit()
        return jsonify({'code': 200, 'message': '更新成功', 'data': feedback.to_dict()})

    # ==================== 聊天日志接口 ====================

    @app.route('/api/admin/models/train', methods=['POST'])
    def train_models():
        """训练/重新训练模型"""
        try:
            reset_matcher()
            matcher = get_matcher()
            matcher.save_models()
            return jsonify({'code': 200, 'message': '模型训练完成'})
        except Exception as e:
            return jsonify({'code': 500, 'message': f'训练失败: {str(e)}'}), 500

    @app.route('/api/admin/models/status', methods=['GET'])
    def model_status():
        """获取模型状态"""
        global _matcher
        status = {
            'is_loaded': _matcher is not None,
            'tfidf_ready': _matcher.tfidf_vectorizer.is_fitted if _matcher else False,
            'word2vec_ready': _matcher.word2vec_model.is_fitted if _matcher else False,
            'textcnn_ready': _matcher.textcnn_model.is_fitted if _matcher else False,
            'classifier_ready': _matcher.classifier.is_fitted if _matcher else False,
        }
        return jsonify({'code': 200, 'data': status})

    @app.route('/api/admin/chat-logs', methods=['GET'])
    def list_chat_logs():
        """聊天日志列表"""
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        is_matched = request.args.get('is_matched', '')

        query = ChatLog.query

        if start_date:
            from datetime import datetime
            try:
                start_dt = datetime.strptime(start_date, '%Y-%m-%d')
                query = query.filter(ChatLog.create_time >= start_dt)
            except ValueError:
                pass

        if end_date:
            from datetime import datetime
            try:
                end_dt = datetime.strptime(end_date, '%Y-%m-%d')
                end_dt = end_dt.replace(hour=23, minute=59, second=59)
                query = query.filter(ChatLog.create_time <= end_dt)
            except ValueError:
                pass

        if is_matched:
            matched_bool = is_matched.lower() == 'true'
            query = query.filter(ChatLog.is_matched == matched_bool)

        pagination = query.order_by(ChatLog.id.desc()).paginate(
            page=page, per_page=page_size, error_out=False
        )

        return jsonify({
            'code': 200,
            'data': {
                'items': [log.to_dict() for log in pagination.items],
                'total': pagination.total,
                'page': page,
                'page_size': page_size,
            }
        })