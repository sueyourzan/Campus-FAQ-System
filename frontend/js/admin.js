/**
 * 校园FAQ智能问答系统 — 管理后台逻辑
 */
const API_BASE = 'http://127.0.0.1:5000';

// ==================== 当前状态 ====================
let editingFaqId = null;
let currentFeedbackId = null;

// ==================== 初始化 ====================
document.addEventListener('DOMContentLoaded', () => {
    checkServer();
    loadStats();
    loadModelStatus();
    loadFaqs(1);
    loadFeedback(1);
    loadChatLogs(1);
});

// ==================== Tab 切换 ====================
function switchTab(tab) {
    document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
    document.querySelector(`.nav-item[data-tab="${tab}"]`).classList.add('active');
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.getElementById(`tab-${tab}`).classList.add('active');

    if (tab === 'dashboard') loadStats();
    if (tab === 'faqs') loadFaqs(1);
    if (tab === 'feedback') loadFeedback(1);
    if (tab === 'chatlogs') loadChatLogs(1);
}

// ==================== 服务器状态 ====================
async function checkServer() {
    const el = document.getElementById('serverStatus');
    el.className = 'server-status checking';
    el.textContent = '● 检查连接...';
    try {
        const res = await fetch(`${API_BASE}/api/hot-questions`);
        if (res.ok) {
            el.className = 'server-status online';
            el.textContent = '● 已连接';
        } else {
            throw new Error('not ok');
        }
    } catch {
        el.className = 'server-status offline';
        el.textContent = '● 未连接';
    }
}

// ==================== 1. 概览统计 ====================
async function loadStats() {
    try {
        const res = await fetch(`${API_BASE}/api/admin/stats`);
        const result = await res.json();
        if (result.code !== 200) return;

        const d = result.data;
        const values = document.querySelectorAll('.stat-value');
        values[0].textContent = d.faq_count || 0;
        values[1].textContent = d.feedback_count || 0;
        values[2].textContent = d.chat_count || 0;
        values[3].textContent = (d.match_rate || 0) + '%';

        // 分类统计
        const catHtml = (d.category_stats || []).map(c =>
            `<span class="cat-tag">${c.name} <span class="count">${c.count}</span></span>`
        ).join('');
        document.getElementById('categoryStats').innerHTML = catHtml || '<span style="color:var(--gray-500)">暂无数据</span>';
    } catch {
        document.querySelectorAll('.stat-value').forEach(el => el.textContent = 'ERR');
        document.getElementById('categoryStats').textContent = '⚠ 加载失败';
    }
}

// ==================== 2. FAQ 管理 ====================
let faqCurrentPage = 1;
let faqTotalPages = 1;

async function loadFaqs(page) {
    faqCurrentPage = page;
    const keyword = document.getElementById('faqSearch').value.trim();
    const category = document.getElementById('faqCategoryFilter').value;
    const tbody = document.getElementById('faqTableBody');
    tbody.innerHTML = '<tr><td colspan="6" class="empty">加载中...</td></tr>';

    try {
        let url = `${API_BASE}/api/admin/faqs?page=${page}&page_size=10`;
        if (keyword) url += `&keyword=${encodeURIComponent(keyword)}`;
        if (category) url += `&category=${encodeURIComponent(category)}`;

        const res = await fetch(url);
        const result = await res.json();
        if (result.code !== 200) throw new Error(result.message);

        const d = result.data;
        faqTotalPages = Math.ceil(d.total / d.page_size) || 1;

        if (!d.items || d.items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="empty">暂无数据</td></tr>';
        } else {
            tbody.innerHTML = d.items.map(f => `
                <tr>
                    <td>${f.id}</td>
                    <td><div class="cell-preview">${escHtml(f.question)}</div></td>
                    <td><div class="cell-preview">${escHtml(f.answer)}</div></td>
                    <td>${escHtml(f.category)}</td>
                    <td>${f.is_hot ? '<span class="hot-badge">🔥</span>' : ''}</td>
                    <td>
                        <button class="btn-sm edit" onclick="editFaq(${f.id})">✏ 编辑</button>
                        <button class="btn-sm danger" onclick="deleteFaq(${f.id})">🗑 删除</button>
                    </td>
                </tr>
            `).join('');
        }

        renderFaqPagination(d.total);
    } catch {
        tbody.innerHTML = '<tr><td colspan="6" class="empty">⚠ 加载失败，请确认后端已启动</td></tr>';
    }
}

