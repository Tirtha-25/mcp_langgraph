document.addEventListener('DOMContentLoaded', () => {
    const chatContainer = document.getElementById('chat-container');
    const userInput = document.getElementById('user-input');
    const sendButton = document.getElementById('send-button');
    const themeToggle = document.getElementById('theme-toggle');

    let sessionId = Math.random().toString(36).substring(7);
    let theme = 'love';

    // Set theme
    themeToggle.addEventListener('click', () => {
        theme = theme === 'love' ? 'dark' : 'love';
        document.body.setAttribute('data-theme', theme);
        themeToggle.textContent = theme === 'love' ? '🌓' : '💖';
    });

    const appendMessage = (message, sender) => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender === 'user' ? 'user-message' : 'system-message'}`;

        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'avatar';
        avatarDiv.textContent = sender === 'user' ? '👤' : '💋';

        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = 'bubble';

        // Very basic simple markdown rendering for bold and pre/code
        let htmlMessage = message.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        htmlMessage = htmlMessage.replace(/`(.*?)`/g, '<code>$1</code>');
        htmlMessage = htmlMessage.replace(/\n/g, '<br>');
        bubbleDiv.innerHTML = htmlMessage;

        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(bubbleDiv);

        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
    };

    const addLoadingIndicator = () => {
        const messageDiv = document.createElement('div');
        messageDiv.id = 'loading-indicator';
        messageDiv.className = 'message system-message';

        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'avatar';
        avatarDiv.textContent = '💋';

        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = 'bubble';
        bubbleDiv.innerHTML = '<div class="typing-indicator"><span></span><span></span><span></span></div>';

        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(bubbleDiv);

        chatContainer.appendChild(messageDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        return messageDiv;
    };

    const sendMessage = async () => {
        const text = userInput.value.trim();
        if (!text) return;

        appendMessage(text, 'user');
        userInput.value = '';

        const loadingDiv = addLoadingIndicator();
        sendButton.disabled = true;

        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: sessionId, message: text })
            });

            if (!response.ok) throw new Error('Network response was not ok');

            const data = await response.json();

            chatContainer.removeChild(loadingDiv);

            if (data.error) {
                appendMessage(`❌ Error: ${data.error}`, 'system');
            } else {
                appendMessage(data.response, 'system');
            }
        } catch (error) {
            chatContainer.removeChild(loadingDiv);
            appendMessage(`❌ Connection error: ${error.message}`, 'system');
        } finally {
            sendButton.disabled = false;
            userInput.focus();
        }
    };

    sendButton.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
});
