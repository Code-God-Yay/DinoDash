// ============================================
// Leaderboard Module - Dino Runner v2.0
// ============================================
// Handles leaderboard display, fetching, and filtering

class LeaderboardManager {
    constructor() {
        this.currentMode = 'global';
        this.leaderboardData = [];
        this.isLoading = false;
        this.container = document.getElementById('leaderboard-container');
        this.filterButtons = document.querySelectorAll('[data-filter]');
        this.init();
    }

    init() {
        // Attach filter button listeners
        this.filterButtons.forEach(btn => {
            btn.addEventListener('click', () => this.filterLeaderboard(btn.dataset.filter));
        });

        // Load initial leaderboard
        this.loadLeaderboard('global');
    }

    async loadLeaderboard(mode) {
        this.isLoading = true;
        this.currentMode = mode;
        this.showLoadingState();

        try {
            // Try to fetch from API, fallback to mock data
            const data = await this.fetchLeaderboardData(mode);
            this.leaderboardData = data;
            this.renderLeaderboard(data);
        } catch (error) {
            console.warn('Failed to fetch leaderboard, using mock data:', error);
            this.leaderboardData = this.getMockLeaderboardData(mode);
            this.renderLeaderboard(this.leaderboardData);
        } finally {
            this.isLoading = false;
        }
    }

