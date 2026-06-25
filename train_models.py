"""
模型训练脚本
用于训练和保存TF-IDF、Word2Vec、文本分类器模型
"""
import os
import sys

# 添加路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(project_root, 'algorithm'))
sys.path.insert(0, os.path.join(project_root, 'data'))

from models import FAQ
from advanced_matching import AdvancedQuestionMatcher


def init_app():
    """初始化Flask应用以访问数据库"""
    from flask import Flask
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(project_root, 'data', 'campus_faq.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    from models import db
    db.init_app(app)
    return app, db


def main():
    print("=" * 60)
    print("校园FAQ智能问答系统 - 模型训练脚本")
    print("=" * 60)

    # 初始化应用
    app, db = init_app()

    with app.app_context():
        # 获取所有FAQ
        faqs = FAQ.query.all()
        if not faqs:
            print("\n[错误] 数据库中没有FAQ数据，请先添加FAQ")
            return

        print(f"\n找到 {len(faqs)} 条FAQ记录")

        # 准备数据
        faq_list = [f.to_dict() for f in faqs]

        # 创建并训练匹配器
        print("\n开始训练模型...")
        matcher = AdvancedQuestionMatcher()
        matcher.fit(faq_list)

        # 保存模型
        print("\n保存模型...")
        matcher.save_models()

        print("\n" + "=" * 60)
        print("训练完成！模型已保存到 algorithm/ 目录")
        print("=" * 60)

        # 测试模型
        print("\n测试模型...")
        test_questions = [
            "怎么选课",
            "图书馆开门时间",
            "食堂在哪里",
            "如何充值校园卡",
        ]

        for question in test_questions:
            best_item, score, is_matched = matcher.match_best(question, threshold=0.25)
            if is_matched:
                print(f"  问题: {question}")
                print(f"  匹配: {best_item['question']}")
                print(f"  分数: {score:.4f}")
                print()


if __name__ == '__main__':
    main()
