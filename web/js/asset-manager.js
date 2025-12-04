// ============================================
// Asset Manager Module - Dino Runner v2.0
// ============================================
// Handles sprite sheets, textures, sound assets and validation

class AssetManager {
    constructor() {
        this.assets = [];
        this.uploadQueue = [];
        this.validationResults = null;
        this.selectedFiles = new Map();
        this.container = document.getElementById('asset-manager-container');
        this.dropZone = document.getElementById('asset-drop-zone');
        this.fileInput = document.getElementById('asset-file-input');
        this.uploadBtn = document.getElementById('upload-assets-btn');
        this.validateBtn = document.getElementById('validate-assets-btn');
        this.statusDisplay = document.getElementById('asset-status');
        this.previewArea = document.getElementById('asset-preview');
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadAssets();
    }

    setupEventListeners() {
        // Drag and drop
        if (this.dropZone) {
            this.dropZone.addEventListener('dragover', (e) => this.handleDragOver(e));
            this.dropZone.addEventListener('dragleave', (e) => this.handleDragLeave(e));
            this.dropZone.addEventListener('drop', (e) => this.handleDrop(e));
        }

        // File input
        if (this.fileInput) {
            this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        }

        // Buttons
        if (this.uploadBtn) {
            this.uploadBtn.addEventListener('click', () => this.uploadAssets());
        }

        if (this.validateBtn) {
            this.validateBtn.addEventListener('click', () => this.validateAssets());
        }
    }

    handleDragOver(e) {
        e.preventDefault();
        e.stopPropagation();
        this.dropZone.classList.add('drag-over');
    }

    handleDragLeave(e) {
        e.preventDefault();
        this.dropZone.classList.remove('drag-over');
    }

    handleDrop(e) {
        e.preventDefault();
        e.stopPropagation();
        this.dropZone.classList.remove('drag-over');

        const files = Array.from(e.dataTransfer.files);
        this.processFiles(files);
    }

    handleFileSelect(e) {
        const files = Array.from(e.target.files);
        this.processFiles(files);
    }

