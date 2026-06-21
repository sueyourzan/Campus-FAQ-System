"""
校园FAQ智能问答系统 - 启动脚本
"""
import os
import sys

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'backend'))
sys.path.insert(0, os.path.join(project_root, 'algorithm'))
sys.path.insert(0, os.path.join(project_root, 'data'))

from backend.app import create_app


def main():
    """主函数"""
    print("=" * 60)
    print("  校园FAQ智能问答系统")
    print("=" * 60)

    print("\n🚀 启动服务器...")
    app = create_app()

    print("=" * 60)
    print("  访问地址: http://127.0.0.1:5000")
    print("  管理后台: http://127.0.0.1:5000/admin")
    print("=" * 60)

    app.run(host='0.0.0.0', port=5000, debug=True)


if __name__ == '__main__':
    main()