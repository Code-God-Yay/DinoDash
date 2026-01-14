/**
 * Dino Runner v2.0 - Main Game Configuration & Canvas
 * Handles game mode selection, API integration, and game preview
 */

// ============================================================================
// CONFIGURATION
// ============================================================================

const CONFIG = {
  API_BASE: process.env.REACT_APP_API || 'http://localhost:8000/api',
  CANVAS_WIDTH: 800,
  CANVAS_HEIGHT: 400,
  MODES: {
    EASY: { speed: 1.0, scoreMultiplier: 1, color: '#4CAF50' },
    NORMAL: { speed: 1.2, scoreMultiplier: 1.5, color: '#2196F3' },
    HARD: { speed: 1.5, scoreMultiplier: 2, color: '#FF9800' },
    EXPERT: { speed: 2.0, scoreMultiplier: 3, color: '#F44336' },
    ENDLESS: { speed: -1, scoreMultiplier: 5, color: '#9C27B0' }
  }
};

// ============================================================================
// GAME STATE
// ============================================================================

const gameState = {
  currentMode: 'NORMAL',
  isRunning: false,
  score: 0,
  highScore: localStorage.getItem('highScore') || 0,
  player: null,
  canvas: null,
  ctx: null
};

// ============================================================================
// INITIALIZATION
// ============================================================================

/**
 * Initialize the game when DOM is ready
 */
document.addEventListener('DOMContentLoaded', () => {
  console.log('🦖 Dino Runner v2.0 Initializing...');
  
  // Initialize canvas
  initializeCanvas();
  
  // Setup game mode buttons
  setupGameModeButtons();
  
  // Setup leaderboard
  initializeLeaderboard();
  
  // Register service worker for PWA
  registerServiceWorker();
  
  // Load player data
  loadPlayerData();
  
  console.log('✅ Game initialized successfully');
});

/**
 * Initialize HTML5 Canvas
 */
function initializeCanvas() {
  gameState.canvas = document.getElementById('gameCanvas');
  
  if (!gameState.canvas) {
    console.warn('⚠️ Canvas element not found');
    return;
  }
  
  gameState.ctx = gameState.canvas.getContext('2d');
  gameState.canvas.width = CONFIG.CANVAS_WIDTH;
  gameState.canvas.height = CONFIG.CANVAS_HEIGHT;
  
  // Draw initial screen
  drawStartScreen();
}

/**
 * Draw start/idle screen
 */
function drawStartScreen() {
  const { ctx, canvas } = gameState;
  
  // Clear canvas
  ctx.fillStyle = '#87CEEB';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  
  // Draw ground
  ctx.fillStyle = '#8B7355';
  ctx.fillRect(0, canvas.height - 50, canvas.width, 50);
  
  // Draw dinosaur
  ctx.fillStyle = '#228B22';
  ctx.fillRect(50, canvas.height - 100, 40, 50);
  
  // Draw text
  ctx.fillStyle = '#000';
  ctx.font = 'bold 24px Arial';
  ctx.textAlign = 'center';
  ctx.fillText('🦖 DINO RUNNER', canvas.width / 2, 50);
  ctx.font = '16px Arial';
  ctx.fillText('Select a difficulty to play', canvas.width / 2, 100);
}

// ============================================================================
// GAME MODE MANAGEMENT
// ============================================================================

/**
 * Setup game mode button event listeners
 */
function setupGameModeButtons() {
  const modeButtons = document.querySelectorAll('[data-game-mode]');
  
  modeButtons.forEach(button => {
    button.addEventListener('click', (e) => {
      const mode = e.target.dataset.gameMode?.toUpperCase();
      if (mode && CONFIG.MODES[mode]) {
        startGame(mode);
      }
    });
  });
  
  console.log(`✅ Setup ${modeButtons.length} game mode buttons`);
}

/**
 * Start game in specified mode
 */
function startGame(mode) {
  if (!CONFIG.MODES[mode]) {
    console.error(`❌ Invalid game mode: ${mode}`);
    return;
  }
  
  gameState.currentMode = mode;
  gameState.isRunning = true;
  gameState.score = 0;
  
  const modeConfig = CONFIG.MODES[mode];
  console.log(`🎮 Starting game in ${mode} mode`);
  console.log(`   Speed: ${modeConfig.speed}x, Score multiplier: ${modeConfig.scoreMultiplier}x`);
  
  // Update UI
  updateGameUI();
  
  // Start game loop
  gameLoop();
}

