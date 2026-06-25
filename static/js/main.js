/* ═══════════════════════════════════════════════════════════════════════════
   SocialSpace — main.js
   ═══════════════════════════════════════════════════════════════════════════ */

const CSRF = () => document.cookie.match(/csrftoken=([^;]+)/)?.[1] || '';

const ajax = (url, method = 'POST', data = {}) =>
  fetch(url, {
    method,
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': CSRF(),
      'X-Requested-With': 'XMLHttpRequest',
    },
    body: method !== 'GET' ? JSON.stringify(data) : undefined,
  }).then(r => r.json());

/* ── Dark Mode ─────────────────────────────────────────────────────────────── */
function applyDarkMode(enabled) {
  document.body.classList.toggle('dark-mode', enabled);
  const btn = document.getElementById('darkToggle');
  if (btn) btn.innerHTML = enabled
    ? '<span>☀️</span> Light'
    : '<span>🌙</span> Dark';
}

document.addEventListener('DOMContentLoaded', () => {
  // Apply initial dark mode from body data attribute set by Django
  const isDark = document.body.dataset.darkMode === 'true';
  applyDarkMode(isDark);
});

function toggleDarkMode() {
  ajax('/toggle-dark-mode/').then(data => applyDarkMode(data.dark_mode));
}

/* ── Like Toggle ───────────────────────────────────────────────────────────── */
function toggleLike(btn, postId) {
  ajax(`/post/${postId}/like/`).then(data => {
    const icon  = btn.querySelector('.like-icon');
    const count = btn.querySelector('.like-count');
    if (icon)  icon.textContent  = data.liked ? '❤️' : '🤍';
    if (count) count.textContent = data.likes_count;
    btn.classList.toggle('liked', data.liked);
    // Animate
    btn.style.transform = 'scale(1.3)';
    setTimeout(() => btn.style.transform = '', 200);
  });
}

/* ── Save Toggle ───────────────────────────────────────────────────────────── */
function toggleSave(btn, postId) {
  ajax(`/post/${postId}/save/`).then(data => {
    const icon = btn.querySelector('.save-icon');
    if (icon) icon.textContent = data.saved ? '🔖' : '📄';
    btn.classList.toggle('saved', data.saved);
    showToast(data.saved ? 'Post saved!' : 'Post unsaved');
  });
}

/* ── Follow Toggle ─────────────────────────────────────────────────────────── */
function toggleFollow(btn, username) {
  ajax(`/follow/${username}/`).then(data => {
    if (data.error) { showToast(data.error, 'error'); return; }
    btn.textContent       = data.following ? 'Following ✓' : 'Follow';
    btn.dataset.following = data.following;
    btn.classList.toggle('unfollow', data.following);
    // Update follower count if present
    const countEl = document.getElementById(`followers-count-${username}`);
    if (countEl) countEl.textContent = data.followers_count;
    showToast(data.following ? `Following!` : `Unfollowed`);
  });
}

/* ── AJAX Comment Submit ───────────────────────────────────────────────────── */
function submitComment(form, postId) {
  const input = form.querySelector('input[name="content"]');
  const content = input.value.trim();
  if (!content) return;

  const formData = new FormData(form);
  fetch(`/post/${postId}/comment/`, {
    method: 'POST',
    headers: {
      'X-CSRFToken': CSRF(),
      'X-Requested-With': 'XMLHttpRequest',
    },
    body: formData,
  })
  .then(r => r.json())
  .then(data => {
    if (!data.success) return;
    input.value = '';

    // Build new comment DOM
    const list = document.getElementById(`comments-list-${postId}`);
    if (list) {
      const initials = data.author.slice(0, 2).toUpperCase();
      const avatarHtml = data.avatar
        ? `<img src="${data.avatar}" class="avatar avatar-sm" alt="">`
        : `<span class="avatar-placeholder avatar-sm">${initials}</span>`;

      const html = `
        <div class="comment-item" id="comment-${data.comment_id}">
          <a href="/profile/${data.author}/">${avatarHtml}</a>
          <div class="comment-bubble">
            <a class="comment-author" href="/profile/${data.author}/">${data.author}</a>
            <p class="comment-text">${escapeHtml(data.content)}</p>
            <span class="comment-meta">${data.created_at}</span>
          </div>
        </div>`;
      list.insertAdjacentHTML('beforeend', html);
    }

    // Update count badge
    const countEl = document.getElementById(`comments-count-${postId}`);
    if (countEl) countEl.textContent = data.comments_count;
  })
  .catch(err => console.error('Comment error:', err));
}

