const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');
const chatHistory = document.getElementById('chat-history');
const reminderList = document.getElementById('reminder-list');

// Add a message to the chat
function addMessage(text, sender) {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', sender);

    const contentDiv = document.createElement('div');
    contentDiv.classList.add('message-content');

    if (sender === 'bot') {
        // Simple markdown parsing can go here if needed, for now text
        contentDiv.textContent = text;
    } else {
        contentDiv.textContent = text;
    }

    messageDiv.appendChild(contentDiv);
    chatHistory.appendChild(messageDiv);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

// Add typing indicator
function showTyping() {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', 'bot', 'typing');
    messageDiv.id = 'typing-indicator';

    const contentDiv = document.createElement('div');
    contentDiv.classList.add('message-content', 'typing-indicator');
    contentDiv.innerHTML = '<span></span><span></span><span></span>';

    messageDiv.appendChild(contentDiv);
    chatHistory.appendChild(messageDiv);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

function removeTyping() {
    const typing = document.getElementById('typing-indicator');
    if (typing) typing.remove();
}

async function sendMessage(text) {
    addMessage(text, 'user');
    userInput.value = '';
    showTyping();

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: text }),
        });

        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();
        removeTyping();
        addMessage(data.response, 'bot');

        // Refresh reminders if any
        if (data.reminders_updated) {
            fetchReminders();
        }
    } catch (error) {
        removeTyping();
        addMessage("Error: Could not connect to the offline server.", 'system');
        console.error('Error:', error);
    }
}

async function fetchReminders() {
    try {
        const response = await fetch('/reminders');
        const data = await response.json();
        updateRemindersList(data);
    } catch (error) {
        console.error("Failed to fetch reminders", error);
    }
}

function updateRemindersList(reminders) {
    reminderList.innerHTML = '';
    if (reminders.length === 0) {
        reminderList.innerHTML = '<div class="empty-state">No active reminders</div>';
        return;
    }

    reminders.forEach(rem => {
        const div = document.createElement('div');
        div.classList.add('reminder-item');

        const text = document.createElement('div');
        text.textContent = rem.task;

        const time = document.createElement('div');
        time.classList.add('reminder-time');
        time.textContent = new Date(rem.time).toLocaleString();

        div.appendChild(text);
        div.appendChild(time);
        reminderList.appendChild(div);
    });
}

chatForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const text = userInput.value.trim();
    if (text) {
        sendMessage(text);
    }
});

// Initial fetch
fetchReminders();

// Poll for reminders every 30 seconds to update UI (optional)
setInterval(fetchReminders, 30000);
