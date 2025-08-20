/* JoinX small enhancements
   - CSRF helper for fetch()
   - Auto-hide Django messages
   - Image preview on file inputs
   - Progressive enhancement for Like button (AJAX)
   - Resilient WebSocket reconnect for chat
*/

(function () {
  // ---- CSRF helpers (from Django docs) ----
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
  const csrftoken = getCookie('csrftoken');

  // ---- Auto-hide flash messages after 3s ----
  const alerts = document.querySelectorAll('.alert');
  if (alerts.length) {
    setTimeout(() => {
      alerts.forEach(el => {
        el.classList.add('jx-fade-out');
        setTimeout(() => el.remove(), 800);
      });
    }, 3000);
  }

  // ---- Image preview for file inputs (posts + avatar) ----
  function wirePreview(selector, previewSelector) {
    const input = document.querySelector(selector);
    const preview = document.querySelector(previewSelector);
    if (!input || !preview) return;
    input.addEventListener('change', () => {
      const f = input.files && input.files[0];
      if (!f) { preview.style.display = 'none'; return; }
      const reader = new FileReader();
      reader.onload = e => {
        preview.src = e.target.result;
        preview.style.display = 'block';
      };
      reader.readAsDataURL(f);
    });
  }
  // common ids you can add to your forms:
  wirePreview('#id_image', '#post-image-preview');   // posts/create.html
  wirePreview('#id_avatar', '#avatar-image-preview'); // accounts/profile_edit.html

  // ---- Progressive Like toggle (works with the existing link) ----
  document.addEventListener('click', async (e) => {
    const a = e.target.closest('a[data-like]');
    if (!a) return;
    e.preventDefault();
    try {
      const res = await fetch(a.href, { method: 'POST', headers: { 'X-CSRFToken': csrftoken }});
      if (res.ok) {
        // naive update: flip the count in button label if present
        const m = a.textContent.match(/\((\d+)\)/);
        if (m) {
          let count = parseInt(m[1], 10);
          // If server unliked, count might not change; we can't know without API.
          // Simple heuristic: toggle +1/-1 visually.
          if (a.dataset.liked === '1') { count = Math.max(0, count - 1); a.dataset.liked = '0'; }
          else { count = count + 1; a.dataset.liked = '1'; }
          a.textContent = a.textContent.replace(/\(\d+\)/, `(${count})`);
        }
      } else {
        window.location.href = a.href; // fallback to server redirect
      }
    } catch (_) {
      window.location.href = a.href;
    }
  });

  // ---- Chat: make the basic template more resilient ----
  // If the page defines window.JOINX_CHAT (set in chat.html), we’ll handle reconnects.
  if (window.JOINX_CHAT && window.JOINX_CHAT.wsUrl) {
    const log = document.getElementById('chat-log');
    const input = document.getElementById('chat-message-input');
    const sendBtn = document.getElementById('chat-message-send');

    let socket = null;
    let retries = 0;

    function addMsg(text, who) {
      if (!log) return;
      const el = document.createElement('div');
      el.className = `msg ${who}`;
      el.textContent = text;
      log.appendChild(el);
      log.scrollTop = log.scrollHeight;
    }

    function connect() {
      socket = new WebSocket(window.JOINX_CHAT.wsUrl);
      socket.onopen = () => { retries = 0; };
      socket.onmessage = (e) => {
        try {
          const data = JSON.parse(e.data);
          addMsg(`${data.sender}: ${data.message}`, 'them');
        } catch {
          addMsg(e.data, 'them');
        }
      };
      socket.onclose = () => {
        // exponential backoff up to ~10s
        const wait = Math.min(10000, 500 * Math.pow(2, retries++));
        setTimeout(connect, wait);
      };
    }
    connect();

    if (sendBtn && input) {
      const send = () => {
        const msg = input.value.trim();
        if (!msg || !socket || socket.readyState !== 1) return;
        socket.send(JSON.stringify({ message: msg }));
        addMsg(`You: ${msg}`, 'me');
        input.value = '';
      };
      sendBtn.addEventListener('click', send);
      input.addEventListener('keydown', (e) => { if (e.key === 'Enter') send(); });
    }
  }
})();