/* ── Delete Comment ────────────────────────────────────────────────────────── */
function deleteComment(commentId) {
  if (!confirm('Delete this comment?')) return;
  ajax(`/comment/${commentId}/delete/`).then(data => {
    if (data.success) {
      document.getElementById(`comment-${commentId}`)?.remove();
    }
  });
}

/* ── Toast Notifications ───────────────────────────────────────────────────── */
function showToast(message, type = 'info') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.style.cssText =
      'position:fixed;bottom:1.5rem;left:50%;transform:translateX(-50%);z-index:9999;display:flex;flex-direction:column;gap:.4rem;pointer-events:none;';
    document.body.appendChild(container);
  }
  const icons = { info: 'ℹ️', success: '✅', error: '❌', warning: '⚠️' };
  const toast = document.createElement('div');
  toast.className = `ss-alert ss-alert-${type === 'error' ? 'error' : type === 'success' ? 'success' : 'info'}`;
  toast.style.cssText = 'min-width:220px;max-width:340px;pointer-events:auto;';
  toast.innerHTML = `<span>${icons[type] || ''}</span>${escapeHtml(message)}`;
  container.appendChild(toast);
  setTimeout(() => toast.style.opacity = '0', 2500);
  setTimeout(() => toast.remove(), 3000);
}

/* ── Character Counter ─────────────────────────────────────────────────────── */
function initCharCounter(textarea, counterId, max = 2000) {
  const counter = document.getElementById(counterId);
  if (!textarea || !counter) return;
  const update = () => {
    const remaining = max - textarea.value.length;
    counter.textContent = `${remaining} chars remaining`;
    counter.className = 'char-counter ' +
      (remaining < 50 ? 'danger' : remaining < 200 ? 'warning' : '');
  };
  textarea.addEventListener('input', update);
  update();
}

/* ── Image Lightbox ────────────────────────────────────────────────────────── */
function openImage(src) {
  let modal = document.getElementById('imgModal');
  if (!modal) {
    modal = document.createElement('div');
    modal.id = 'imgModal';
    modal.innerHTML = `
      <div style="position:fixed;inset:0;background:rgba(0,0,0,.85);z-index:9998;display:flex;align-items:center;justify-content:center;cursor:zoom-out;"
           onclick="this.parentElement.remove()">
        <img src="" id="imgModalSrc" style="max-width:92vw;max-height:90vh;object-fit:contain;border-radius:12px;box-shadow:0 8px 40px rgba(0,0,0,.6);">
      </div>`;
    document.body.appendChild(modal);
  }
  document.getElementById('imgModalSrc').src = src;
  modal.style.display = 'block';
}

/* ── Auto-dismiss alerts ───────────────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.ss-alert[data-autohide]').forEach(el => {
    setTimeout(() => {
      el.style.opacity = '0';
      el.style.transition = 'opacity .5s';
      setTimeout(() => el.remove(), 500);
    }, 4000);
  });

  // Char counter on post textarea
  const postTextarea = document.getElementById('id_content');
  if (postTextarea) initCharCounter(postTextarea, 'postCharCounter', 2000);

  // Comment form AJAX
  document.querySelectorAll('.comment-form').forEach(form => {
    form.addEventListener('submit', e => {
      e.preventDefault();
      submitComment(form, form.dataset.postId);
    });
  });
});

/* ── Toggle Comments Visibility ────────────────────────────────────────────── */
function toggleComments(postId) {
  const section = document.getElementById(`comments-section-${postId}`);
  if (section) {
    section.style.display = section.style.display === 'none' ? 'block' : 'none';
  }
}

/* ── Utility ───────────────────────────────────────────────────────────────── */
function escapeHtml(str) {
  const d = document.createElement('div');
  d.appendChild(document.createTextNode(str));
  return d.innerHTML;
}

function confirmAction(message) {
  return confirm(message || 'Are you sure?');
}
