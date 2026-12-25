/* ============ TeamSpeakX Desktop — app.js ============ */
"use strict";

/* ---------- puente IPC (Electron) o motor simulado (navegador/preview) ---------- */
const state = {
  servers: [],          // bookmarks: {id, name, host, port, nickname, password}
  selectedServerId: null,
  connectedServerId: null,
  phase: "DISCONNECTED",
  channels: [],         // {id, parentId, orderAfterId, name, clientCount, hasPassword, isDefault, topic}
  participants: [],     // {id, channelId, nickname, isInputMuted, isOutputMuted, isAway, uniqueIdentifier, talkPower}
  ownClientId: null,
  selectedChannelId: null,
  collapsed: new Set(),
  micMuted: false,
  spkMuted: false,
  away: false,
  nickname: null,
};

const MOCK = typeof window.tsx === "undefined";

function engineSend(cmd) {
  if (MOCK) { MockEngine.handle(cmd); return; }
  window.tsx.send(cmd);
}

/* ---------- motor simulado para el preview visual ---------- */
const MockEngine = {
  handle(cmd) {
    if (cmd.cmd === "connect") {
      emit({ event: "status", phase: "CONNECTING" });
      setTimeout(() => {
        emit({ event: "status", phase: "CONNECTED" });
        emit(MOCK_SNAPSHOT);
        emit({ event: "text", mode: "CHANNEL", invokerId: 12, invokerName: "Warbear", body: "Bienvenido a TeamSpeakX para Windows!" });
      }, 500);
    } else if (cmd.cmd === "disconnect") {
      emit({ event: "status", phase: "DISCONNECTED" });
    } else if (cmd.cmd === "sendText") {
      emit({ event: "text", mode: "CHANNEL", invokerName: state.nickname, body: cmd.message, own: true });
    } else if (cmd.cmd === "presence") {
      // sin acción en el preview
    } else if (cmd.cmd === "join") {
      // sin acción en el preview
    }
  },
};

const MOCK_SNAPSHOT = {
  event: "snapshot",
  ownClientId: 20,
  channels: [
    { id: 1, parentId: 0, orderAfterId: 0, name: "Lobby", clientCount: 2, hasPassword: false, isDefault: true, topic: "Bienvenida" },
    { id: 2, parentId: 0, orderAfterId: 1, name: "Admin Talk", clientCount: 1, hasPassword: true, isDefault: false, topic: "Solo admins" },
    { id: 3, parentId: 0, orderAfterId: 2, name: "Talk 2", clientCount: 2, hasPassword: false },
    { id: 4, parentId: 0, orderAfterId: 3, name: "Mod (Cache #1886)", clientCount: 1, hasPassword: false },
    { id: 5, parentId: 0, orderAfterId: 4, name: "Room 2 - Code #1887", clientCount: 0, hasPassword: true },
    { id: 6, parentId: 0, orderAfterId: 5, name: "Hardcore", clientCount: 1, hasPassword: false },
    { id: 7, parentId: 0, orderAfterId: 6, name: "No Bad Bruyaz", clientCount: 0, hasPassword: false },
    { id: 8, parentId: 0, orderAfterId: 7, name: "Zombie", clientCount: 2, hasPassword: false },
    { id: 9, parentId: 0, orderAfterId: 8, name: "Dota", clientCount: 1, hasPassword: false },
    { id: 10, parentId: 0, orderAfterId: 9, name: "CS:GO", clientCount: 2, hasPassword: false, topic: "Partida competitiva" },
  ],
  participants: [
    { id: 12, channelId: 2, nickname: "Riftled", isInputMuted: false, isOutputMuted: false, isAway: false, uniqueIdentifier: "a1", talkPower: 75, isTalker: true },
    { id: 14, channelId: 1, nickname: "Ramon", isInputMuted: true, isOutputMuted: false, isAway: false, uniqueIdentifier: "a2", talkPower: 20 },
    { id: 15, channelId: 3, nickname: "Warbear", isInputMuted: false, isOutputMuted: false, isAway: true, uniqueIdentifier: "a3", talkPower: 30 },
    { id: 17, channelId: 4, nickname: "Dragons Zone", isInputMuted: false, isOutputMuted: true, isAway: false, uniqueIdentifier: "a4", talkPower: 10 },
    { id: 20, channelId: 1, nickname: "Windows11User", isInputMuted: false, isOutputMuted: false, isAway: false, uniqueIdentifier: "me", talkPower: 10 },
    { id: 21, channelId: 8, nickname: "Kaelthorn", isInputMuted: false, isOutputMuted: false, isAway: false, uniqueIdentifier: "a5", talkPower: 10 },
    { id: 22, channelId: 8, nickname: "Mireya", isInputMuted: true, isOutputMuted: false, isAway: false, uniqueIdentifier: "a6", talkPower: 10 },
    { id: 23, channelId: 9, nickname: "Sylas", isInputMuted: false, isOutputMuted: false, isAway: false, uniqueIdentifier: "a7", talkPower: 10 },
    { id: 24, channelId: 10, nickname: "NeoRider", isInputMuted: false, isOutputMuted: false, isAway: false, uniqueIdentifier: "a8", talkPower: 10 },
  ],
};

