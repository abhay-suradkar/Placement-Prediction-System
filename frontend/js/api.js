// API Configuration
const API_BASE = 'http://localhost:8000';

// Token Management
const Auth = {
  getToken: () => localStorage.getItem('pps_token'),
  getUser: () => {
    const u = localStorage.getItem('pps_user');
    return u ? JSON.parse(u) : null;
  },
  setSession: (token, user) => {
    localStorage.setItem('pps_token', token);
    localStorage.setItem('pps_user', JSON.stringify(user));
  },
  clear: () => {
    localStorage.removeItem('pps_token');
    localStorage.removeItem('pps_user');
  },
  isLoggedIn: () => !!localStorage.getItem('pps_token'),
  requireStudent: () => {
    const u = Auth.getUser();
    if (!u || u.role !== 'student') {
      window.location.href = '/frontend/index.html';
    }
  },
  requireAdmin: () => {
    const u = Auth.getUser();
    if (!u || u.role !== 'admin') {
      window.location.href = '/frontend/pages/admin-login.html';
    }
  }
};

// Fetch Wrapper
async function apiCall(method, endpoint, body = null, auth = true) {
  const headers = { 'Content-Type': 'application/json' };
  if (auth) {
    const token = Auth.getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;
  }
  const config = { method, headers };
  if (body) config.body = JSON.stringify(body);

  try {
    const res = await fetch(`${API_BASE}${endpoint}`, config);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Request failed');
    return data;
  } catch (err) {
    if (err.message === 'Failed to fetch') {
      throw new Error('Cannot connect to server. Make sure the backend is running on port 8000.');
    }
    throw err;
  }
}

// Toast Notifications
function showToast(message, type = 'info') {
  const existing = document.querySelector('.toast');
  if (existing) existing.remove();

  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span style="font-size:20px">${icons[type]}</span><span>${message}</span>`;
  document.body.appendChild(toast);

  requestAnimationFrame(() => toast.classList.add('show'));
  setTimeout(() => {
    toast.classList.remove('show');
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// Format helpers
function formatDate(dateStr) {
  if (!dateStr) return '—';
  return new Date(dateStr).toLocaleDateString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit'
  });
}

function formatPercent(val) {
  return `${(val * 100).toFixed(1)}%`;
}

function getInitials(name) {
  return name ? name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2) : '?';
}

function getProbColor(prob) {
  if (prob >= 70) return 'var(--success)';
  if (prob >= 50) return 'var(--warning)';
  return 'var(--danger)';
}

// Set user info in sidebar
function renderSidebarUser() {
  const user = Auth.getUser();
  if (!user) return;
  const nameEl = document.getElementById('sidebar-name');
  const roleEl = document.getElementById('sidebar-role');
  const avatarEl = document.getElementById('sidebar-avatar');
  if (nameEl) nameEl.textContent = user.name || user.username || 'User';
  if (roleEl) roleEl.textContent = user.role;
  if (avatarEl) avatarEl.textContent = getInitials(user.name || user.username || 'U');
}

// Logout
function logout() {
  Auth.clear();
  window.location.href = '../index.html';
}

// Active nav
function setActiveNav(id) {
  document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
  const el = document.getElementById(id);
  if (el) el.classList.add('active');
}

// Button loading state
function setLoading(btn, loading) {
  if (loading) {
    btn.dataset.originalText = btn.innerHTML;
    btn.innerHTML = `<span class="spinner"></span> Loading...`;
    btn.disabled = true;
  } else {
    btn.innerHTML = btn.dataset.originalText;
    btn.disabled = false;
  }
}