    processFiles(files) {
        const validExtensions = ['.png', '.gif', '.jpg', '.jpeg', '.wav', '.mp3', '.ogg', '.json'];

        files.forEach(file => {
            // Validate file type
            const ext = '.' + file.name.split('.').pop().toLowerCase();
            if (!validExtensions.includes(ext)) {
                showNotification(`Invalid file type: ${file.name}`, 'error');
                return;
            }

            // Validate file size (max 50MB)
            if (file.size > 52428800) {
                showNotification(`File too large: ${file.name} (max 50MB)`, 'error');
                return;
            }

            // Add to queue
            const fileId = `${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
            this.selectedFiles.set(fileId, {
                file: file,
                status: 'pending',
                progress: 0,
                error: null
            });

            // Add to queue display
            this.addFileToQueue(fileId, file.name);
        });

        this.updateQueueDisplay();
    }

    addFileToQueue(fileId, fileName) {
        if (!this.container) return;

        const queueItem = document.createElement('div');
        queueItem.className = 'asset-queue-item';
        queueItem.id = `queue-${fileId}`;
        queueItem.innerHTML = `
            <div class="queue-item-info">
                <span class="asset-icon">${this.getAssetIcon(fileName)}</span>
                <span class="asset-name">${fileName}</span>
            </div>
            <div class="queue-item-progress">
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 0%"></div>
                </div>
                <span class="progress-text">0%</span>
            </div>
            <button class="remove-asset-btn" onclick="assetManager.removeFromQueue('${fileId}')">✕</button>
        `;

        this.container.querySelector('.asset-queue')?.appendChild(queueItem);
    }

    removeFromQueue(fileId) {
        this.selectedFiles.delete(fileId);
        document.getElementById(`queue-${fileId}`)?.remove();
        this.updateQueueDisplay();
    }

    getAssetIcon(fileName) {
        const ext = fileName.split('.').pop().toLowerCase();
        const iconMap = {
            'png': '🖼️', 'gif': '🎞️', 'jpg': '🖼️', 'jpeg': '🖼️',
            'wav': '🔊', 'mp3': '🎵', 'ogg': '🎵',
            'json': '⚙️'
        };
        return iconMap[ext] || '📄';
    }

    async uploadAssets() {
        if (this.selectedFiles.size === 0) {
            showNotification('No files selected', 'warning');
            return;
        }

        this.uploadBtn.disabled = true;
        this.uploadBtn.textContent = 'Uploading...';

        let successCount = 0;
        let errorCount = 0;

        for (const [fileId, fileData] of this.selectedFiles) {
            try {
                await this.uploadFile(fileId, fileData);
                successCount++;
            } catch (error) {
                console.error(`Upload failed for ${fileData.file.name}:`, error);
                errorCount++;
                this.updateQueueItemStatus(fileId, 'error', error.message);
            }
        }

        this.uploadBtn.disabled = false;
        this.uploadBtn.textContent = 'Upload Assets';

        showNotification(`Upload complete: ${successCount} succeeded, ${errorCount} failed`, successCount > 0 ? 'success' : 'error');

        // Clear queue on success
        if (errorCount === 0) {
            this.selectedFiles.clear();
            this.container.querySelector('.asset-queue').innerHTML = '';
        }
    }

    async uploadFile(fileId, fileData) {
        const formData = new FormData();
        formData.append('file', fileData.file);

        return new Promise((resolve, reject) => {
            const xhr = new XMLHttpRequest();

            // Progress tracking
            xhr.upload.addEventListener('progress', (e) => {
                if (e.lengthComputable) {
                    const percentComplete = (e.loaded / e.total) * 100;
                    this.updateQueueItemProgress(fileId, percentComplete);
                }
            });

            xhr.addEventListener('load', () => {
                if (xhr.status === 201 || xhr.status === 200) {
                    const response = JSON.parse(xhr.responseText);
                    this.updateQueueItemStatus(fileId, 'success');
                    resolve(response);
                } else {
                    const error = JSON.parse(xhr.responseText);
                    reject(new Error(error.message || 'Upload failed'));
                }
            });

            xhr.addEventListener('error', () => {
                reject(new Error('Network error'));
            });

            xhr.addEventListener('abort', () => {
                reject(new Error('Upload cancelled'));
            });

            xhr.open('POST', `${CONFIG.API_BASE}/assets/upload`, true);
            xhr.setRequestHeader('Authorization', `Bearer ${this.getToken()}`);
            xhr.send(formData);
        });
    }

    updateQueueItemProgress(fileId, progress) {
        const item = document.getElementById(`queue-${fileId}`);
        if (item) {
            const fill = item.querySelector('.progress-fill');
            const text = item.querySelector('.progress-text');
            fill.style.width = `${progress}%`;
            text.textContent = `${Math.round(progress)}%`;
        }
    }

    updateQueueItemStatus(fileId, status, message = '') {
        const item = document.getElementById(`queue-${fileId}`);
        if (item) {
            item.classList.add(`status-${status}`);
            if (message) {
                const error = document.createElement('div');
                error.className = 'error-message';
                error.textContent = message;
                item.appendChild(error);
            }
        }
    }

    async validateAssets() {
        this.validateBtn.disabled = true;
        this.validateBtn.textContent = 'Validating...';
        this.showValidationStatus('Validating assets...');

        try {
            const response = await fetch(`${CONFIG.API_BASE}/assets/validate`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${this.getToken()}`,
                    'Content-Type': 'application/json'
                }
            });