    async fetchLeaderboardData(mode) {
        // API endpoint configuration
        const endpoint = `${CONFIG.API_BASE}/leaderboard/${mode}?top=100`;

        const response = await fetch(endpoint, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${this.getToken()}`,
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        return await response.json();
    }

    getMockLeaderboardData(mode) {
        // Mock data for different game modes
        const mockData = {
            global: [
                { rank: 1, username: 'DinoMaster2025', score: 15840, mode: 'Hard', date: '2025-01-15', avatar: '👑' },
                { rank: 2, username: 'SkyRunner', score: 14520, mode: 'Expert', date: '2025-01-14', avatar: '🌟' },
                { rank: 3, username: 'JumpKing', score: 13290, mode: 'Normal', date: '2025-01-13', avatar: '🏆' },
                { rank: 4, username: 'CactusAvoid', score: 12150, mode: 'Hard', date: '2025-01-12', avatar: '🎮' },
                { rank: 5, username: 'EndlessRunner', score: 10890, mode: 'Endless', date: '2025-01-11', avatar: '⚡' },
                { rank: 6, username: 'SpeedDemon', score: 9540, mode: 'Expert', date: '2025-01-10', avatar: '🚀' },
                { rank: 7, username: 'PerfectJump', score: 8720, mode: 'Hard', date: '2025-01-09', avatar: '🎯' },
                { rank: 8, username: 'NoobSlayer', score: 7850, mode: 'Normal', date: '2025-01-08', avatar: '💪' },
                { rank: 9, username: 'PixelNinja', score: 7020, mode: 'Easy', date: '2025-01-07', avatar: '🥷' },
                { rank: 10, username: 'RetroGamer', score: 6340, mode: 'Normal', date: '2025-01-06', avatar: '📺' }
            ],
            easy: [
                { rank: 1, username: 'CasualPlayer', score: 5420, mode: 'Easy', date: '2025-01-15', avatar: '😊' },
                { rank: 2, username: 'NewbieChamp', score: 4890, mode: 'Easy', date: '2025-01-14', avatar: '🎓' },
                { rank: 3, username: 'RelaxRunner', score: 4120, mode: 'Easy', date: '2025-01-13', avatar: '🧘' }
            ],
            hard: [
                { rank: 1, username: 'DinoMaster2025', score: 15840, mode: 'Hard', date: '2025-01-15', avatar: '👑' },
                { rank: 2, username: 'CactusAvoid', score: 12150, mode: 'Hard', date: '2025-01-12', avatar: '🎮' },
                { rank: 3, username: 'PerfectJump', score: 8720, mode: 'Hard', date: '2025-01-09', avatar: '🎯' }
            ],
            endless: [
                { rank: 1, username: 'EndlessRunner', score: 10890, mode: 'Endless', date: '2025-01-11', avatar: '⚡' },
                { rank: 2, username: 'InfinitySeeker', score: 9560, mode: 'Endless', date: '2025-01-10', avatar: '∞' },
                { rank: 3, username: 'TimelessJumper', score: 8340, mode: 'Endless', date: '2025-01-09', avatar: '⏱️' }
            ]
        };

        return mockData[mode] || mockData.global;
    }

    filterLeaderboard(mode) {
        // Update active button
        this.filterButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.filter === mode);
        });

        // Load filtered leaderboard
        this.loadLeaderboard(mode);
    }

    renderLeaderboard(data) {
        if (!this.container) return;

        const html = data.map(entry => `
            <div class="leaderboard-row ${this.getRankClass(entry.rank)}">
                <div class="rank">
                    <span class="rank-badge">${entry.rank}</span>
                </div>
                <div class="player-info">
                    <span class="avatar">${entry.avatar}</span>
                    <div class="name-mode">
                        <span class="player-name">${entry.username}</span>
                        <span class="game-mode-label">${entry.mode}</span>
                    </div>
                </div>
                <div class="score">${this.formatScore(entry.score)}</div>
                <div class="date">${this.getRelativeTime(entry.date)}</div>
            </div>
        `).join('');

        this.container.innerHTML = html;

        // Add animations
        document.querySelectorAll('.leaderboard-row').forEach((row, index) => {
            row.style.animation = `fadeInUp 0.6s ease-out ${index * 0.05}s backwards`;
        });
    }

    getRankClass(rank) {
        if (rank === 1) return 'rank-1st';
        if (rank === 2) return 'rank-2nd';
        if (rank === 3) return 'rank-3rd';
        return 'rank-other';
    }

    formatScore(score) {
        if (score >= 1000000) {
            return (score / 1000000).toFixed(1) + 'M';
        }
        if (score >= 1000) {
            return (score / 1000).toFixed(1) + 'K';
        }
        return score.toString();
    }

    getRelativeTime(dateStr) {
        const date = new Date(dateStr);
        const now = new Date();
        const seconds = Math.floor((now - date) / 1000);

        if (seconds < 60) return 'just now';
        if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
        if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
        if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;

        return date.toLocaleDateString();
    }

    showLoadingState() {
        if (this.container) {
            this.container.innerHTML = '<div class="loading-spinner">Loading leaderboard...</div>';
        }
    }

    getToken() {
        // Retrieve JWT token from localStorage
        return localStorage.getItem('auth_token') || '';
    }

    /**
     * Submit player score to leaderboard
     */
    async submitScore(score, gameMode, duration) {
        try {
            const response = await fetch(`${CONFIG.API_BASE}/leaderboard/submit-score`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${this.getToken()}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    score,
                    gameMode,
                    duration
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message);
            }

            // Show achievement notification
            this.showScoreNotification(result);

            // Reload leaderboard
            await this.loadLeaderboard(this.currentMode);

            return result;
        } catch (error) {
            console.error('Failed to submit score:', error);
            showNotification('Failed to submit score', 'error');
            return null;
        }
    }

    showScoreNotification(result) {
        let message = `Score: ${this.formatScore(result.score)}`;

        if (result.isNewHighScore) {
            message += ' 🎉 NEW HIGH SCORE!';
        }

        if (result.rank && result.rank <= 10) {
            message += ` 🏆 Rank #${result.rank}`;
        }

        showNotification(message, 'success');
    }

    /**
     * Get player profile stats
     */
    async getPlayerStats(username) {
        try {
            const response = await fetch(`${CONFIG.API_BASE}/leaderboard/player/${username}`, {
                method: 'GET',
                headers: { 'Content-Type': 'application/json' }
            });

            if (!response.ok) {
                throw new Error('Player not found');
            }

            return await response.json();
        } catch (error) {
            console.error('Failed to get player stats:', error);
            return null;
        }
    }
}

// Initialize leaderboard on page load
let leaderboardManager;

document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('leaderboard-container')) {
        leaderboardManager = new LeaderboardManager();
    }
});

// Refresh leaderboard every 30 seconds
setInterval(() => {
    if (leaderboardManager && !leaderboardManager.isLoading) {
        leaderboardManager.loadLeaderboard(leaderboardManager.currentMode);
    }
}, 30000);
