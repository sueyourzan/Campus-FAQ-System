# 校园FAQ智能问答系统

基于自然语言处理的校园FAQ智能问答系统。

## 快速开始

```bash
pip install -r requirements.txt
python run.py
```

访问 http://127.0.0.1:5000

## 项目结构（流水线架构）

```
校园FAQ智能问答系统/
│
├── frontend/                      # 用户交互层
│   ├── index.html                # 聊天页面
│   ├── admin.html                # 管理后台
│   ├── css/                      # 样式
│   │   ├── style.css
│   │   └── admin.css
│   └── js/                       # 交互逻辑
│       ├── app.js
│       └── admin.js
│
├── backend/                       # 后端业务服务层
│   ├── app.py                    # Flask应用入口
│   └── routes.py                 # API路由定义
│
├── algorithm/                     # 算法匹配层
│   ├── preprocessing.py          # 文本预处理
│   ├── vectorization.py          # 向量化
│   └── matching.py               # 相似度匹配
│
├── data/                          # 数据持久层
│   ├── models.py                 # 数据库模型
│   └── campus_faq.db             # 数据库
│
├── admin/                         # 管理员管理层
│   └── faq_manager.py            # 知识库维护
│
├── tests/                         # 测试脚本
│   └── test_system.py
│
├── run.py                         # 启动脚本
└── requirements.txt               # 依赖
```

## 流水线架构

```
用户交互层（前端聊天页面）
        ↓
后端业务服务层（接口、后台管理）
        ↓
算法匹配层（预处理、向量化、相似度匹配）
        ↓
数据持久层（FAQ库、聊天日志、反馈库）
        ↓
管理员管理层（知识库维护、问题处理）
```

## 访问地址

- 首页: http://127.0.0.1:5000
- 管理后台: http://127.0.0.1:5000/admin

## 技术栈

- 前端: HTML/CSS/JavaScript
- 后端: Flask + SQLAlchemy
- 算法: jieba分词 + 纯Python实现TF-IDF
- 数据库: SQLite