import api from "./api";

export async function getMyProfile() {
  const { data } = await api.get("/profile");
  return data;
}

export async function saveProfile(payload) {
  const { data } = await api.put("/profile", payload);
  return data;
}

export async function processProfileWithAi() {
  const { data } = await api.post("/profile/process-ai");
  return data;
}

export async function reindexProfile() {
  const { data } = await api.post("/profile/reindex");
  return data;
}