function renderFaqPagination(total) {
    const el = document.getElementById('faqPagination');
    if (faqTotalPages <= 1) { el.innerHTML = ''; return; }
    let html = `<span class="page-info">共 ${total} 条</span>`;
    html += `<button class="page-btn" onclick="loadFaqs(1)" ${faqCurrentPage === 1 ? 'disabled' : ''}>&laquo;</button>`;
    html += `<button class="page-btn" onclick="loadFaqs(${faqCurrentPage - 1})" ${faqCurrentPage === 1 ? 'disabled' : ''}>&lsaquo;</button>`;

    for (let p = Math.max(1, faqCurrentPage - 2); p <= Math.min(faqTotalPages, faqCurrentPage + 2); p++) {
        html += `<button class="page-btn ${p === faqCurrentPage ? 'active' : ''}" onclick="loadFaqs(${p})">${p}</button>`;
    }
    html += `<button class="page-btn" onclick="loadFaqs(${faqCurrentPage + 1})" ${faqCurrentPage >= faqTotalPages ? 'disabled' : ''}>&rsaquo;</button>`;
    html += `<button class="page-btn" onclick="loadFaqs(${faqTotalPages})" ${faqCurrentPage >= faqTotalPages ? 'disabled' : ''}>&raquo;</button>`;
    el.innerHTML = html;
}

function debounceSearch() {
    clearTimeout(window._searchTimer);
    window._searchTimer = setTimeout(() => loadFaqs(1), 400);
}

// ==================== FAQ 增删改 ====================
function openFaqModal() {
    editingFaqId = null;
    document.getElementById('faqModalTitle').textContent = '新增FAQ';
    document.getElementById('faqQuestion').value = '';
    document.getElementById('faqAnswer').value = '';
    document.getElementById('faqCategory').value = '其他';
    document.getElementById('faqKeywords').value = '';
    document.getElementById('faqIsHot').checked = false;
    document.getElementById('faqModal').classList.add('active');
}

async function editFaq(id) {
    try {
        const res = await fetch(`${API_BASE}/api/admin/faqs/${id}`);
        const result = await res.json();
        if (result.code !== 200) { showToast('❌ 获取数据失败'); return; }

        const f = result.data;
        editingFaqId = f.id;
        document.getElementById('faqModalTitle').textContent = '编辑FAQ (#' + f.id + ')';
        document.getElementById('faqQuestion').value = f.question || '';
        document.getElementById('faqAnswer').value = f.answer || '';
        document.getElementById('faqCategory').value = f.category || '其他';
        document.getElementById('faqKeywords').value = f.keywords || '';
        document.getElementById('faqIsHot').checked = !!f.is_hot;
        document.getElementById('faqModal').classList.add('active');
    } catch {
        showToast('❌ 网络错误');
    }
}

function closeFaqModal() {
    document.getElementById('faqModal').classList.remove('active');
}

async function saveFaq() {
    const question = document.getElementById('faqQuestion').value.trim();
    const answer = document.getElementById('faqAnswer').value.trim();
    if (!question || !answer) { showToast('❌ 问题和答案不能为空'); return; }

    const body = {
        question,
        answer,
        category: document.getElementById('faqCategory').value,
        keywords: document.getElementById('faqKeywords').value.trim(),
        is_hot: document.getElementById('faqIsHot').checked,
    };

    try {
        const url = editingFaqId
            ? `${API_BASE}/api/admin/faqs/${editingFaqId}`
            : `${API_BASE}/api/admin/faqs`;
        const method = editingFaqId ? 'PUT' : 'POST';

        const res = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        const result = await res.json();
        if (result.code === 200) {
            showToast(editingFaqId ? '✅ 更新成功' : '✅ 新增成功');
            closeFaqModal();
            loadFaqs(editingFaqId ? faqCurrentPage : 1);
        } else {
            showToast('❌ ' + (result.message || '操作失败'));
        }
    } catch {
        showToast('❌ 网络错误');
    }
}

async function deleteFaq(id) {
    if (!confirm(`确定要删除 FAQ #${id} 吗？此操作不可撤销。`)) return;
    try {
        const res = await fetch(`${API_BASE}/api/admin/faqs/${id}`, { method: 'DELETE' });
        const result = await res.json();
        if (result.code === 200) {
            showToast('✅ 删除成功');
            loadFaqs(faqCurrentPage);
        } else {
            showToast('❌ ' + (result.message || '删除失败'));
        }
    } catch {
        showToast('❌ 网络错误');
    }
}

// ==================== 批量导入 ====================
function openBatchImport() {
    document.getElementById('batchInput').value = '';
    document.getElementById('batchModal').classList.add('active');
}

function closeBatchModal() {
    document.getElementById('batchModal').classList.remove('active');
}

