import api from "./api";

export async function register(email, password) {
  const { data } = await api.post("/auth/register", { email, password });
  return data;
}

export async function uploadPhoto(photoBlob) {
  const formData = new FormData();
  formData.append("photo", photoBlob, "photo.jpg");
  const { data } = await api.post("/auth/photo", formData);
  return data;
}

export async function login(email, password, photoBlob) {
  const formData = new FormData();
  formData.append("email", email);
  formData.append("password", password);
  if (photoBlob) {
    formData.append("photo", photoBlob, "photo.jpg");
  }
  const { data } = await api.post("/auth/login", formData);
  return data;
}

export async function getCurrentUser() {
  const { data } = await api.get("/auth/me");
  return data;
}
