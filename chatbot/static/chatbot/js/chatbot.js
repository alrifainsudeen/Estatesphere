/* ============================================================
   EstateSphere Chatbot JS
   ============================================================ */
(function () {
  'use strict';

  /* ---- DOM refs ---- */
  const toggle      = document.getElementById('chatbot-toggle');
  const window_     = document.getElementById('chatbot-window');
  const messages    = document.getElementById('chatbot-messages');
  const input       = document.getElementById('chatbot-input');
  const sendBtn     = document.getElementById('chatbot-send');
  const clearBtn    = document.getElementById('chatbot-clear-btn');
  const typing      = document.getElementById('typing-indicator');
  const badge       = document.getElementById('chatbot-badge');
  const quickReplies= document.getElementById('quick-replies');

  if (!toggle || !window_) return;   // guard if template block missing

  /* ---- State ---- */
  let isOpen       = false;
  let isBusy       = false;
  let unread       = 0;
  let historyLoaded= false;

  /* ---- CSRF token ---- */
  function getCsrf() {
    const el = document.querySelector('[name=csrfmiddlewaretoken]');
    if (el) return el.value;
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : '';
  }

  /* ---- Toggle open / close ---- */
  toggle.addEventListener('click', () => {
    isOpen = !isOpen;
    toggle.classList.toggle('open', isOpen);
    window_.classList.toggle('open', isOpen);

    if (isOpen) {
      unread = 0;
      badge.style.display = 'none';
      if (!historyLoaded) loadHistory();
      setTimeout(() => input.focus(), 300);
    }
  });

  /* ---- Load history from server ---- */
  function loadHistory() {
    historyLoaded = true;
    fetch('/chat/history/', { credentials: 'same-origin' })
      .then(r => r.json())
      .then(data => {
        if (data.messages && data.messages.length > 0) {
          // Clear welcome card
          const wc = messages.querySelector('.welcome-card');
          if (wc) wc.closest('.chat-msg') && wc.closest('.chat-msg').remove();
          data.messages.forEach(m => appendBubble(m.sender, m.message, m.timestamp, false));
          scrollBottom();
        }
      })
      .catch(() => {});
  }

  /* ---- Append a message bubble ---- */
  function appendBubble(sender, text, time, animate = true) {
    const wrap = document.createElement('div');
    wrap.className = `chat-msg ${sender}-msg`;

    const timeStr = time || nowTime();

    if (sender === 'bot') {
      wrap.innerHTML = `
        <div class="bot-row">
          <div class="mini-avatar">🏠</div>
          <div class="bubble">${escapeHtml(text)}</div>
        </div>
        <span class="msg-time">${timeStr}</span>`;
    } else {
      wrap.innerHTML = `
        <div class="bubble">${escapeHtml(text)}</div>
        <span class="msg-time">${timeStr}</span>`;
    }

    messages.appendChild(wrap);
    if (animate) scrollBottom();
    return wrap;
  }

  /* ---- Show / hide typing indicator ---- */
  function showTyping() {
    typing.style.display = 'flex';
    scrollBottom();
  }
  function hideTyping() {
    typing.style.display = 'none';
  }

  /* ---- Send message ---- */
  function sendMessage() {
    const text = input.value.trim();
    if (!text || isBusy) return;

    // Hide quick replies after first message
    if (quickReplies) quickReplies.style.display = 'none';

    // Clear welcome card
    const wc = messages.querySelector('.welcome-card-wrap');
    if (wc) wc.remove();

    appendBubble('user', text);
    input.value = '';
    input.style.height = 'auto';
    isBusy = true;
    sendBtn.disabled = true;

    showTyping();

    fetch('/chat/', {
      method: 'POST',
      credentials: 'same-origin',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCsrf(),
      },
      body: JSON.stringify({ message: text }),
    })
      .then(r => r.json())
      .then(data => {
        hideTyping();
        if (data.reply) {
          appendBubble('bot', data.reply, data.timestamp);
          if (!isOpen) {
            unread++;
            badge.textContent = unread;
            badge.style.display = 'flex';
          }
        } else {
          appendBubble('bot', 'Sorry, something went wrong. Please try again.');
        }
      })
      .catch(() => {
        hideTyping();
        appendBubble('bot', 'Connection error. Please check your internet and try again.');
      })
      .finally(() => {
        isBusy = false;
        sendBtn.disabled = false;
        input.focus();
      });
  }

  /* ---- Clear chat ---- */
  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      if (!confirm('Clear chat history?')) return;
      fetch('/chat/clear/', {
        method: 'POST',
        credentials: 'same-origin',
        headers: { 'X-CSRFToken': getCsrf() },
      }).then(() => {
        messages.innerHTML = '';
        renderWelcome();
        if (quickReplies) quickReplies.style.display = 'flex';
        historyLoaded = false;
      });
    });
  }

  /* ---- Send button click ---- */
  sendBtn.addEventListener('click', sendMessage);

  /* ---- Enter key (Shift+Enter = newline) ---- */
  input.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  /* ---- Auto-grow textarea ---- */
  input.addEventListener('input', () => {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 100) + 'px';
  });

  /* ---- Quick reply buttons ---- */
  if (quickReplies) {
    quickReplies.querySelectorAll('.quick-reply-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        input.value = btn.textContent.trim();
        sendMessage();
      });
    });
  }

  /* ---- Welcome card ---- */
  function renderWelcome() {
    const wrap = document.createElement('div');
    wrap.className = 'chat-msg bot-msg welcome-card-wrap';
    wrap.innerHTML = `
      <div class="welcome-card">
        <div class="welcome-icon">🏡</div>
        <p><strong>Hi! I'm Esta, your EstateSphere assistant.</strong><br>
        Ask me about buying, renting, listing properties, or anything else!</p>
      </div>`;
    messages.appendChild(wrap);
  }

  /* ---- Helpers ---- */
  function scrollBottom() {
    requestAnimationFrame(() => {
      messages.scrollTop = messages.scrollHeight;
    });
  }

  function nowTime() {
    return new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });
  }

  function escapeHtml(text) {
    const d = document.createElement('div');
    d.textContent = text;
    // Convert newlines to <br> after escaping
    return d.innerHTML.replace(/\n/g, '<br>');
  }

  /* ---- Init: render welcome on fresh load ---- */
  renderWelcome();

})();