function emit(ev) { onEngineEvent(ev); }

/* ---------- utilidades ---------- */
const $ = (id) => document.getElementById(id);

function esc(text) {
  return String(text).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function initials(name) {
  const clean = String(name || "?").trim();
  return clean.slice(0, 2).toUpperCase();
}

function loadBookmarks() {
  try {
    const raw = localStorage.getItem("tsx_servers");
    if (raw) { state.servers = JSON.parse(raw); return; }
  } catch (_) { /* ignore */ }
  if (MOCK) {
    state.servers = [
      { id: "s1", name: "TeamSpeak Server", host: "ts.example.com", port: 9987, nickname: "Windows11User", password: "" },
      { id: "s2", name: "Friends & Family", host: "10.0.0.4", port: 9987, nickname: "Windows11User", password: "" },
      { id: "s3", name: "Work Network", host: "work.example.org", port: 9987, nickname: "Windows11User", password: "" },
      { id: "s4", name: "Core Server", host: "core.example.net", port: 9987, nickname: "Windows11User", password: "" },
      { id: "s5", name: "Test Server", host: "test.example.com", port: 9987, nickname: "Windows11User", password: "" },
      { id: "s6", name: "Minecraft", host: "mc.example.com", port: 9987, nickname: "Windows11User", password: "" },
    ];
  }
}

function saveBookmarks() {
  try { localStorage.setItem("tsx_servers", JSON.stringify(state.servers)); } catch (_) { /* ignore */ }
}

/* ---------- eventos del motor ---------- */
function onEngineEvent(ev) {
  if (ev.event === "status") {
    state.phase = ev.phase;
    if (ev.phase === "CONNECTED") {
      state.connectedServerId = state.selectedServerId;
    } else if (ev.phase === "DISCONNECTED" || ev.phase === "ERROR") {
      if (ev.phase === "ERROR" && ev.detail) { setChatSystem("Error: " + ev.detail); }
      state.connectedServerId = null;
      state.channels = []; state.participants = []; state.ownClientId = null;
      state.selectedChannelId = null;
    }
    renderHeader(); renderServerList(); renderTree(); renderBottom(); renderDetails();
  } else if (ev.event === "snapshot") {
    state.channels = ev.channels || [];
    state.participants = ev.participants || [];
    state.ownClientId = ev.ownClientId ?? null;
    const me = state.participants.find((p) => p.id === state.ownClientId);
    if (me) {
      state.nickname = me.nickname;
      state.micMuted = me.isInputMuted;
      state.spkMuted = me.isOutputMuted;
      state.away = me.isAway;
    }
    renderTree(); renderBottom(); renderHeader(); renderDetails(); renderServerList();
  } else if (ev.event === "text") {
    addChatMessage(ev.invokerName || "Servidor", ev.body, ev.invokerId === state.ownClientId);
  } else if (ev.event === "log") {
    setChatSystem(ev.line);
  }
}

if (!MOCK && window.tsx && window.tsx.onEvent) {
  window.tsx.onEvent(onEngineEvent);
}

/* ---------- render: lista de servidores ---------- */
function renderServerList() {
  const list = $("server-list");
  list.innerHTML = "";
  state.servers.forEach((s) => {
    const connected = state.connectedServerId === s.id && state.phase === "CONNECTED";
    const connecting = state.selectedServerId === s.id && state.phase === "CONNECTING";
    const item = document.createElement("div");
    item.className = "server-item" + (state.selectedServerId === s.id ? " selected" : "");
    item.innerHTML = `
      <span class="s-icon"><svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.32 1.11 4 3.47 4 6.41 0 2.08-.8 3.97-2.1 5.39z"/></svg></span>
      <span class="s-text"><span class="s-name">${esc(s.name)}</span><span class="s-sub">${esc(s.host)}:${s.port}</span></span>
      <span class="s-dot ${connected ? "ok" : connecting ? "" : ""}"></span>`;
    item.addEventListener("click", () => {
      state.selectedServerId = s.id;
      renderServerList(); renderDetails();
      if (state.connectedServerId !== s.id) { connectServer(s); }
    });
    list.appendChild(item);
  });
}

function connectServer(server) {
  engineSend({
    cmd: "connect",
    host: server.host,
    port: server.port,
    nickname: server.nickname,
    password: server.password || "",
  });
  setChatSystem("Conectando a " + server.host + ":" + server.port + "…");
  renderHeader(); renderServerList();
}

/* ---------- render: cabecera ---------- */
function renderHeader() {
  const server = state.servers.find((s) => s.id === state.selectedServerId);
  const title = $("server-title");
  const status = $("server-status");
  const connected = server && state.connectedServerId === server.id && state.phase === "CONNECTED";

  title.textContent = connected ? server.name : "Sin conexión";
  status.className = "server-status " + (state.phase || "disconnected").toLowerCase();
  status.textContent =
    state.phase === "CONNECTED" ? "Conectado" :
    state.phase === "CONNECTING" ? "Conectando…" :
    state.phase === "ERROR" ? "Error de conexión" : "Desconectado";
  $("btn-disconnect").disabled = !connected;
  $("btn-connect").disabled = state.phase === "CONNECTING" || state.phase === "CONNECTED";
}

/* ---------- render: árbol de canales ---------- */
const ICON_CHANNEL = '<svg viewBox="0 0 24 24"><path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/><path d="M18 11c0 3.07-1.63 5.64-4.5 6.32V20h3v2H7.5v-2h3v-2.68C7.64 16.64 6 14.07 6 11h2c0 2.76 1.79 5 4 5s4-2.24 4-5h2z"/></svg>';
const ICON_CARET = '<svg viewBox="0 0 24 24"><path d="M7.41 8.59L12 13.17l4.59-4.58L18 10l-6 6-6-6z"/></svg>';
const ICON_MIC_OFF = '<svg viewBox="0 0 24 24" class="mi-warn"><path d="M19 11h-1.7c0 .74-.16 1.43-.43 2.05l1.23 1.23c.56-.98.9-2.09.9-3.28zm-4.02.17c0-.06.02-.11.02-.17V5c0-1.66-1.34-3-3-3S9 3.34 9 5v.18l5.98 5.99zM4.27 3L3 4.27l6.01 6.01V11c0 1.66 1.33 3 2.99 3 .22 0 .44-.03.65-.08l1.66 1.66c-.71.33-1.5.52-2.31.52-2.76 0-5.3-2.1-5.3-5.1H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c.91-.13 1.77-.45 2.54-.9L19.73 21 21 19.73 4.27 3z"/></svg>';
const ICON_SPK_OFF = '<svg viewBox="0 0 24 24" class="mi-warn"><path d="M16.5 12c0-1.77-1.02-3.29-2.5-4.03v2.21l2.45 2.45c.03-.2.05-.41.05-.63zm2.5 0c0 .94-.2 1.82-.54 2.64l1.51 1.51C20.63 14.91 21 13.5 21 12c0-4.28-2.99-7.86-7-8.77v2.06c2.89.86 5 3.54 5 6.71zM4.27 3L3 4.27 7.73 9H3v6h4l5 5v-6.73l4.25 4.25c-.67.52-1.42.93-2.25 1.18v2.06c1.38-.31 2.63-.95 3.69-1.81L19.73 21 21 19.73l-9-9L4.27 3zM12 4L9.91 6.09 12 8.18V4z"/></svg>';
const ICON_AWAY = '<svg viewBox="0 0 24 24"><path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67z"/></svg>';
const ICON_TALKER = '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02z"/></svg>';

function channelSort(a, b) {
  if (a.parentId !== b.parentId) return 0;
  if (a.orderAfterId !== b.orderAfterId) return a.orderAfterId - b.orderAfterId;
  return a.id - b.id;
}

function renderTree() {
  const tree = $("channel-tree");
  if (!state.channels.length) {
    tree.innerHTML = `<div class="empty-state" id="empty-state">
      <svg viewBox="0 0 24 24"><path d="M21 3L3 10.53v.98L9.63 14 12 20.6l1.97-.68L11.6 14.1 21 11.5V3z"/></svg>
      <p>Selecciona un servidor para conectarte</p></div>`;
    return;
  }

  const ordered = [...state.channels].sort((a, b) => channelSort(a, b));
  const byParent = new Map();
  ordered.forEach((c) => {
    const key = c.parentId || 0;
    if (!byParent.has(key)) byParent.set(key, []);
    byParent.get(key).push(c);
  });

  const frag = document.createDocumentFragment();

  const buildLevel = (parentId, depth) => {
    (byParent.get(parentId) || []).forEach((ch) => {
      const kids = byParent.get(ch.id) || [];
      const users = state.participants.filter((p) => p.channelId === ch.id);
      const collapsed = state.collapsed.has(ch.id);
      const selected = state.selectedChannelId === ch.id;

      const row = document.createElement("div");
      row.className = "ch-row" + (collapsed ? " collapsed" : "") + (selected ? " selected" : "") + (users.length ? " has-clients" : "");
      row.style.marginLeft = depth * 16 + "px";
      row.innerHTML = `
        <span class="caret">${ICON_CARET}</span>
        <span class="ch-icon">${ICON_CHANNEL}</span>
        <span class="ch-name">${esc(ch.name)}</span>
        ${users.length ? `<span class="ch-count">${users.length}</span>` : ""}`;
      row.addEventListener("click", () => {
        state.selectedChannelId = ch.id;
        renderTree(); renderDetails();
      });
      row.addEventListener("dblclick", () => {
        engineSend({ cmd: "join", channelId: ch.id, password: "" });
        setChatSystem("Entrando al canal: " + ch.name);
      });
      frag.appendChild(row);

      if (!collapsed) {
        users.forEach((u) => {
          const own = u.id === state.ownClientId;
          const urow = document.createElement("div");
          urow.className = "user-row" + (u.isTalking ? " speaking" : "");
          urow.style.marginLeft = (depth * 16 + 10) + "px";
          urow.innerHTML = `
            <span class="u-avatar">${esc(initials(u.nickname))}</span>
            <span class="u-name">${esc(u.nickname)}${own ? " (tú)" : ""}</span>
            <span class="u-icons">
              ${u.isTalker ? ICON_TALKER : ""}
              ${u.isInputMuted ? ICON_MIC_OFF : ""}
              ${u.isOutputMuted ? ICON_SPK_OFF : ""}
              ${u.isAway ? ICON_AWAY : ""}
            </span>`;
          frag.appendChild(urow);
        });
      }

      if (!collapsed) buildLevel(ch.id, depth + 1);
    });
  };
  buildLevel(0, 0);
  tree.innerHTML = "";
  tree.appendChild(frag);
}

/* ---------- render: panel derecho ---------- */
function renderDetails() {
  const empty = $("details-empty");
  const dServer = $("details-server");
  const dChannel = $("details-channel");
  const server = state.servers.find((s) => s.id === state.selectedServerId);
  const connected = server && state.connectedServerId === server.id && state.phase === "CONNECTED";
  const channel = state.channels.find((c) => c.id === state.selectedChannelId);

  empty.classList.toggle("hidden", !!(server || channel));
  dServer.classList.toggle("hidden", !!channel || !server);
  dChannel.classList.toggle("hidden", !channel);

  if (server) {
    $("details-server-name").textContent = server.name;
    $("det-server-address").textContent = server.host + ":" + server.port;
    $("det-server-nick").textContent = server.nickname;
    if (connected && state.channels.length) {
      $("det-server-clients").textContent = String(state.participants.length);
      $("det-server-channels").textContent = String(state.channels.length);
    } else {
      $("det-server-clients").textContent = "—";
      $("det-server-channels").textContent = "—";
    }
  }
  if (channel) {
    $("det-channel-name").textContent = channel.name;
    $("det-channel-pass").textContent = channel.hasPassword ? "Sí" : "No";
    const users = state.participants.filter((p) => p.channelId === channel.id).length;
    $("det-channel-users").textContent = String(users);
    $("det-channel-topic").textContent = channel.topic || "—";
  }
}

/* ---------- render: barra inferior ---------- */
function renderBottom() {
  const me = state.participants.find((p) => p.id === state.ownClientId);
  const nick = state.nickname || (state.servers.find((s) => s.id === state.selectedServerId)?.nickname ?? "Sin apodo");
  $("me-nickname").textContent = nick;
  $("me-avatar").textContent = initials(nick);
  $("me-avatar").classList.toggle("muted", state.micMuted);
  $("me-avatar").classList.toggle("speaking", !!(me && me.isTalking && !state.micMuted));

  const ch = state.channels.find((c) => c.id === me?.channelId);
  $("me-channel").textContent = state.phase === "CONNECTED" ? (ch ? ch.name : "—") : "—";

  $("btn-mic").classList.toggle("active", state.micMuted);
  $("btn-spk").classList.toggle("active", state.spkMuted);
  $("btn-away").classList.toggle("active", state.away);
}

/* ---------- chat ---------- */
function setChatSystem(text) {
  const box = $("chat-messages");
  const div = document.createElement("div");
  div.className = "chat-msg";
  div.innerHTML = `<span class="who">•</span>${esc(text)}`;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function addChatMessage(who, body, own) {
  const box = $("chat-messages");
  const div = document.createElement("div");
  div.className = "chat-msg" + (own ? " own" : "");
  div.innerHTML = `<span class="who">${esc(who)}:</span>${esc(body)}`;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

/* ---------- acciones ---------- */
function applyPresence() {
  engineSend({
    cmd: "presence",
    inputMuted: state.micMuted,
    outputMuted: state.spkMuted,
    away: state.away,
  });
}

$("btn-mic").addEventListener("click", () => { state.micMuted = !state.micMuted; renderBottom(); applyPresence(); });
$("btn-spk").addEventListener("click", () => { state.spkMuted = !state.spkMuted; renderBottom(); applyPresence(); });
$("btn-away").addEventListener("click", () => { state.away = !state.away; renderBottom(); applyPresence(); });

$("btn-disconnect").addEventListener("click", () => { engineSend({ cmd: "disconnect" }); });

$("btn-connect").addEventListener("click", () => {
  const server = state.servers.find((s) => s.id === state.selectedServerId);
  if (server) connectServer(server);
  else if (state.servers.length) { state.selectedServerId = state.servers[0].id; connectServer(state.servers[0]); renderServerList(); }
});

$("btn-join-channel").addEventListener("click", () => {
  if (state.selectedChannelId != null) {
    engineSend({ cmd: "join", channelId: state.selectedChannelId, password: "" });
    setChatSystem("Entrando al canal…");
  }
});

$("btn-chat-open").addEventListener("click", () => { $("chat-drawer").classList.remove("hidden"); $("chat-input").focus(); });
$("btn-chat-close").addEventListener("click", () => { $("chat-drawer").classList.add("hidden"); });

$("chat-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const input = $("chat-input");
  const text = input.value.trim();
  if (!text) return;
  engineSend({ cmd: "sendText", message: text });
  input.value = "";
});

/* modal añadir servidor */
$("btn-add-server").addEventListener("click", () => { $("modal-backdrop").classList.remove("hidden"); $("f-name").focus(); });
$("modal-cancel").addEventListener("click", () => { $("modal-backdrop").classList.add("hidden"); });
$("modal-backdrop").addEventListener("click", (e) => {
  if (e.target === $("modal-backdrop")) $("modal-backdrop").classList.add("hidden");
});
$("modal-save").addEventListener("click", () => {
  const name = $("f-name").value.trim() || $("f-host").value.trim() || "Servidor";
  const host = $("f-host").value.trim();
  const port = parseInt($("f-port").value, 10) || 9987;
  const nickname = $("f-nick").value.trim() || "Usuario";
  const password = $("f-pass").value;
  if (!host) { $("f-host").focus(); return; }
  const server = { id: "s" + Date.now(), name, host, port, nickname, password };
  state.servers.push(server);
  saveBookmarks();
  state.selectedServerId = server.id;
  renderServerList(); renderDetails();
  $("modal-backdrop").classList.add("hidden");
  $("f-name").value = ""; $("f-host").value = ""; $("f-pass").value = "";
  connectServer(server);
});

/* ---------- arranque ---------- */
loadBookmarks();
renderServerList();
renderHeader();
renderDetails();
renderBottom();
if (MOCK) {
  // Preview: auto-conecta al primer servidor tras un momento
  setTimeout(() => {
    state.selectedServerId = state.servers[0]?.id ?? null;
    renderServerList(); renderDetails(); renderHeader();
    connectServer(state.servers[0]);
  }, 300);
}
