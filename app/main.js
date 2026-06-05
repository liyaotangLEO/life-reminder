const { app, BrowserWindow, ipcMain, screen, globalShortcut } = require('electron');
const path = require('path');
const fs = require('fs');

// 便笺数据存储路径
const userDataPath = app.getPath('userData');
const dataFile = path.join(userDataPath, 'sticky-data.json');

// 读取持久化数据
function loadData() {
  try {
    if (fs.existsSync(dataFile)) {
      return JSON.parse(fs.readFileSync(dataFile, 'utf-8'));
    }
  } catch (e) {}
  return { birthDate: null, maxAge: 80, notes: [], windowPos: null };
}

// 写入持久化数据
function saveData(data) {
  try {
    fs.writeFileSync(dataFile, JSON.stringify(data, null, 2), 'utf-8');
  } catch (e) {}
}

let mainWindow = null;

function createWindow() {
  const data = loadData();
  const primaryDisplay = screen.getPrimaryDisplay();
  const { width: screenW, height: screenH } = primaryDisplay.workAreaSize;

  // 默认窗口尺寸和位置
  const winW = 420;
  const winH = 680;
  const defaultX = screenW - winW - 40;
  const defaultY = 60;

  const x = data.windowPos?.x ?? defaultX;
  const y = data.windowPos?.y ?? defaultY;

  mainWindow = new BrowserWindow({
    width: winW,
    height: winH,
    minWidth: 320,
    minHeight: 400,
    x,
    y,
    frame: false,
    transparent: true,
    resizable: true,
    alwaysOnTop: true,
    skipTaskbar: false,
    hasShadow: true,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  mainWindow.loadFile(path.join(__dirname, 'renderer', 'index.html'));

  // 窗口移动时保存位置
  mainWindow.on('moved', () => {
    if (!mainWindow) return;
    const [wx, wy] = mainWindow.getPosition();
    const d = loadData();
    d.windowPos = { x: wx, y: wy };
    saveData(d);
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

// IPC 通道
ipcMain.handle('load-data', () => loadData());
ipcMain.handle('save-data', (_, data) => saveData(data));
ipcMain.handle('close-window', () => { if (mainWindow) mainWindow.close(); });
ipcMain.handle('minimize-window', () => { if (mainWindow) mainWindow.minimize(); });
ipcMain.handle('toggle-always-on-top', () => {
  if (!mainWindow) return false;
  const isOnTop = mainWindow.isAlwaysOnTop();
  mainWindow.setAlwaysOnTop(!isOnTop);
  return !isOnTop;
});

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  app.quit();
});
