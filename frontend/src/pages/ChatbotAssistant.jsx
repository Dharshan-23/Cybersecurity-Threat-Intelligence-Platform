import { useState } from 'react';
import { SectionCard } from '../components/SectionCard';
import { api } from '../lib/api';

const starterMessages = [
  { role: 'assistant', content: 'Ask me things like "Is this phishing?" or "Explain ransomware".' },
];

export function ChatbotAssistant() {
  const [messages, setMessages] = useState(starterMessages);
  const [input, setInput] = useState('Explain ransomware');
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input.trim()) return;
    const nextMessages = [...messages, { role: 'user', content: input }];
    setMessages(nextMessages);
    setLoading(true);
    try {
      const reply = await api.chat(input);
      setMessages([...nextMessages, { role: 'assistant', content: reply.answer }]);
      setInput('');
    } catch (error) {
      setMessages([...nextMessages, { role: 'assistant', content: 'The assistant is unavailable until the backend is running.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <SectionCard title="Chatbot Assistant" subtitle="NLP Security Copilot">
      <div className="chat-shell">
        <div className="chat-log">
          {messages.map((message, index) => (
            <div key={`${message.role}-${index}`} className={`chat-bubble ${message.role}`}>
              <span>{message.role === 'assistant' ? 'AI Analyst' : 'You'}</span>
              <p>{message.content}</p>
            </div>
          ))}
        </div>
        <div className="chat-input-row">
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Ask about phishing, ransomware, or paste suspicious text..."
          />
          <button className="primary-btn" onClick={sendMessage} disabled={loading}>
            {loading ? 'Thinking...' : 'Send'}
          </button>
        </div>
      </div>
    </SectionCard>
  );
}
