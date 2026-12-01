// Інтерактивний симулятор відповідей Telegram-бота
function sendSimulatedUserMessage(text) {
  const chatBody = document.getElementById('chatBody');
  if (!chatBody) return;

  // 1. Безпечно додаємо повідомлення користувача (захист від XSS)
  const userMsg = document.createElement('div');
  userMsg.className = 'message message-user';
  
  const userContent = document.createElement('div');
  userContent.className = 'message-content';
  userContent.textContent = text; // textContent екранує будь-які спецсимволи
  
  userMsg.appendChild(userContent);
  chatBody.appendChild(userMsg);

  // Автоскрол донизу
  chatBody.scrollTop = chatBody.scrollHeight;

  // 2. Імітація відповіді бота через 400мс
  setTimeout(() => {
    let botResponseText = '';

    if (text.includes('База знань')) {
      botResponseText = `
        <b>📚 База знань та регламенти ІДЕЙЛ:</b><br><br>
        🌐 <b>Wi-Fi:</b> <code>IDEIL_GUEST</code> (пароль: <code>ideil2026</code>)<br>
        🛠 <b>Git Flow:</b> PR робимо в гілку <code>develop</code>.<br>
        ⏰ <b>Графік:</b> 09:00 - 18:00 (обід 13:00-14:00)
      `;
    } else if (text.includes('Тимліди')) {
      botResponseText = `
        <b>👥 Контакти тимлідів:</b><br><br>
        🐍 <b>Python / Backend:</b> Олександр (@alex_dev)<br>
        ⚛️ <b>Frontend:</b> Максим (@max_frontend)<br>
        📱 <b>Mobile:</b> Дмитро (@dmitry_mobile)<br>
        🎨 <b>UI/UX Design:</b> Олена (@elena_design)
      `;
    } else if (text.includes('Подати') || text.includes('Day-off')) {
      botResponseText = `
        <b>📝 Оформлення заявки:</b><br><br>
        Ви обрали тип: <b>Day-off</b>.<br>
        Вкажіть дати (наприклад: <code>25.12 - 27.12</code>) та причину.<br>
        <i>Заявка автоматично надійде в чат PM-ів!</i> 🚀
      `;
    } else {
      // Фолбек, щоб бот не рендерив порожній блок
      botResponseText = `Отримано запит: <i>"${text}"</i>.<br>Скористайтеся меню нижче для вибору розділу.`;
    }

    const botMsg = document.createElement('div');
    botMsg.className = 'message message-bot';
    
    const botContent = document.createElement('div');
    botContent.className = 'message-content';
    botContent.innerHTML = botResponseText;
    
    botMsg.appendChild(botContent);
    chatBody.appendChild(botMsg);

    chatBody.scrollTop = chatBody.scrollHeight;
  }, 400);
}

// Зчитування тексту з поля введення (при натисканні Enter або кліку на кнопку)
const chatInput = document.getElementById('chatInput');
const sendMessageBtn = document.getElementById('sendMessageBtn');

function handleCustomSend() {
  if (!chatInput) return;
  const text = chatInput.value.trim();
  if (text !== '') {
    // Викликаємо ту саму функцію відправки (локальну або fetch до API)
    sendSimulatorMessage(text);
    chatInput.value = '';
  }
}

if (sendMessageBtn) {
  sendMessageBtn.addEventListener('click', handleCustomSend);
}

if (chatInput) {
  chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleCustomSend();
    }
  });
}
