// ===== ARDHANA BROILER - API & UTILITIES =====
const API_BASE = 'http://localhost:5000/api';

// ===== API =====
const api = {
  getToken: () => localStorage.getItem('ab_token'),

  headers() {
    const token = this.getToken();
    return {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    };
  },

  async request(method, endpoint, body = null) {
    try {
      const opts = { method, headers: this.headers() };
      if (body) opts.body = JSON.stringify(body);
      const res = await fetch(`${API_BASE}${endpoint}`, opts);
      const data = await res.json();
      if (res.status === 401) {
        localStorage.removeItem('ab_token');
        localStorage.removeItem('ab_user');
        window.location.href = '/login.html';
        return;
      }
      return data;
    } catch (err) {
      console.error('API Error:', err);
      toast('Koneksi ke server gagal. Pastikan backend berjalan.', 'error');
      throw err;
    }
  },

  get: (endpoint) => api.request('GET', endpoint),
  post: (endpoint, body) => api.request('POST', endpoint, body),
  put: (endpoint, body) => api.request('PUT', endpoint, body),
  delete: (endpoint) => api.request('DELETE', endpoint),
};

// ===== AUTH =====
const auth = {
  user: () => {
    const u = localStorage.getItem('ab_user');
    return u ? JSON.parse(u) : null;
  },
  isLoggedIn: () => !!localStorage.getItem('ab_token'),
  logout() {
    localStorage.removeItem('ab_token');
    localStorage.removeItem('ab_user');
    window.location.href = '/login.html';
  },
  requireAuth() {
    if (!this.isLoggedIn()) {
      window.location.href = '/login.html';
    }
  }
};

// ===== TOAST =====
function toast(message, type = 'success', duration = 3000) {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    document.body.appendChild(container);
  }
  const el = document.createElement('div');
  const icons = { success: '✅', error: '❌', warning: '⚠️' };
  el.className = `toast toast-${type}`;
  el.innerHTML = `<span>${icons[type] || '📢'}</span><span>${message}</span>`;
  container.appendChild(el);
  setTimeout(() => { el.style.opacity = '0'; setTimeout(() => el.remove(), 300); }, duration);
}

// ===== FORMAT UTILS =====
function formatRupiah(amount) {
  if (!amount && amount !== 0) return '-';
  return 'Rp ' + Number(amount).toLocaleString('id-ID');
}

function formatDate(dateStr) {
  if (!dateStr) return '-';
  const d = new Date(dateStr);
  return d.toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' });
}

function formatDateInput(dateStr) {
  if (!dateStr) return '';
  return dateStr.split('T')[0];
}

function todayDate() {
  return new Date().toISOString().split('T')[0];
}

// ===== MODAL =====
function showModal(id) {
  document.getElementById(id).style.display = 'flex';
}

function hideModal(id) {
  document.getElementById(id).style.display = 'none';
}

function createModal(id, title, bodyHTML, size = '') {
  const existing = document.getElementById(id);
  if (existing) existing.remove();

  const modal = document.createElement('div');
  modal.id = id;
  modal.className = 'modal-overlay';
  modal.style.display = 'none';
  modal.innerHTML = `
    <div class="modal ${size}">
      <div class="modal-header">
        <h3 class="modal-title">${title}</h3>
        <button class="modal-close" onclick="hideModal('${id}')">✕</button>
      </div>
      <div class="modal-body">${bodyHTML}</div>
    </div>
  `;
  modal.addEventListener('click', (e) => { if (e.target === modal) hideModal(id); });
  document.body.appendChild(modal);
  return modal;
}

// ===== SIDEBAR NAVIGATION =====
function initSidebar() {
  const user = auth.user();
  if (!user) return;

  const avatar = user.nama_lengkap ? user.nama_lengkap[0].toUpperCase() : 'U';
  document.querySelectorAll('.user-avatar').forEach(el => el.textContent = avatar);
  document.querySelectorAll('.user-name').forEach(el => el.textContent = user.nama_lengkap || user.username);
  document.querySelectorAll('.user-role').forEach(el => el.textContent = user.role === 'owner' ? '👑 Owner' : '👤 Staff');

  // Set active nav
  const currentPage = window.location.pathname.split('/').pop() || 'dashboard.html';
  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.remove('active');
    const href = el.getAttribute('href') || '';
    if (href && currentPage.includes(href.replace('.html',''))) {
      el.classList.add('active');
    }
  });
}

// ===== CONFIRM DIALOG =====
function confirmDialog(message, onConfirm) {
  const id = 'confirm-modal-' + Date.now();
  createModal(id, 'Konfirmasi', `
    <p style="color:var(--gray-600);margin-bottom:20px;">${message}</p>
    <div style="display:flex;justify-content:flex-end;gap:10px;">
      <button class="btn btn-secondary" onclick="hideModal('${id}')">Batal</button>
      <button class="btn btn-danger" id="${id}-confirm">Hapus</button>
    </div>
  `);
  showModal(id);
  document.getElementById(`${id}-confirm`).onclick = () => {
    hideModal(id);
    onConfirm();
  };
}

// ===== INIT =====
document.addEventListener('DOMContentLoaded', () => {
  if (!window.location.pathname.includes('login')) {
    auth.requireAuth();
    initSidebar();
  }

  // Set today's date in header
  const dateEl = document.querySelector('.header-date');
  if (dateEl) {
    dateEl.textContent = new Date().toLocaleDateString('id-ID', {
      weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
    });
  }

  // Logout buttons
  document.querySelectorAll('.btn-logout, [data-logout]').forEach(btn => {
    btn.addEventListener('click', () => auth.logout());
  });
});