            const result = await response.json();
            this.validationResults = result;
            this.displayValidationResults(result);
        } catch (error) {
            console.error('Validation failed:', error);
            this.showValidationStatus('Validation failed', 'error');
        } finally {
            this.validateBtn.disabled = false;
            this.validateBtn.textContent = 'Validate Assets';
        }
    }

    displayValidationResults(results) {
        let status = results.allValid ? 'success' : 'warning';
        let message = results.allValid ? '✓ All assets valid!' : '⚠ Some issues found';

        if (results.missingAssets && results.missingAssets.length > 0) {
            message += `\nMissing: ${results.missingAssets.join(', ')}`;
            status = 'error';
        }

        if (results.invalidAssets && results.invalidAssets.length > 0) {
            message += `\nInvalid: ${results.invalidAssets.join(', ')}`;
            status = 'error';
        }

        this.showValidationStatus(message, status);

        // Show validation details
        if (this.statusDisplay) {
            this.statusDisplay.innerHTML = `
                <div class="validation-result ${status}">
                    <h4>${results.allValid ? '✓ All Assets Valid' : '⚠ Validation Issues'}</h4>
                    <p>Validated at: ${new Date(results.validatedAt).toLocaleTimeString()}</p>
                    ${results.missingAssets?.length > 0 ? `
                        <div class="missing-assets">
                            <strong>Missing Assets (${results.missingAssets.length}):</strong>
                            <ul>${results.missingAssets.map(a => `<li>${a}</li>`).join('')}</ul>
                        </div>
                    ` : ''}
                    ${results.invalidAssets?.length > 0 ? `
                        <div class="invalid-assets">
                            <strong>Invalid Assets (${results.invalidAssets.length}):</strong>
                            <ul>${results.invalidAssets.map(a => `<li>${a}</li>`).join('')}</ul>
                        </div>
                    ` : ''}
                </div>
            `;
        }
    }

    showValidationStatus(message, type = 'info') {
        showNotification(message, type);
    }

    async loadAssets() {
        try {
            const response = await fetch(`${CONFIG.API_BASE}/assets`, {
                method: 'GET',
                headers: { 'Content-Type': 'application/json' }
            });

            if (!response.ok) {
                throw new Error('Failed to load assets');
            }

            this.assets = await response.json();
            this.displayAssets();
        } catch (error) {
            console.warn('Failed to load assets from API, using fallback:', error);
            this.assets = this.getDefaultAssets();
            this.displayAssets();
        }
    }

    getDefaultAssets() {
        return [
            { id: 1, name: 'dino_idle.png', type: 'sprite', url: '/assets/sprites/dino_idle.png', fileSize: 2048, isVerified: true },
            { id: 2, name: 'dino_jump.png', type: 'sprite', url: '/assets/sprites/dino_jump.png', fileSize: 2048, isVerified: true },
            { id: 3, name: 'cactus_small.png', type: 'sprite', url: '/assets/sprites/cactus_small.png', fileSize: 1024, isVerified: true },
            { id: 4, name: 'pteranodon.png', type: 'sprite', url: '/assets/sprites/pteranodon.png', fileSize: 3072, isVerified: true },
            { id: 5, name: 'jump_sound.wav', type: 'sound', url: '/assets/sounds/jump_sound.wav', fileSize: 51200, isVerified: true },
            { id: 6, name: 'collision_sound.wav', type: 'sound', url: '/assets/sounds/collision_sound.wav', fileSize: 40960, isVerified: true }
        ];
    }

    displayAssets() {
        if (!this.previewArea) return;

        const assetsList = this.assets.map(asset => `
            <div class="asset-item">
                <div class="asset-thumbnail">
                    ${asset.type === 'sprite' ? `<img src="${asset.url}" alt="${asset.name}">` : `<span class="audio-icon">🔊</span>`}
                </div>
                <div class="asset-details">
                    <h4>${asset.name}</h4>
                    <p>Type: ${asset.type} | Size: ${(asset.fileSize / 1024).toFixed(1)}KB</p>
                    <span class="verify-badge ${asset.isVerified ? 'verified' : 'unverified'}">
                        ${asset.isVerified ? '✓ Verified' : '⚠ Unverified'}
                    </span>
                </div>
            </div>
        `).join('');

        this.previewArea.innerHTML = `
            <div class="assets-grid">
                ${assetsList}
            </div>
        `;
    }

    /**
     * Get texture sheet frame by index
     */
    getTextureSheetFrame(sheetName, frameIndex, cols = 4, frameWidth = 64, frameHeight = 64) {
        const row = Math.floor(frameIndex / cols);
        const col = frameIndex % cols;

        return {
            x: col * frameWidth,
            y: row * frameHeight,
            width: frameWidth,
            height: frameHeight
        };
    }

    /**
     * Load sprite sheet animation
     */
    loadSpriteSheetAnimation(sheetName, frameCount, frameDuration = 100) {
        const frames = [];
        for (let i = 0; i < frameCount; i++) {
            frames.push({
                index: i,
                duration: frameDuration,
                frame: this.getTextureSheetFrame(sheetName, i)
            });
        }
        return frames;
    }

    getToken() {
        return localStorage.getItem('auth_token') || '';
    }

    updateQueueDisplay() {
        const count = this.selectedFiles.size;
        if (this.uploadBtn) {
            this.uploadBtn.textContent = count > 0 ? `Upload ${count} Asset${count !== 1 ? 's' : ''}` : 'Upload Assets';
            this.uploadBtn.disabled = count === 0;
        }
    }
}

// Initialize asset manager on page load
let assetManager;

document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('asset-manager-container')) {
        assetManager = new AssetManager();
    }
});
