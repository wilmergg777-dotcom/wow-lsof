const { app, BrowserWindow, ipcMain, shell } = require("electron");
const { spawn } = require("child_process");
const path = require("path");
const fs = require("fs");
const readline = require("readline");

let engine = null;
let win = null;
let engineBuffer = "";

function enginePaths() {
  const root = path.join(__dirname, "..", ".."); // resources/app -> resources -> raíz
  return {
    javaBundle: path.join(root, "jre", "bin", "java.exe"),
    jar: path.join(root, "engine", "tsx-engine.jar"),
  };
}

function startEngine() {
  const { javaBundle, jar } = enginePaths();
  const javaExe = fs.existsSync(javaBundle) ? javaBundle : "java";
  if (!fs.existsSync(jar)) {
    win && win.webContents.send("tsx-event", { event: "log", line: "Motor no encontrado: " + jar });
    return;
  }
  const identityPath = path.join(app.getPath("userData"), "identity.txt");

  try {
    engine = spawn(javaExe, ["-Xmx128m", "-jar", jar, identityPath], {
      stdio: ["pipe", "pipe", "pipe"],
      windowsHide: true,
    });
  } catch (err) {
    win && win.webContents.send("tsx-event", { event: "log", line: "No se pudo iniciar el motor: " + err.message });
    return;
  }

  const rl = readline.createInterface({ input: engine.stdout, crlfDelay: Infinity });
  rl.on("line", (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    try {
      win && win.webContents.send("tsx-event", JSON.parse(trimmed));
    } catch (_) {
      win && win.webContents.send("tsx-event", { event: "log", line: trimmed.slice(0, 200) });
    }
  });

  engine.stderr.on("data", (d) => {
    engineBuffer += d.toString();
    if (engineBuffer.length > 8000) engineBuffer = engineBuffer.slice(-4000);
  });

  engine.on("exit", (code) => {
    const detail = engineBuffer ? " | " + engineBuffer.trim().split("\n").slice(-2).join(" ").slice(0, 300) : "";
    engine = null;
    win && win.webContents.send("tsx-event", {
      event: "log",
      line: "Motor detenido (código " + code + ")" + detail,
    });
  });
}

function stopEngine() {
  if (engine) {
    try { engine.stdin.write(JSON.stringify({ cmd: "exit" }) + "\n"); } catch (_) { /* ya cerrado */ }
    try { engine.kill(); } catch (_) { /* ya muerto */ }
    engine = null;
  }
}

function createWindow() {
  win = new BrowserWindow({
    width: 1440,
    height: 900,
    minWidth: 980,
    minHeight: 620,
    backgroundColor: "#0e1012",
    title: "TeamSpeakX",
    show: false,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });

  win.setMenuBarVisibility(false);
  win.loadFile(path.join(__dirname, "ui", "index.html"));
  win.once("ready-to-show", () => win.show());
  win.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: "deny" };
  });
  win.on("closed", () => { win = null; });
}

ipcMain.on("tsx-command", (_event, cmd) => {
  if (!engine) startEngine();
  try {
    if (engine) engine.stdin.write(JSON.stringify(cmd) + "\n");
  } catch (_) { /* motor caído */ }
});

app.whenReady().then(() => {
  createWindow();
  startEngine();
  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  stopEngine();
  app.quit();
});

app.on("before-quit", stopEngine);
