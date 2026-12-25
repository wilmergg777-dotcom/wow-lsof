const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("tsx", {
  send: (cmd) => ipcRenderer.send("tsx-command", cmd),
  onEvent: (cb) => ipcRenderer.on("tsx-event", (_event, payload) => cb(payload)),
});
