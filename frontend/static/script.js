const toggle = document.getElementById('chat-toggle');
const widget = document.getElementById('chat-widget');
const closeBtn = document.getElementById('chat-close');
const form = document.getElementById('chat-form');
const input = document.getElementById('chat-input');
const messages = document.getElementById('chat-messages');

const sessionId = localStorage.getItem('session_id') || crypto.randomUUID();
localStorage.setItem('session_id', sessionId);

toggle.addEventListener('click', () => widget.classList.toggle('hidden'));
closeBtn.addEventListener('click', () => widget.classList.add('hidden'));

function addMessage(text, sender) {
  const div = document.createElement('div');
  div.className = `message ${sender}`;
  div.textContent = text;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;

  addMessage(text, 'user');
  input.value = '';
  const loadingMsg = addMessage('Consultando la base de conocimiento...', 'bot');

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, session_id: sessionId })
    });

    // Remove loading message
    loadingMsg.remove();

    if (!res.ok) {
      // Handle non-200 responses (error from backend)
      let errorText = `Error del servidor (${res.status}).`;
      try {
        const errData = await res.json();
        if (errData.detail) {
          errorText = errData.detail;
        }
      } catch (_) {
        // Could not parse error JSON, use default message
      }
      addMessage(errorText, 'bot');
      return;
    }

    const data = await res.json();

    let answer = data.answer || 'No se pudo generar una respuesta.';
    if (data.used_tool) {
      answer += `\n\n🔧 Herramienta usada: ${data.used_tool}`;
    }
    addMessage(answer, 'bot');
  } catch (error) {
    loadingMsg.remove();
    addMessage(
      'No se pudo conectar con el servidor o hubo un error. '
      + 'Comprueba que el backend está en http://localhost:8000 y que OPENAI_API_KEY está en .env',
      'bot'
    );
  }
});
