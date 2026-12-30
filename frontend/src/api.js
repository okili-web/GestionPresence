const API = "http://127.0.0.1:8000/api";

export async function startCamera(videoEl) {
  const stream = await navigator.mediaDevices.getUserMedia({
    video: { width: 640, height: 480, facingMode: "user" },
  });
  videoEl.srcObject = stream;
  await videoEl.play();
}

export function capture(videoEl) {
  const canvas = document.createElement("canvas");
  canvas.width = videoEl.videoWidth;
  canvas.height = videoEl.videoHeight;
  canvas.getContext("2d").drawImage(videoEl, 0, 0);
  return new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.9));
}

export async function recognize(blob, kioskKey) {
  const form = new FormData();
  form.append("image", blob, "capture.jpg");
  const res = await fetch(`${API}/kiosk/recognize/`, {
    method: "POST",
    headers: { "X-Kiosk-Key": kioskKey },
    body: form,
  });
  return res.json();
}

export async function enrollFace(blob, memberId, accessToken) {
  const form = new FormData();
  form.append("image", blob, "capture.jpg");
  const res = await fetch(`${API}/members/${memberId}/enroll-face/`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}` },
    body: form,
  });
  return res.json();
}

export async function login(username, password) {
  const res = await fetch(`${API}/token/auth/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) throw new Error("Identifiants incorrects");
  const d = await res.json();
  localStorage.setItem("access", d.access);
  localStorage.setItem("refresh", d.refresh);
}

export function logout() {
  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
}

export const isLoggedIn = () => !!localStorage.getItem("refresh");

async function refreshAccess() {
  const refresh = localStorage.getItem("refresh");
  if (!refresh) return false;
  const res = await fetch(`${API}/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
  });
  if (!res.ok) { logout(); return false; }
  localStorage.setItem("access", (await res.json()).access);
  return true;
}

export async function apiGet(path) {
  const call = () =>
    fetch(`${API}${path}`, {
      headers: { Authorization: `Bearer ${localStorage.getItem("access")}` },
    });
  let res = await call();
    if (res.status === 401 && (await refreshAccess())) res = await call();
    if (res.status === 401) { logout(); throw new Error("Session expirée"); }
    if (!res.ok) {
        const e = await res.json().catch(() => ({}));
        throw new Error(e.non_field_errors?.[0] || "Identifiants incorrects");
    }
  return res.json();
}

export function stopCamera(videoEl) {
  const s = videoEl?.srcObject;
  if (s) s.getTracks().forEach((t) => t.stop());
  if (videoEl) videoEl.srcObject = null;
}