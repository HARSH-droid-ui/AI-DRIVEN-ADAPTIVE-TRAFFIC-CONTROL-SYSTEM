const { app, BrowserWindow, Menu } = require("electron");
const path = require("path");
const http = require("http");

let mainWindow;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1440,
    height: 900,
    minWidth: 1024,
    minHeight: 700,
    title: "AI Traffic Control & Law Enforcement Terminal",
    backgroundColor: "#1b2538",
    autoHideMenuBar: true,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: false, // Allows streaming localhost Flask MJPEG feed seamlessly
    },
  });

  Menu.setApplicationMenu(null);

  // Helper to test if local dev/API server is up
  const tryLoadUrl = (url, fallbackFile) => {
    http.get(url, (res) => {
      if (res.statusCode === 200 || res.statusCode === 304) {
        mainWindow.loadURL(url);
      } else {
        mainWindow.loadFile(fallbackFile);
      }
    }).on("error", () => {
      mainWindow.loadFile(fallbackFile);
    });
  };

  const distIndex = path.join(__dirname, "dist", "index.html");

  // Try loading Flask server or Vite dev server, fallback to local dist index.html
  tryLoadUrl("http://localhost:5000", distIndex);

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

app.whenReady().then(createWindow);

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});

app.on("activate", () => {
  if (mainWindow === null) {
    createWindow();
  }
});
