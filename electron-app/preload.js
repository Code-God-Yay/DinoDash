const { contextBridge, ipcMain } = require('electron');

contextBridge.exposeInMainWorld('electron', {
    getAppVersion: () => ipcMain.invoke('get-app-version'),
    getUserDataPath: () => ipcMain.invoke('get-user-data-path'),
    platform: process.platform,
    arch: process.arch
});