async function submitBatchImport() {
    const text = document.getElementById('batchInput').value.trim();
    if (!text) { showToast('❌ 请输入导入数据'); return; }

    const items = [];
    const lines = text.split('\n').filter(l => l.trim());
    for (const line of lines) {
        const parts = line.split('|').map(s => s.trim());
        if (!parts[0]) continue;
        const item = { question: parts[0], answer: parts[1] || '' };
        if (parts[2]) item.category = parts[2];
        if (parts[3]) item.keywords = parts[3];
        items.push(item);
    }

    if (items.length === 0) { showToast('❌ 没有有效的导入数据'); return; }

    try {
        const res = await fetch(`${API_BASE}/api/admin/faqs/batch-import`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ items }),
        });
        const result = await res.json();
        if (result.code === 200) {
            showToast(`✅ ${result.data?.success_count || 0} 条导入成功`);
            closeBatchModal();
            loadFaqs(1);
        } else {
            showToast('❌ ' + (result.message || '导入失败'));
        }
    } catch {
        showToast('❌ 网络错误');
    }
}

// ==================== 3. 反馈管理 ====================
let feedbackPage = 1;
let feedbackTotalPages = 1;

async function loadFeedback(page) {
    feedbackPage = page;
    const tbody = document.getElementById('feedbackTableBody');
    tbody.innerHTML = '<tr><td colspan="6" class="empty">加载中...</td></tr>';

    try {
        const res = await fetch(`${API_BASE}/api/admin/feedback?page=${page}&page_size=10`);
        const result = await res.json();
        if (result.code !== 200) throw new Error();

        const d = result.data;
        feedbackTotalPages = Math.ceil(d.total / d.page_size) || 1;

        if (!d.items || d.items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="empty">暂无反馈</td></tr>';
        } else {
            tbody.innerHTML = d.items.map(f => {
                const statusClass = f.status === '已采纳' ? 'adopted' : f.status === '已忽略' ? 'ignored' : 'pending';
                return `<tr>
                    <td>${f.id}</td>
                    <td>${escHtml(f.question)}</td>
                    <td>${escHtml(f.contact) || '-'}</td>
                    <td><span class="status-badge ${statusClass}">${escHtml(f.status)}</span></td>
                    <td>${f.create_time || '-'}</td>
                    <td><button class="btn-sm edit" onclick="editFeedback(${f.id})">处理</button></td>
                </tr>`;
            }).join('');
        }

        const el = document.getElementById('feedbackPagination');
        if (feedbackTotalPages <= 1) { el.innerHTML = ''; return; }
        el.innerHTML = `<span class="page-info">共 ${d.total} 条</span>` +
            Array.from({ length: feedbackTotalPages }, (_, i) =>
                `<button class="page-btn ${i + 1 === feedbackPage ? 'active' : ''}" onclick="loadFeedback(${i + 1})">${i + 1}</button>`
            ).join('');
    } catch {
        tbody.innerHTML = '<tr><td colspan="6" class="empty">⚠ 加载失败</td></tr>';
    }
}

async function editFeedback(id) {
    currentFeedbackId = id;
    // Get detail from API
    try {
        const res = await fetch(`${API_BASE}/api/admin/feedback?page=1&page_size=100`);
        const result = await res.json();
        const items = result.data?.items || [];
        const fb = items.find(i => i.id === id);
        if (!fb) { showToast('❌ 未找到该反馈'); return; }

        document.getElementById('feedbackDetailQuestion').value = fb.question || '';
        document.getElementById('feedbackDetailStatus').value = fb.status || '待处理';
        document.getElementById('feedbackDetailRemark').value = fb.remark || '';
        document.getElementById('feedbackEditModal').classList.add('active');
    } catch {
        showToast('❌ 网络错误');
    }
}

function closeFeedbackEditModal() {
    document.getElementById('feedbackEditModal').classList.remove('active');
}

async function saveFeedbackStatus() {
    if (!currentFeedbackId) return;
    const question = document.getElementById('feedbackDetailQuestion').value.trim();
    const status = document.getElementById('feedbackDetailStatus').value;
    const remark = document.getElementById('feedbackDetailRemark').value.trim();

    if (!question) {
        showToast('❌ 问题内容不能为空');
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/api/admin/feedback/${currentFeedbackId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question, status, remark }),
        });
        const result = await res.json();
        if (result.code === 200) {
            showToast('✅ 更新成功');
            closeFeedbackEditModal();
            loadFeedback(feedbackPage);
        } else {
            showToast('❌ ' + (result.message || '更新失败'));
        }
    } catch {
        showToast('❌ 网络错误');
    }
}

// ==================== 4. 聊天日志 ====================
let logPage = 1;
let logTotalPages = 1;

