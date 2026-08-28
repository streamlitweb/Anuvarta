import api from "./api";

export async function getTopMatches() {
  const { data } = await api.get("/matches");
  return data.matches;
}

export async function getMatchDetail(userId) {
  const { data } = await api.get(`/matches/${userId}`);
  return data;
}
