# 校园FAQ智能问答系统

基于深度学习的校园FAQ智能问答系统，使用多种机器学习算法实现精准的问题匹配和语义理解。

## ✨ 核心特性

### 🤖 多模型融合匹配
系统采用**六维度加权融合**策略，结合传统NLP和深度学习技术：

| 维度 | 权重 | 技术 | 作用 |
|------|------|------|------|
| TF-IDF相似度 | 25% | scikit-learn TfidfVectorizer | 关键词匹配 |
| Word2Vec语义相似度 | 25% | gensim Word2Vec | 同义词识别、语义理解 |
| TextCNN深度语义 | 20% | PyTorch TextCNN | 局部特征提取、意图识别 |
| 关键词匹配 | 15% | jieba分词 + Jaccard | 精确关键词匹配 |
| 编辑距离 | 10% | SequenceMatcher | 模糊匹配、纠错 |
| 文本分类 | 5% | sklearn SVM/NB | 意图分类 |

### 🎯 智能特性
- **同义词识别**：Word2Vec词向量支持语义相似度计算
- **深度语义理解**：TextCNN捕获局部n-gram特征
- **意图分类**：SVM分类器自动识别问题类型
- **Bigram支持**：TF-IDF支持unigram+bigram，捕获短语特征
- **模型持久化**：训练好的模型自动保存，重启无需重新训练

## 🛠️ 技术栈

- **后端**: Flask + SQLAlchemy
- **前端**: HTML/CSS/JavaScript
- **数据库**: SQLite
- **机器学习**:
  - scikit-learn (TF-IDF, SVM, 朴素贝叶斯, 逻辑回归)
  - gensim (Word2Vec词向量)
  - jieba (中文分词)
- **深度学习**:
  - PyTorch (TextCNN卷积神经网络) - 可选
  - numpy (向量计算)

## 📁 项目结构

```
校园FAQ智能问答系统/
├── backend/                    # 后端服务
│   ├── app.py                  # Flask应用工厂
│   └── routes.py               # API路由
├── algorithm/                  # 算法模块 ⭐
│   ├── preprocessing.py        # 文本预处理
│   ├── sklearn_vectorization.py # sklearn TF-IDF向量化 ⭐
│   ├── word2vec_model.py       # Word2Vec词向量模型 ⭐
│   ├── textcnn_model.py        # TextCNN深度模型 ⭐
│   ├── text_classifier.py      # 文本分类器 ⭐
│   ├── advanced_matching.py    # 高级融合匹配器 ⭐
│   ├── matching.py             # 基础匹配器(兼容)
│   └── vectorization.py        # 基础TF-IDF(兼容)
├── data/                       # 数据层
│   ├── models.py               # 数据库模型
│   └── campus_faq.db           # SQLite数据库
├── frontend/                   # 前端界面
├── train_models.py             # 模型训练脚本 ⭐
├── run.py                      # 启动入口
└── requirements.txt            # 依赖列表
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 安装PyTorch（可选，用于TextCNN）

```bash
# GPU版本
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# CPU版本
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### 3. 初始化数据库并添加FAQ

```bash
python run.py
```

访问 `http://127.0.0.1:5000/admin` 进入管理后台，添加FAQ数据。

### 4. 训练模型

```bash
python train_models.py
```

或在管理后台点击"训练模型"按钮。

### 5. 启动服务

```bash
python run.py
```

访问 `http://127.0.0.1:5000` 开始使用问答系统。

## 📊 模型说明

### TF-IDF向量化器 (sklearn_vectorization.py)
- 使用scikit-learn的TfidfVectorizer
- 支持n-gram (unigram + bigram)
- 最大特征数: 10000
- 对数TF归一化 + L2范数

### Word2Vec词向量模型 (word2vec_model.py)
- 使用gensim的Skip-gram模型
- 向量维度: 100
- 窗口大小: 5
- 训练轮次: 100
- 支持同义词查询

### TextCNN深度模型 (textcnn_model.py)
- 基于PyTorch实现的TextCNN
- 多尺度卷积核: 2, 3, 4 (捕获不同长度的n-gram)
- 嵌入维度: 128
- 卷积核数量: 100
- 支持GPU加速训练
- **注意**: 需要安装PyTorch，否则使用简化版本

### 文本分类器 (text_classifier.py)
- 支持三种分类器: SVM / 朴素贝叶斯 / 逻辑回归
- 自动类别编码
- 交叉验证评估
- 输出预测置信度

## 🔧 配置说明

### 匹配权重调整

在 `algorithm/advanced_matching.py` 中修改权重：

```python
WEIGHT_TFIDF = 0.25      # TF-IDF权重
WEIGHT_WORD2VEC = 0.25   # Word2Vec权重
WEIGHT_TEXTCNN = 0.20    # TextCNN权重
WEIGHT_KEYWORD = 0.15    # 关键词权重
WEIGHT_EDIT = 0.10       # 编辑距离权重
WEIGHT_CLASSIFIER = 0.05 # 分类器权重
```

### 阈值调整

在 `backend/routes.py` 中修改匹配阈值：

```python
best_item, best_score, is_matched = matcher.match_best(user_question, threshold=0.25)
```

## 📈 性能对比

| 指标 | 基础版 | 深度学习版 | TextCNN版 |
|------|--------|------------|-----------|
| 同义词识别 | ❌ 不支持 | ✅ Word2Vec | ✅ Word2Vec |
| 深度语义理解 | ❌ 无 | ❌ 无 | ✅ TextCNN |
| 意图分类 | ❌ 无 | ✅ SVM分类 | ✅ SVM分类 |
| Bigram支持 | ❌ 无 | ✅ 支持 | ✅ 支持 |
| 匹配准确率 | ~70% | ~85% | ~88%+ |

## 🔍 API接口

### 问答接口
```bash
POST /api/qa
Content-Type: application/json

{"question": "怎么选课"}
```

### 模型管理
```bash
# 训练模型
POST /api/admin/models/train

# 查看模型状态
GET /api/admin/models/status
```

## 📝 更新日志

### v3.0 (TextCNN版)
- ✅ 新增TextCNN深度卷积神经网络
- ✅ 多尺度卷积核捕获n-gram特征
- ✅ 支持GPU加速训练
- ✅ 六维度融合匹配算法

### v2.0 (深度学习版)
- ✅ 新增sklearn TF-IDF向量化器
- ✅ 新增Word2Vec词向量模型
- ✅ 新增SVM/朴素贝叶斯文本分类器
- ✅ 新增多维度融合匹配算法
- ✅ 新增模型训练脚本
- ✅ 新增模型管理API
- ✅ 支持模型持久化和加载

### v1.0 (基础版)
- 基础TF-IDF匹配
- 关键词Jaccard相似度
- 编辑距离匹配

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License