async function loadChatLogs(page) {
    logPage = page;
    const tbody = document.getElementById('logTableBody');
    tbody.innerHTML = '<tr><td colspan="7" class="empty">加载中...</td></tr>';

    try {
        let url = `${API_BASE}/api/admin/chat-logs?page=${page}&page_size=20`;
        const startDate = document.getElementById('logStartDate').value;
        const endDate = document.getElementById('logEndDate').value;
        const matched = document.getElementById('logMatchedFilter').value;
        if (startDate) url += `&start_date=${startDate}`;
        if (endDate) url += `&end_date=${endDate}`;
        if (matched) url += `&is_matched=${matched}`;

        const res = await fetch(url);
        const result = await res.json();
        if (result.code !== 200) throw new Error();

        const d = result.data;
        logTotalPages = Math.ceil(d.total / d.page_size) || 1;

        if (!d.items || d.items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="empty">暂无日志</td></tr>';
        } else {
            tbody.innerHTML = d.items.map(log => `
                <tr>
                    <td>${log.id}</td>
                    <td><div class="cell-preview">${escHtml(log.user_question)}</div></td>
                    <td><div class="cell-preview">${escHtml(log.matched_question) || '-'}</div></td>
                    <td><div class="cell-preview">${escHtml(truncate(log.answer, 60))}</div></td>
                    <td>${(log.similarity * 100).toFixed(0)}%</td>
                    <td>${log.is_matched ? '<span style="color:var(--green)">✅</span>' : '<span style="color:var(--red)">❌</span>'}</td>
                    <td>${log.create_time || '-'}</td>
                </tr>
            `).join('');
        }

        const el = document.getElementById('logPagination');
        if (logTotalPages <= 1) { el.innerHTML = ''; return; }
        el.innerHTML = `<span class="page-info">共 ${d.total} 条</span>` +
            Array.from({ length: logTotalPages }, (_, i) =>
                `<button class="page-btn ${i + 1 === logPage ? 'active' : ''}" onclick="loadChatLogs(${i + 1})">${i + 1}</button>`
            ).join('');
    } catch {
        tbody.innerHTML = '<tr><td colspan="7" class="empty">⚠ 加载失败</td></tr>';
    }
}

// ==================== 工具函数 ====================
function escHtml(str) {
    const div = document.createElement('div');
    div.textContent = str || '';
    return div.innerHTML;
}

function truncate(str, len) {
    if (!str) return '';
    return str.length > len ? str.substring(0, len) + '...' : str;
}

function showToast(msg) {
    const toast = document.getElementById('toast');
    toast.textContent = msg;
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 3000);
}

// ==================== 5. 模型管理 ====================
async function loadModelStatus() {
    try {
        const res = await fetch(`${API_BASE}/api/admin/models/status`);
        const result = await res.json();
        if (result.code !== 200) throw new Error();

        const data = result.data;
        document.getElementById('tfidfStatus').textContent = data.tfidf_ready ? '✅ 就绪' : '❌ 未训练';
        document.getElementById('tfidfStatus').className = 'model-badge ' + (data.tfidf_ready ? 'ready' : 'not-ready');
        document.getElementById('word2vecStatus').textContent = data.word2vec_ready ? '✅ 就绪' : '❌ 未训练';
        document.getElementById('word2vecStatus').className = 'model-badge ' + (data.word2vec_ready ? 'ready' : 'not-ready');
        document.getElementById('textcnnStatus').textContent = data.textcnn_ready ? '✅ 就绪' : '❌ 未训练';
        document.getElementById('textcnnStatus').className = 'model-badge ' + (data.textcnn_ready ? 'ready' : 'not-ready');
        document.getElementById('classifierStatus').textContent = data.classifier_ready ? '✅ 就绪' : '❌ 未训练';
        document.getElementById('classifierStatus').className = 'model-badge ' + (data.classifier_ready ? 'ready' : 'not-ready');
    } catch {
        document.getElementById('tfidfStatus').textContent = '⚠ 无法获取';
        document.getElementById('word2vecStatus').textContent = '⚠ 无法获取';
        document.getElementById('textcnnStatus').textContent = '⚠ 无法获取';
        document.getElementById('classifierStatus').textContent = '⚠ 无法获取';
    }
}

async function trainModels() {
    if (!confirm('确定要训练/更新AI模型吗？这可能需要几秒钟。')) return;

    showToast('⏳ 正在训练模型，请稍候...');
    try {
        const res = await fetch(`${API_BASE}/api/admin/models/train`, { method: 'POST' });
        const result = await res.json();
        if (result.code === 200) {
            showToast('✅ 模型训练完成');
            loadModelStatus();
        } else {
            showToast('❌ ' + (result.message || '训练失败'));
        }
    } catch {
        showToast('❌ 网络错误');
    }
}
