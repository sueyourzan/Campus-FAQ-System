"""
算法匹配层 - TextCNN文本分类模型
使用卷积神经网络进行文本分类和语义匹配
"""
import os
import pickle
import numpy as np

# 尝试导入PyTorch，如果没有则使用numpy模拟
try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.utils.data import DataLoader, Dataset
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    print("[TextCNN] PyTorch未安装，将使用简化版本")

from preprocessing import TextPreprocessor


class TextCNNDataset(Dataset):
    """TextCNN数据集"""
    def __init__(self, texts, labels, vocab, max_len=50):
        self.texts = texts
        self.labels = labels
        self.vocab = vocab
        self.max_len = max_len

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        text = self.texts[idx]
        label = self.labels[idx]
        # 文本转索引
        tokens = text.split()
        indices = [self.vocab.get(t, self.vocab.get('<UNK>', 0)) for t in tokens]
        # 填充或截断
        if len(indices) < self.max_len:
            indices += [0] * (self.max_len - len(indices))
        else:
            indices = indices[:self.max_len]
        return torch.tensor(indices, dtype=torch.long), torch.tensor(label, dtype=torch.long)


class TextCNN(nn.Module):
    """TextCNN模型"""
    def __init__(self, vocab_size, embed_dim=128, num_classes=10, kernel_sizes=[2, 3, 4], num_filters=100):
        super(TextCNN, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.convs = nn.ModuleList([
            nn.Conv1d(in_channels=embed_dim, out_channels=num_filters, kernel_size=k)
            for k in kernel_sizes
        ])
        self.dropout = nn.Dropout(0.5)
        self.fc = nn.Linear(num_filters * len(kernel_sizes), num_classes)

    def forward(self, x):
        # x: (batch_size, seq_len)
        embedded = self.embedding(x)  # (batch_size, seq_len, embed_dim)
        embedded = embedded.permute(0, 2, 1)  # (batch_size, embed_dim, seq_len)

        # 多尺度卷积
        conv_outputs = []
        for conv in self.convs:
            c = torch.relu(conv(embedded))  # (batch_size, num_filters, seq_len - kernel_size + 1)
            c = torch.max(c, dim=2)[0]  # (batch_size, num_filters) - max pooling
            conv_outputs.append(c)

        # 拼接
        out = torch.cat(conv_outputs, dim=1)  # (batch_size, num_filters * len(kernel_sizes))
        out = self.dropout(out)
        out = self.fc(out)
        return out


class TextCNNClassifier:
    """TextCNN文本分类器"""

    def __init__(self, vocab_size=10000, embed_dim=128, max_len=50, num_filters=100):
        self.preprocessor = TextPreprocessor()
        self.vocab_size = vocab_size
        self.embed_dim = embed_dim
        self.max_len = max_len
        self.num_filters = num_filters

        self.vocab = {}  # 词 -> 索引
        self.idx2word = {}  # 索引 -> 词
        self.label_encoder = {}
        self.label_decoder = {}
        self.model = None
        self.is_fitted = False
        self.model_path = os.path.join(os.path.dirname(__file__), 'textcnn_model.pkl')

    def _build_vocab(self, texts):
        """构建词汇表"""
        word_freq = {}
        for text in texts:
            tokens = text.split()
            for token in tokens:
                word_freq[token] = word_freq.get(token, 0) + 1

        # 按频率排序，取前vocab_size个
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        self.vocab = {'<PAD>': 0, '<UNK>': 1}
        for idx, (word, _) in enumerate(sorted_words[:self.vocab_size - 2]):
            self.vocab[word] = idx + 2
        self.idx2word = {v: k for k, v in self.vocab.items()}

    def _tokenize_and_encode(self, texts):
        """分词并编码"""
        encoded = []
        for text in texts:
            tokens = self.preprocessor.segment(text)
            text_tokens = ' '.join(tokens).split()  # 重新分词
            indices = [self.vocab.get(t, 1) for t in text_tokens]  # 1 = <UNK>
            # 填充或截断
            if len(indices) < self.max_len:
                indices += [0] * (self.max_len - len(indices))
            else:
                indices = indices[:self.max_len]
            encoded.append(indices)
        return np.array(encoded)

    def fit(self, texts, labels, epochs=20, batch_size=32, lr=0.001):
        """训练模型"""
        if not HAS_TORCH:
            print("[TextCNN] PyTorch未安装，跳过训练")
            return

        if len(texts) < 5:
            print("[TextCNN] 警告：训练数据太少")
            return

        # 编码标签
        unique_labels = list(set(labels))
        self.label_encoder = {label: idx for idx, label in enumerate(unique_labels)}
        self.label_decoder = {idx: label for label, idx in self.label_encoder.items()}
        num_classes = len(unique_labels)
        encoded_labels = [self.label_encoder[label] for label in labels]

        # 分词处理
        tokenized_texts = [' '.join(self.preprocessor.segment(text)) for text in texts]

        # 构建词汇表
        self._build_vocab(tokenized_texts)
        actual_vocab_size = min(self.vocab_size, len(self.vocab) + 1)
        self.vocab_size = actual_vocab_size  # 更新为实际大小

        # 编码文本
        X = self._tokenize_and_encode(tokenized_texts)
        y = np.array(encoded_labels)

        # 创建数据集
        dataset = TextCNNDataset(tokenized_texts, encoded_labels, self.vocab, self.max_len)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

        # 创建模型
        self.model = TextCNN(
            vocab_size=actual_vocab_size,
            embed_dim=self.embed_dim,
            num_classes=num_classes,
            num_filters=self.num_filters
        )

        # 训练
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.Adam(self.model.parameters(), lr=lr)

        self.model.train()
        for epoch in range(epochs):
            total_loss = 0
            for batch_x, batch_y in dataloader:
                optimizer.zero_grad()
                output = self.model(batch_x)
                loss = criterion(output, batch_y)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()

            if (epoch + 1) % 5 == 0:
                print(f"[TextCNN] Epoch {epoch+1}/{epochs}, Loss: {total_loss/len(dataloader):.4f}")

        self.is_fitted = True
        print(f"[TextCNN] 训练完成，类别数量: {num_classes}")

    def predict(self, text):
        """预测类别"""
        if not self.is_fitted or not HAS_TORCH:
            return None, 0.0

        tokens = self.preprocessor.segment(text)
        text_tokens = ' '.join(tokens).split()
        indices = [self.vocab.get(t, 1) for t in text_tokens]

        if len(indices) < self.max_len:
            indices += [0] * (self.max_len - len(indices))
        else:
            indices = indices[:self.max_len]

        x = torch.tensor([indices], dtype=torch.long)

        self.model.eval()
        with torch.no_grad():
            output = self.model(x)
            probabilities = torch.softmax(output, dim=1)
            confidence, predicted = torch.max(probabilities, 1)

        category = self.label_decoder.get(predicted.item(), None)
        return category, confidence.item()

    def predict_proba(self, text):
        """预测所有类别概率"""
        if not self.is_fitted or not HAS_TORCH:
            return {}

        tokens = self.preprocessor.segment(text)
        text_tokens = ' '.join(tokens).split()
        indices = [self.vocab.get(t, 1) for t in text_tokens]

        if len(indices) < self.max_len:
            indices += [0] * (self.max_len - len(indices))
        else:
            indices = indices[:self.max_len]

        x = torch.tensor([indices], dtype=torch.long)

        self.model.eval()
        with torch.no_grad():
            output = self.model(x)
            probabilities = torch.softmax(output, dim=1)[0]

        return {self.label_decoder[i]: probabilities[i].item() for i in range(len(probabilities))}

    def save(self):
        """保存模型"""
        if not HAS_TORCH or self.model is None:
            return

        data = {
            'model_state': self.model.state_dict(),
            'vocab': self.vocab,
            'label_encoder': self.label_encoder,
            'label_decoder': self.label_decoder,
            'vocab_size': self.vocab_size,
            'embed_dim': self.embed_dim,
            'max_len': self.max_len,
            'num_filters': self.num_filters,
        }
        with open(self.model_path, 'wb') as f:
            pickle.dump(data, f)
        print(f"[TextCNN] 模型已保存到 {self.model_path}")

    def load(self):
        """加载模型"""
        if not HAS_TORCH:
            return False

        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)

            self.vocab = data['vocab']
            self.label_encoder = data['label_encoder']
            self.label_decoder = data['label_decoder']

            # 重建模型
            num_classes = len(self.label_decoder)
            self.model = TextCNN(
                vocab_size=data['vocab_size'],
                embed_dim=data['embed_dim'],
                num_classes=num_classes,
                num_filters=data['num_filters']
            )
            self.model.load_state_dict(data['model_state'])
            self.model.eval()
            self.is_fitted = True
            print(f"[TextCNN] 模型已从 {self.model_path} 加载")
            return True
        return False