/**
 * Stop game
 */
function stopGame() {
  gameState.isRunning = false;
  
  // Save high score
  if (gameState.score > gameState.highScore) {
    gameState.highScore = gameState.score;
    localStorage.setItem('highScore', gameState.highScore);
  }
  
  // Show game over screen
  drawGameOverScreen();
  
  // Submit score to leaderboard
  submitScore();
}

// ============================================================================
// GAME LOOP
// ============================================================================

/**
 * Main game loop (60 FPS)
 */
function gameLoop() {
  if (!gameState.isRunning) {
    return;
  }
  
  // Update game state
  updateGame();
  
  // Render
  renderGame();
  
  // Schedule next frame
  requestAnimationFrame(gameLoop);
}

/**
 * Update game logic
 */
function updateGame() {
  // Simple player physics for the preview / demo
  if (!gameState.player) {
    gameState.player = { x: 50, y: gameState.canvas.height - 100, vy: 0, onGround: true };
  }
  const player = gameState.player;
  // Gravity
  player.vy += 0.8; // gravity
  player.y += player.vy;
  if (player.y >= gameState.canvas.height - 100) {
    player.y = gameState.canvas.height - 100;
    player.vy = 0;
    player.onGround = true;
  }
  // simple auto-jump occasionally for demo
  if (Math.random() < 0.01 && player.onGround) {
    player.vy = -12;
    player.onGround = false;
  }
  // Increment score for demo purposes
  gameState.score += 1;
  updateGameUI();
}

/**
 * Render game to canvas
 */
function renderGame() {
  const { ctx, canvas } = gameState;
  
  // Clear canvas
  ctx.fillStyle = '#87CEEB';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  
  // Draw ground
  ctx.fillStyle = '#8B7355';
  ctx.fillRect(0, canvas.height - 50, canvas.width, 50);
  
  // Draw dinosaur
  ctx.fillStyle = '#228B22';
  ctx.fillRect(50, canvas.height - 100, 40, 50);
  
  // Draw score
  ctx.fillStyle = '#000';
  ctx.font = '16px Arial';
  ctx.textAlign = 'left';
  ctx.fillText(`Score: ${gameState.score}`, 10, 20);
  ctx.fillText(`Mode: ${gameState.currentMode}`, 10, 40);
}

/**
 * Draw game over screen
 */
function drawGameOverScreen() {
  const { ctx, canvas } = gameState;
  
  ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  
  ctx.fillStyle = '#FFF';
  ctx.font = 'bold 32px Arial';
  ctx.textAlign = 'center';
  ctx.fillText('GAME OVER', canvas.width / 2, canvas.height / 2 - 30);
  
  ctx.font = '20px Arial';
  ctx.fillText(`Score: ${gameState.score}`, canvas.width / 2, canvas.height / 2 + 20);
  ctx.fillText(`High Score: ${gameState.highScore}`, canvas.width / 2, canvas.height / 2 + 50);
}

// ============================================================================
// UI UPDATES
// ============================================================================

/**
 * Update game UI elements
 */
function updateGameUI() {
  const mode = gameState.currentMode;
  const modeConfig = CONFIG.MODES[mode];
  
  // Update mode display
  const modeDisplay = document.getElementById('currentMode');
  if (modeDisplay) {
    modeDisplay.textContent = mode;
    modeDisplay.style.color = modeConfig.color;
  }
  
  // Update score display
  const scoreDisplay = document.getElementById('currentScore');
  if (scoreDisplay) {
    scoreDisplay.textContent = gameState.score;
  }
  
  // Update high score
  const highScoreDisplay = document.getElementById('highScore');
  if (highScoreDisplay) {
    highScoreDisplay.textContent = gameState.highScore;
  }
}

// ============================================================================
// LEADERBOARD INTEGRATION
// ============================================================================

/**
 * Initialize leaderboard from API
 */
