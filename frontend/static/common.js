/* ============== 全局工具 ============== */
const API_BASE = '';

/** 统一请求 */
async function request(url, opts = {}) {
  opts.headers = opts.headers || {};
  const token = localStorage.getItem('token');
  if (token) opts.headers['Authorization'] = 'Bearer ' + token;
  if (opts.body && typeof opts.body === 'object' && !(opts.body instanceof FormData)) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(opts.body);
  }
  const res = await fetch(API_BASE + url, opts);
  const data = await res.json().catch(() => ({ code: -1, msg: '响应异常' }));
  if (data.code === 401) {
    toast('登录已过期', 'error');
    setTimeout(() => location.href = '/login.html', 800);
  }
  return data;
}

/** GET 简化 */
function apiGet(url, params) {
  if (params) {
    const q = Object.entries(params).filter(([_, v]) => v !== undefined && v !== '' && v !== null)
      .map(([k, v]) => encodeURIComponent(k) + '=' + encodeURIComponent(v)).join('&');
    if (q) url += (url.includes('?') ? '&' : '?') + q;
  }
  return request(url);
}
function apiPost(url, body) { return request(url, { method: 'POST', body: body || {} }); }

/** 提示框 */
function toast(msg, type = 'success') {
  let box = document.querySelector('.toast-box');
  if (!box) { box = document.createElement('div'); box.className = 'toast-box'; document.body.appendChild(box); }
  const t = document.createElement('div');
  t.className = 'toast ' + type; t.textContent = msg;
  box.appendChild(t);
  setTimeout(() => t.remove(), 2200);
}

/** 简易确认 */
function confirmBox(msg) { return Promise.resolve(window.confirm(msg)); }

/** 统一时间格式 */
function fmtTime(s) {
  if (!s) return '';
  if (s.length > 19) s = s.substring(0, 19);
  return s.replace('T', ' ');
}

/** HTML 转义 */
function esc(s) {
  if (s === null || s === undefined) return '';
  return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

/** 用户信息 */
function getUser() { try { return JSON.parse(localStorage.getItem('user') || 'null'); } catch (e) { return null; } }
function setUser(u) { localStorage.setItem('user', JSON.stringify(u)); }
function logout() { localStorage.removeItem('token'); localStorage.removeItem('user'); location.href = '/login.html'; }

/** 上传组件：传入容器 + 当前 url + 回调 */
function mountUploader(container, currentUrl, onChange) {
  container.innerHTML = `
    <div class="uploader">
      <div class="preview">${currentUrl ? `<img src="${esc(currentUrl)}">` : '点击上传'}</div>
      <div>
        <button type="button" class="btn btn-default btn-sm">选择图片</button>
        <input type="file" accept="image/*" style="display:none">
        <div class="text-muted" style="font-size:12px;margin-top:4px;">支持 JPG/PNG，单图</div>
      </div>
    </div>`;
  const preview = container.querySelector('.preview');
  const btn = container.querySelector('button');
  const input = container.querySelector('input');
  let url = currentUrl || '';
  const trigger = () => input.click();
  preview.onclick = trigger; btn.onclick = trigger;
  input.onchange = async () => {
    const f = input.files[0]; if (!f) return;
    const fd = new FormData(); fd.append('file', f);
    const r = await request('/api/upload', { method: 'POST', body: fd });
    if (r.code === 0) {
      url = r.data.url;
      preview.innerHTML = `<img src="${url}">`;
      onChange && onChange(url);
      toast('上传成功');
    } else toast(r.msg || '上传失败', 'error');
  };
  return { getUrl: () => url, setUrl: u => { url = u; preview.innerHTML = u ? `<img src="${u}">` : '点击上传'; } };
}

/** 通用分页渲染：传 dom 容器、当前 page，total，pageSize，跳转回调 */
function renderPagination(dom, page, total, pageSize, onChange) {
  const pageCount = Math.max(1, Math.ceil(total / pageSize));
  let html = `<span>共 ${total} 条</span>
    <button ${page <= 1 ? 'disabled' : ''} data-p="${page - 1}">上一页</button>`;
  // 简单页码
  const start = Math.max(1, page - 2), end = Math.min(pageCount, start + 4);
  for (let i = start; i <= end; i++) html += `<button class="${i === page ? 'active' : ''}" data-p="${i}">${i}</button>`;
  html += `<button ${page >= pageCount ? 'disabled' : ''} data-p="${page + 1}">下一页</button>`;
  dom.innerHTML = html; dom.className = 'pagination';
  dom.querySelectorAll('button[data-p]').forEach(b => b.onclick = () => {
    const p = parseInt(b.dataset.p);
    if (p >= 1 && p <= pageCount && p !== page) onChange(p);
  });
}

/** 简易模态框 */
function showModal({ title, body, width, footer, onClose }) {
  const mask = document.createElement('div'); mask.className = 'modal-mask';
  mask.innerHTML = `<div class="modal" style="${width ? 'width:' + width + 'px;' : ''}">
    <div class="modal-header">${esc(title)}<button class="close-x">×</button></div>
    <div class="modal-body"></div>
    <div class="modal-footer"></div>
  </div>`;
  document.body.appendChild(mask);
  const m = mask.querySelector('.modal-body'); m.innerHTML = ''; if (typeof body === 'string') m.innerHTML = body; else m.appendChild(body);
  const f = mask.querySelector('.modal-footer'); if (footer) f.appendChild(footer); else f.style.display = 'none';
  const close = () => { mask.remove(); onClose && onClose(); };
  mask.querySelector('.close-x').onclick = close;
  mask.addEventListener('click', e => { if (e.target === mask) close(); });
  return { close, root: mask, body: m };
}
