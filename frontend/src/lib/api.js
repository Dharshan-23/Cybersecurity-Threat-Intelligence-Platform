const request = async (path, options = {}) => {
  const response = await fetch(`/api${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || 'Request failed');
  }

  return response.json();
};

export const api = {
  analyzeText: (text) => request('/analyze', { method: 'POST', body: JSON.stringify({ text }) }),
  analyzeLogs: (logs) => request('/logs', { method: 'POST', body: JSON.stringify({ logs }) }),
  getFeed: () => request('/feed'),
  getAlerts: () => request('/alerts'),
  recommend: (payload) => request('/recommend', { method: 'POST', body: JSON.stringify(payload) }),
  chat: (text) => request('/chat', { method: 'POST', body: JSON.stringify({ text }) }),
};
