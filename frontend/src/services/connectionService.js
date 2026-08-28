import api from "./api";

export async function sendConnectionRequest(receiverId) {
  const { data } = await api.post("/connections", { receiverId });
  return data;
}

export async function getConnectionsAndRequests() {
  const { data } = await api.get("/connections");
  return data;
}

export async function acceptRequest(requestId) {
  const { data } = await api.post(`/connections/${requestId}/accept`);
  return data;
}

export async function declineRequest(requestId) {
  const { data } = await api.post(`/connections/${requestId}/decline`);
  return data;
}

export async function cancelRequest(requestId) {
  const { data } = await api.post(`/connections/${requestId}/cancel`);
  return data;
}
