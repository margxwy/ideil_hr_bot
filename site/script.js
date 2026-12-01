const API_URL = 'https://ideil-hr-bot.onrender.com/api/chat';
const sessionId = 'web_session_' + Math.random().toString(36).substr(2, 9);

const chatBody = document.getElementById('chatBody');
const chatControls = document.querySelector('.chat-controls');
const chatInput = document.getElementById('chatInput');
const sendMessageBtn = document.getElementById('sendMessageBtn');

// Універсальний рендеринг: створення нового повідомлення або редагування існуючого
function renderBotResponse(text, inlineButtons = [], targetElement = null) {
  if (!chatBody) return;

  // Якщо сервер дав прапор редагування — оновлюємо вміст існуючого повідомлення на місці
  if (targetElement) {
    targetElement.innerHTML = text.replace(/\n/g, '<br>');
    if (inlineButtons && inlineButtons.length > 0) {
      appendInlineButtons(targetElement, inlineButtons);
    }
    return;
  }

  // Інакше створюємо нове повідомлення від бота
  const msgDiv = document.createElement('div');
  msgDiv.className = 'message message-bot';
  
  const contentDiv = document.createElement('div');
  contentDiv.className = 'message-content';
  contentDiv.innerHTML = text.replace(/\n/g, '<br>');

  if (inlineButtons && inlineButtons.length > 0) {
    appendInlineButtons(contentDiv, inlineButtons);
  }

  msgDiv.appendChild(contentDiv);
  chatBody.appendChild(msgDiv);
  chatBody.scrollTop = chatBody.scrollHeight;
}

// Прикріплення Inline-кнопок до повідомлення бота
function appendInlineButtons(container, inlineButtons) {
  const inlineContainer = document.createElement('div');
  inlineContainer.className = 'inline-keyboard';

  inlineButtons.forEach(btnText => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'inline-btn';
    btn.textContent = btnText;
    // Клік по інлайн-кнопці завжди відправляється як callback для редагування цього блоку
    btn.onclick = () => sendSimulatorMessage(btnText, true, container);
    inlineContainer.appendChild(btn);
  });

  container.appendChild(inlineContainer);
}

// Повідомлення від користувача (зелений бабл праворуч)
function appendUserMessage(text) {
  const msgDiv = document.createElement('div');
  msgDiv.className = 'message message-user';
  const contentDiv = document.createElement('div');
  contentDiv.className = 'message-content';
  contentDiv.textContent = text;
  msgDiv.appendChild(contentDiv);
  chatBody.appendChild(msgDiv);
  chatBody.scrollTop = chatBody.scrollHeight;
}

// Оновлення нижніх Reply-кнопок
function updateChatButtons(buttons) {
  if (!chatControls) return;
  chatControls.innerHTML = '';

  buttons.forEach(btnText => {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'chat-btn';
    if (btnText.includes('Day-off') || btnText.includes('Подати')) {
      btn.classList.add('btn-accent');
    }
    btn.textContent = btnText;
    btn.onclick = () => sendSimulatorMessage(btnText, false);
    chatControls.appendChild(btn);
  });
}

function showTypingIndicator() {
  const typingDiv = document.createElement('div');
  typingDiv.id = 'typingIndicator';
  typingDiv.className = 'message message-bot';
  typingDiv.innerHTML = `<div class="message-content"><i>Бот друкує...</i></div>`;
  chatBody.appendChild(typingDiv);
  chatBody.scrollTop = chatBody.scrollHeight;
}

function removeTypingIndicator() {
  const typingDiv = document.getElementById('typingIndicator');
  if (typingDiv) typingDiv.remove();
}

// Єдина функція для роботи з API
async function sendSimulatorMessage(userText, isCallback = false, targetElement = null) {
  if (!userText.trim()) return;

  // Якщо це натискання звичайної кнопки чи введення з клавіатури — малюємо зелений бабл користувача
  if (!isCallback) {
    appendUserMessage(userText);
    showTypingIndicator();
  }

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ 
        message: userText, 
        session_id: sessionId, 
        is_callback: isCallback 
      })
    });

    if (!response.ok) throw new Error('API server error');

    const data = await response.json();
    removeTypingIndicator();

    if (data.reply) {
      // Якщо сервер відповів is_edit: true — редагуємо targetElement, інакше створюємо нове
      renderBotResponse(data.reply, data.inline_buttons || [], data.is_edit ? targetElement : null);
      if (data.buttons) updateChatButtons(data.buttons);
    }
  } catch (err) {
    removeTypingIndicator();
    console.error('API Error:', err);
  }
}

// Введення тексту через Input / Enter
function handleInputSend() {
  if (!chatInput) return;
  const val = chatInput.value.trim();
  if (val) {
    sendSimulatorMessage(val, false);
    chatInput.value = '';
  }
}

if (sendMessageBtn) sendMessageBtn.addEventListener('click', handleInputSend);
if (chatInput) {
  chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleInputSend();
    }
  });
}
