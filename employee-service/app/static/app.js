"use strict";

const byId = (id) => document.getElementById(id);
const form = byId("login-form");
const errorBox = byId("error");
const retry = byId("retry");
const accessCookie = "approval_access";
const cookieFlags = "; Path=/; SameSite=Lax" + (location.protocol === "https:" ? "; Secure" : "");

function accessToken() {
  const item = document.cookie.split("; ").find((value) => value.startsWith(accessCookie + "="));
  return item ? item.slice(accessCookie.length + 1) : "";
}

function storeToken(token = "", seconds = 0) {
  document.cookie = accessCookie + "=" + token + "; Max-Age=" + seconds + cookieFlags;
}

function show(view) {
  byId("loading").hidden = view !== "loading";
  byId("login-view").hidden = view !== "login";
  byId("profile-view").hidden = view !== "profile";
  errorBox.hidden = true;
  retry.hidden = true;
}

function report(message, allowRetry = false) {
  errorBox.textContent = message;
  errorBox.hidden = false;
  retry.hidden = !allowRetry;
}

async function request(path, options = {}) {
  return fetch(path, { credentials: "include", cache: "no-store", ...options });
}

function profileRequest(token) {
  return request("/employee/profile/me", { headers: { Authorization: "Bearer " + token } });
}

async function loadProfile() {
  show("loading");
  try {
    let token = accessToken();
    let profile = token ? await profileRequest(token) : null;
    if (!profile || profile.status === 401) {
      const refresh = await request("/employee/auth/refresh", { method: "POST" });
      if (refresh.status === 401) {
        storeToken();
        show("login");
        byId("login").focus();
        return;
      }
      if (!refresh.ok) throw new Error();
      const data = await refresh.json();
      storeToken(data.access_token, data.expires_in);
      profile = await profileRequest(data.access_token);
    }
    if (profile.status === 401) {
      storeToken();
      show("login");
      return;
    }
    if (!profile.ok) throw new Error();
    const data = await profile.json();
    if (document.body.dataset.returnTo) {
      location.replace(document.body.dataset.returnTo);
      return;
    }
    byId("full-name").textContent = data.full_name;
    byId("department").textContent = data.department_name;
    byId("position").textContent = data.position_name;
    show("profile");
    byId("profile-title").focus();
  } catch {
    show("unavailable");
    report("Не удалось загрузить профиль. Проверьте соединение.", true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submit = form.querySelector("button");
  submit.disabled = true;
  errorBox.hidden = true;
  try {
    const response = await request("/employee/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ login: byId("login").value.trim(), password: byId("password").value })
    });
    if (response.status === 401) {
      report("Неверный логин или пароль.");
      byId("password").select();
      return;
    }
    if (!response.ok) throw new Error();
    const data = await response.json();
    storeToken(data.access_token, data.expires_in);
    byId("password").value = "";
    await loadProfile();
  } catch {
    report("Не удалось выполнить вход. Повторите попытку.");
  } finally {
    submit.disabled = false;
  }
});

byId("logout").addEventListener("click", async () => {
  const button = byId("logout");
  button.disabled = true;
  try {
    const token = accessToken();
    const headers = token ? { Authorization: "Bearer " + token } : {};
    const response = await request("/employee/auth/logout", { method: "POST", headers });
    if (!response.ok) throw new Error();
    storeToken();
    show("login");
    byId("login").focus();
  } catch {
    report("Не удалось завершить сессию. Повторите попытку.");
  } finally {
    button.disabled = false;
  }
});

retry.addEventListener("click", loadProfile);
loadProfile();
