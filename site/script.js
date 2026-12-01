const API_URL = 'https://ideil-hr-bot.onrender.com/api/chat';
const sessionId = 'web_session_' + Math.random().toString(36).substr(2, 9);

const chatBody = document.getElementById('chatBody');
const chatControls = document.querySelector('.chat-controls');
const chatInput = document.getElementById('chatInput');
const sendMessageBtn = document.getElementById('sendMessageBtn');

// Додавання повідомлення у чат
function appendMessage(text, sender, inlineButtons = []) {
  if (!chatBody) return;

  const msgDiv = document.createElement('div');
  msgDiv.className = `message message-${sender}`;
  
  const contentDiv = document.createElement('div');
  contentDiv.className = 'message-content';
  contentDiv.innerHTML = text.replace(/\n/g, '<br>');

  // Якщо є inline-кнопки (прикріплені до повідомлення бота)
  if (inlineButtons && inlineButtons.length > 0) {
    const inlineContainer = document.createElement('div');
    inlineContainer.className = 'inline-keyboard';

    inlineButtons.forEach(btnText => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'inline-btn';
      btn.textContent = btnText;
      btn.onclick = () => sendSimulatorMessage(btnText);
      inlineContainer.appendChild(btn);
    });

    contentDiv.appendChild(inlineContainer);
  }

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
    btn.onclick = () => sendSimulatorMessage(btnText);
    chatControls.appendChild(btn);
  });
}

// Показ індикатора друку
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

// Головна функція відправки повідомлення (до API або локального фолбеку)
async function sendSimulatorMessage(userText) {
  if (!userText.trim()) return;

  appendMessage(userText, 'user');
  showTypingIndicator();

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: userText, session_id: sessionId })
    });

    if (!response.ok) throw new Error('API server error');

    const data = await response.json();
    removeTypingIndicator();

    if (data.reply) {
      appendMessage(data.reply, 'bot', data.inline_buttons || []);
      if (data.buttons) updateChatButtons(data.buttons);
    }
  } catch (err) {
    // Резервний локальний FSM-симулятор (якщо API на Render ще спить)
    removeTypingIndicator();
    handleLocalFallback(userText);
  }
}

// Локальна логіка (1-в-1 як у Telegram-боті)
let localStep = 'MAIN';
let tempDate = '';

function handleLocalFallback(text) {
  let reply = '';
  let buttons = ['📚 База знань', '👥 Тимліди та Стеки', '📝 Подати заявку'];
  let inlineButtons = [];

  if (text === 'Скасувати' || text === 'Назад у меню' || text === '/start') {
    localStep = 'MAIN';
    reply = 'Вітаю в IDEIL HR Bot! Оберіть необхідний розділ нижче:';
  } else if (text.includes('База знань')) {
    reply = '<b>📚 База знань та внутрішні регламенти ІДЕЙЛ</b>\n\nОбери потрібну категорію нижче, щоб отримати детальні інструкції:';
    inlineButtons = ['🏢 Офіс & Графік', '🛠 Git Flow & Стандарти', '📋 Дейлі & Трекінг часу', '🎓 Перші кроки стажиста'];
  } else if (text === '🏢 Офіс & Графік') {
    reply = '<b>🏢 Офіс & Графік роботи:</b>\n• Wi-Fi: <code>IDEIL_GUEST</code> (pass: <code>ideil2026</code>)\n• Робочі години: 09:00 - 18:00\n• Обідня перерва: 13:00 - 14:00';
  } else if (text === '🛠 Git Flow & Стандарти') {
    reply = '<b>🛠 Git Flow ІДЕЙЛ:</b>\n• PR робимо в гілку <code>develop</code>\n• Назва комітів: <code>feat: description</code> або <code>fix: bug description</code>';
  } else if (text.includes('Тимліди')) {
    reply = '<b>👥 Контакти тимлідів:</b>\n• Python / Backend: @alex_dev\n• Frontend: @max_frontend\n• Mobile: @dmitry_mobile\n• UI/UX Design: @elena_design';
  } else if (text.includes('Подати') || text.includes('Day-off')) {
    localStep = 'WAITING_DATE';
    reply = '<b>📝 Оформлення Day-off (Крок 1/2):</b>\nВкажіть дати відпочинку (наприклад: <code>25.12 - 27.12</code>):';
    buttons = ['Скасувати'];
  } else if (localStep === 'WAITING_DATE') {
    tempDate = text;
    localStep = 'WAITING_REASON';
    reply = `Вказано дати: <b>${text}</b>\n\n<b>Крок 2/2:</b> Вкажіть коротку причину відсутності:`;
    buttons = ['Скасувати'];
  } else if (localStep === 'WAITING_REASON') {
    localStep = 'MAIN';
    reply = `✅ <b>Заявку успішно оформлено!</b>\n\n────────────────────────\n📥 <b>Сповіщення в чаті HR / PM:</b>\n\n🔔 <b>[IDEIL HR BOT] Новий запит!</b>\n👤 <b>Заявник:</b> Веб-користувач\n📌 <b>Тип:</b> Day-off\n📅 <b>Дати:</b> <code>${tempDate}</code>\n💬 <b>Причина:</b> <i>${text}</i>\n⚙️ <b>Статус:</b> 🟡 <code>Очікує підтвердження PM</code>`;
  } else {
    reply = `Отримано запит: <i>"${text}"</i>. Оберіть необхідний розділ у меню нижче:`;
  }

  appendMessage(reply, 'bot', inlineButtons);
  updateChatButtons(buttons);
}

// Зчитування тексту з input (Enter та кнопка літачка)
function handleInputSend() {
  if (!chatInput) return;
  const val = chatInput.value.trim();
  if (val) {
    sendSimulatorMessage(val);
    chatInput.value = '';
  }
}

if (sendMessageBtn) {
  sendMessageBtn.addEventListener('click', handleInputSend);
}

if (chatInput) {
  chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleInputSend();
    }
  });
}
