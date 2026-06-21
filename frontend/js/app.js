/**
 * 校园FAQ智能问答系统 — 用户聊天界面逻辑
 * API 基础地址（开发环境指向 Flask 后端）
 */
const API_BASE = 'http://127.0.0.1:5000';

let currentQuestion = '';       // 当前提问内容（反馈用）
let isAsking = false;           // 防止重复发送

// ==================== 页面加载 ====================
document.addEventListener('DOMContentLoaded', () => {
    loadHotQuestions();

    // 回车发送
    document.getElementById('questionInput').addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            askQuestion();
        }
    });
});

// ==================== 1. 加载热门问题 ====================
async function loadHotQuestions() {
    try {
        const res = await fetch(`${API_BASE}/api/hot-questions`);
        const result = await res.json();

        if (result.code === 200 && result.data) {
            renderHotQuestions(result.data);
        }
    } catch (err) {
        document.getElementById('hotQuestions').innerHTML =
            '<div class="loading-text" style="color:var(--red)">⚠ 无法连接服务器</div>';
    }
}

function renderHotQuestions(data) {
    const container = document.getElementById('hotQuestions');
    document.getElementById('hotCount').textContent = data.questions ? data.questions.length : 0;

    // 按分类分组
    const groups = {};
    (data.questions || []).forEach(q => {
        const cat = q.category || '其他';
        if (!groups[cat]) groups[cat] = [];
        groups[cat].push(q);
    });

    // 分类 emoji 映射
    const catEmoji = {
        '选课咨询': '📚', '奖学金': '💰', '宿舍管理': '🏠',
        '考试安排': '📝', '图书馆': '📖', '校园卡': '💳',
        '毕业就业': '🎓', '其他': '📌',
    };

    let html = '';
    for (const [cat, items] of Object.entries(groups)) {
        const emoji = catEmoji[cat] || '📌';
        html += `<div class="category-group">
            <div class="category-title">${emoji} ${cat}</div>`;
        items.forEach(q => {
            html += `<div class="question-item" onclick="quickAsk('${escapeStr(q.question)}')"
                          title="${escapeStr(q.question)}">${escapeStr(q.question)}</div>`;
        });
        html += '</div>';
    }
    container.innerHTML = html || '<div class="loading-text">暂无热门问题</div>';
}

// ==================== 2. 提问 ====================
async function askQuestion() {
    const input = document.getElementById('questionInput');
    const question = input.value.trim();
    if (!question || isAsking) return;

    currentQuestion = question;
    isAsking = true;
    input.value = '';
    document.getElementById('sendBtn').disabled = true;
    document.getElementById('feedbackBtn').style.display = 'none';

    // 显示用户消息
    addMessage(question, 'user');
    // 显示打字中
    const typingId = showTyping();

    try {
        const res = await fetch(`${API_BASE}/api/qa`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question })
        });
        const result = await res.json();
        removeTyping(typingId);

        if (result.code === 200 && result.data) {
            addBotMessage(result.data);
        } else {
            addMessage('抱歉，服务出现了一点问题，请稍后再试。', 'system');
        }
    } catch (err) {
        removeTyping(typingId);
        addMessage('⚠ 网络连接失败，请确认后端服务已启动（python app.py）', 'system');
    }

    isAsking = false;
    document.getElementById('sendBtn').disabled = false;
    input.focus();
}

// 快捷提问（点击左侧热门问题）
function quickAsk(question) {
    document.getElementById('questionInput').value = question;
    askQuestion();
}

// ==================== 3. 消息渲染 ====================
function addMessage(text, type) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = `message ${type}`;
    div.innerHTML = type === 'user'
        ? `<div class="avatar">👤</div><div class="bubble"><p>${escapeHtml(text)}</p></div>`
        : `<div class="avatar">🤖</div><div class="bubble"><p>${escapeHtml(text)}</p></div>`;
    container.appendChild(div);
    scrollToBottom();
}

function addBotMessage(data) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = 'message system';

    let similarityHtml = '';
    const sim = data.similarity || 0;
    let simClass = 'low';
    let simLabel = `${(sim * 100).toFixed(0)}%`;
    if (sim >= 0.6) { simClass = 'high'; } else if (sim >= 0.3) { simClass = 'medium'; }

    if (data.is_matched) {
        similarityHtml = `<span class="similarity-badge ${simClass}">匹配度 ${simLabel}</span>`;
    }

    div.innerHTML = `
        <div class="avatar">🤖</div>
        <div class="bubble">
            <p>${escapeHtml(data.answer)}</p>
            <div class="meta">
                ${data.is_matched
                    ? `<span>📎 匹配问题：${escapeHtml(data.match_question || '')}</span>${similarityHtml}`
                    : `<span style="color:var(--orange)">🤔 未找到精准匹配</span>`}
            </div>
        </div>`;
    container.appendChild(div);
    scrollToBottom();

    // 未匹配 → 显示反馈按钮
    if (!data.is_matched) {
        document.getElementById('feedbackBtn').style.display = 'block';
    }
}

// 打字中指示器
function showTyping() {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = 'message system typing';
    div.id = 'typing-' + Date.now();
    div.innerHTML = `<div class="avatar">🤖</div><div class="bubble"><span class="dot"></span><span class="dot"></span><span class="dot"></span></div>`;
    container.appendChild(div);
    scrollToBottom();
    return div.id;
}

function removeTyping(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function scrollToBottom() {
    const container = document.getElementById('chatMessages');
    setTimeout(() => { container.scrollTop = container.scrollHeight; }, 50);
}

// ==================== 4. 反馈 ====================
function openFeedback() {
    if (!currentQuestion) return;
    document.getElementById('feedbackQuestion').value = currentQuestion;
    document.getElementById('feedbackContact').value = '';
    document.getElementById('feedbackModal').classList.add('active');
}

function closeFeedback() {
    document.getElementById('feedbackModal').classList.remove('active');
}

async function submitFeedback() {
    const question = document.getElementById('feedbackQuestion').value.trim();
    const contact = document.getElementById('feedbackContact').value.trim();

    if (!question) return;

    try {
        const res = await fetch(`${API_BASE}/api/feedback`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question, contact })
        });
        const result = await res.json();

        if (result.code === 200) {
            showToast('✅ 反馈已提交，感谢您的宝贵意见！');
            closeFeedback();
            document.getElementById('feedbackBtn').style.display = 'none';
        } else {
            showToast('❌ 提交失败，请稍后再试');
        }
    } catch (err) {
        showToast('❌ 网络错误，请确认后端服务已启动');
    }
}

// ==================== 5. Toast ====================
function showToast(msg) {
    const toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 3000);
}

// ==================== 工具函数 ====================
function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str || '';
    return div.innerHTML;
}

function escapeStr(str) {
    return (str || '').replace(/'/g, "\\'").replace(/"/g, '&quot;');
}
