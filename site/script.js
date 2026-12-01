// Інтерактивний симулятор відповідей Telegram-бота
function sendSimulatedUserMessage(text) {
  const chatBody = document.getElementById('chatBody');

  // 1. Додаємо повідомлення від користувача
  const userMsg = document.createElement('div');
  userMsg.className = 'message message-user';
  userMsg.innerHTML = `<div class="message-content">${text}</div>`;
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
    } else if (text.includes('Подати заявку')) {
      botResponseText = `
        <b>📝 Оформлення заявки:</b><br><br>
        Ви обрали тип: <b>Day-off</b>.<br>
        Вкажіть дати (наприклад: <code>25.11 - 27.11</code>) та причину.<br>
        <i>Заявка автоматично надійде в чат PM-ів!</i> 🚀
      `;
    }

    const botMsg = document.createElement('div');
    botMsg.className = 'message message-bot';
    botMsg.innerHTML = `<div class="message-content">${botResponseText}</div>`;
    chatBody.appendChild(botMsg);

    chatBody.scrollTop = chatBody.scrollHeight;
  }, 400);
}