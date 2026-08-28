import api from "./api";

export async function getMessages(connectionId) {
  const { data } = await api.get(`/chats/${connectionId}/messages`);
  return data;
}

export async function sendMessage(connectionId, content) {
  const { data } = await api.post(`/chats/${connectionId}/messages`, { content });
  return data;
}
