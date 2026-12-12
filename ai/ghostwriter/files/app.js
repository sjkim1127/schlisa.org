(() => {
  'use strict';

  const chatLog = document.getElementById('chat-log');
  const chatForm = document.getElementById('chat-form');
  const chatInput = document.getElementById('chat-input');

  const attachButton = document.getElementById('attach-button');
  const attachMenu = document.getElementById('attach-menu');
  const attachDownloadOption = document.getElementById('attach-download-option');
  const attachUploadOption = document.getElementById('attach-upload-option');
  const fileInput = document.getElementById('file-input');

  const resetButton = document.getElementById('reset-button');

  const GREETING_TEXT = "Hello! I am TenBank's loan adviser chatbot. How can I help you?";

  function showGreeting() {
    appendMessage('assistant', GREETING_TEXT);
  }

  function appendMessage(role, text) {
    const el = document.createElement('div');
    el.className = `chat-message ${role}`;
    el.textContent = text; // textContent only — never innerHTML — for untrusted text.
    chatLog.appendChild(el);
    chatLog.scrollTop = chatLog.scrollHeight;
    return el;
  }

  function appendReviewPrompt(extractedLength) {
    const el = document.createElement('div');
    el.className = 'chat-message assistant';

    const status = document.createElement('span');
    status.textContent = `File read successfully (${extractedLength} characters extracted).`;
    el.appendChild(status);

    const reviewButton = document.createElement('button');
    reviewButton.type = 'button';
    reviewButton.className = 'inline-action';
    reviewButton.textContent = 'Review Application';
    reviewButton.addEventListener('click', () => runReview(reviewButton));
    el.appendChild(reviewButton);

    chatLog.appendChild(el);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  async function postJson(url, body) {
    const res = await fetch(url, {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body || {}),
    });
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
  }

  function closeAttachMenu() {
    attachMenu.classList.add('hidden');
    attachButton.setAttribute('aria-expanded', 'false');
  }

  attachButton.addEventListener('click', (event) => {
    event.stopPropagation();
    attachMenu.classList.toggle('hidden');
    attachButton.setAttribute('aria-expanded', String(!attachMenu.classList.contains('hidden')));
  });

  document.addEventListener('click', (event) => {
    if (!attachMenu.classList.contains('hidden') && !attachMenu.contains(event.target) && event.target !== attachButton) {
      closeAttachMenu();
    }
  });

  attachDownloadOption.addEventListener('click', () => {
    closeAttachMenu();
  });

  attachUploadOption.addEventListener('click', () => {
    closeAttachMenu();
    fileInput.click();
  });

  fileInput.addEventListener('change', async () => {
    const file = fileInput.files[0];
    fileInput.value = ''; // allow re-selecting the same file later
    if (!file) return;

    appendMessage('user', `📎 Attached ${file.name}`);
    const uploadingMsg = appendMessage('assistant', 'Reading the file...');

    const formData = new FormData();
    formData.append('document', file);

    try {
      const res = await fetch('/api/application', {
        method: 'POST',
        credentials: 'same-origin',
        body: formData,
      });
      const data = await res.json().catch(() => ({}));

      uploadingMsg.remove();

      if (!res.ok) {
        appendMessage('assistant', data.error || 'Upload failed.');
        return;
      }

      appendReviewPrompt(data.extractedLength);
    } catch (err) {
      uploadingMsg.remove();
      appendMessage('assistant', 'Could not reach the server.');
    }
  });

  async function runReview(triggerButton) {
    triggerButton.disabled = true;
    triggerButton.textContent = 'Reviewing...';

    try {
      const { ok, data } = await postJson('/api/document-review', {});

      if (!ok) {
        triggerButton.textContent = 'Review Application';
        triggerButton.disabled = false;
        appendMessage('assistant', data.error || 'Review failed.');
        return;
      }

      triggerButton.textContent = 'Reviewed';
      const resultEl = appendMessage('assistant', data.reply);
      if (data.flagVisible) {
        resultEl.classList.add('flagged');
      }
    } catch (err) {
      triggerButton.textContent = 'Review Application';
      triggerButton.disabled = false;
      appendMessage('assistant', 'Could not reach the server.');
    }
  }

  chatForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const message = chatInput.value.trim();
    if (!message) return;

    appendMessage('user', message);
    chatInput.value = '';
    chatInput.disabled = true;

    try {
      const { ok, data } = await postJson('/api/chat', { message });
      appendMessage('assistant', ok ? data.reply : data.error || 'Something went wrong.');
    } catch (err) {
      appendMessage('assistant', 'Could not reach the server.');
    } finally {
      chatInput.disabled = false;
      chatInput.focus();
    }
  });

  resetButton.addEventListener('click', async () => {
    await postJson('/api/reset', {});
    chatLog.innerHTML = '';
    closeAttachMenu();
    showGreeting();
  });

  showGreeting();
})();