async function initializeLeaderboard() {
  try {
    const response = await fetch(`${CONFIG.API_BASE}/leaderboard/top`);
    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }
    
    const data = await response.json();
    updateLeaderboardUI(data);
    console.log('✅ Leaderboard loaded');
  } catch (error) {
    console.warn('⚠️ Could not load leaderboard:', error);
    // Fallback to local leaderboard
    loadLocalLeaderboard();
  }
}

/**
 * Update leaderboard UI
 */
function updateLeaderboardUI(scores) {
  const leaderboard = document.getElementById('leaderboard');
  if (!leaderboard) return;
  
  let html = '<h3>🏆 Top Scores</h3>';
  scores.forEach((score, index) => {
    html += `<div class="leaderboard-entry">
      <span>${index + 1}. ${score.name}</span>
      <span>${score.score} pts</span>
    </div>`;
  });
  
  leaderboard.innerHTML = html;
}

/**
 * Load local leaderboard fallback
 */
function loadLocalLeaderboard() {
  const local = JSON.parse(localStorage.getItem('leaderboard') || '[]');
  updateLeaderboardUI(local.slice(0, 10));
}

/**
 * Submit score to leaderboard
 */
async function submitScore() {
  const playerName = localStorage.getItem('playerName') || 'Anonymous';
  
  try {
    const response = await fetch(`${CONFIG.API_BASE}/leaderboard/submit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: playerName,
        score: gameState.score,
        mode: gameState.currentMode,
        timestamp: new Date().toISOString()
      })
    });
    
    if (response.ok) {
      console.log('✅ Score submitted');
      // Reload leaderboard
      initializeLeaderboard();
    }
  } catch (error) {
    console.warn('⚠️ Could not submit score:', error);
    // Save locally
    const local = JSON.parse(localStorage.getItem('leaderboard') || '[]');
    local.push({
      name: playerName,
      score: gameState.score,
      mode: gameState.currentMode,
      timestamp: new Date().toISOString()
    });
    localStorage.setItem('leaderboard', JSON.stringify(local.slice(0, 100)));
  }
}

// ============================================================================
// PLAYER DATA
// ============================================================================

/**
 * Load player data from storage
 */
function loadPlayerData() {
  gameState.player = {
    name: localStorage.getItem('playerName') || 'Player',
    highScore: parseInt(localStorage.getItem('highScore') || '0'),
    gamesPlayed: parseInt(localStorage.getItem('gamesPlayed') || '0'),
    totalScore: parseInt(localStorage.getItem('totalScore') || '0')
  };
  
  console.log('✅ Player data loaded:', gameState.player);
}

/**
 * Save player data to storage
 */
function savePlayerData() {
  localStorage.setItem('playerName', gameState.player.name);
  localStorage.setItem('highScore', gameState.player.highScore);
  localStorage.setItem('gamesPlayed', gameState.player.gamesPlayed);
  localStorage.setItem('totalScore', gameState.player.totalScore);
}

// ============================================================================
// SERVICE WORKER REGISTRATION
// ============================================================================

/**
 * Register service worker for PWA support
 */
async function registerServiceWorker() {
  if (!('serviceWorker' in navigator)) {
    console.log('⚠️ Service Workers not supported');
    return;
  }
  
  try {
    const registration = await navigator.serviceWorker.register('/service-worker.js');
    console.log('✅ Service Worker registered');
    
    // Listen for updates
    registration.addEventListener('updatefound', () => {
      const newWorker = registration.installing;
      newWorker.addEventListener('statechange', () => {
        if (newWorker.state === 'activated') {
          console.log('✅ Service Worker updated');
        }
      });
    });
  } catch (error) {
    console.warn('⚠️ Service Worker registration failed:', error);
  }
}

// ============================================================================
// KEYBOARD CONTROLS
// ============================================================================

document.addEventListener('keydown', (e) => {
  if (!gameState.isRunning) return;
  
  switch (e.key) {
    case ' ':
      // Jump
      e.preventDefault();
      break;
    case 'Escape':
      // Pause/exit
      stopGame();
      break;
  }
});

// ============================================================================
// EXPORTS (for testing)
// ============================================================================

if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    gameState,
    startGame,
    stopGame,
    CONFIG
  };
}

console.log('✅ main.js loaded successfully');
