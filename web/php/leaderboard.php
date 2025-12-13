<?php
/**
 * Dino Runner Leaderboard Backend (PHP)
 * Handles score submissions and retrieval
 */

// Enable CORS for browser requests
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');
header('Content-Type: application/json');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Configuration
$dataDir = dirname(__FILE__) . '/../../assets/data';
$leaderboardFile = $dataDir . '/leaderboard.json';
$maxScores = 100;

// Ensure data directory exists
if (!is_dir($dataDir)) {
    mkdir($dataDir, 0755, true);
}

// Initialize leaderboard file if it doesn't exist
if (!file_exists($leaderboardFile)) {
    file_put_contents($leaderboardFile, json_encode([
        'scores' => [],
        'lastUpdated' => date('c'),
        'version' => '1.0'
    ]));
}

/**
 * Load leaderboard from JSON file
 */
function loadLeaderboard() {
    global $leaderboardFile;
    $data = file_get_contents($leaderboardFile);
    return json_decode($data, true);
}

/**
 * Save leaderboard to JSON file
 */
function saveLeaderboard($data) {
    global $leaderboardFile;
    $data['lastUpdated'] = date('c');
    return file_put_contents($leaderboardFile, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES));
}

/**
 * Submit a new score
 */
function submitScore() {
    global $maxScores;
    
    // Validate input
    $input = json_decode(file_get_contents('php://input'), true);
    
    if (!isset($input['playerName']) || !isset($input['score'])) {
        http_response_code(400);
        echo json_encode(['error' => 'Missing playerName or score']);
        return;
    }
    
    $playerName = trim(substr($input['playerName'], 0, 50));
    $score = intval($input['score']);
    $difficulty = isset($input['difficulty']) ? trim(substr($input['difficulty'], 0, 20)) : 'normal';
    $gameMode = isset($input['gameMode']) ? trim(substr($input['gameMode'], 0, 20)) : 'classic';
    
    if (empty($playerName)) {
        http_response_code(400);
        echo json_encode(['error' => 'Player name cannot be empty']);
        return;
    }
    
    if ($score < 0 || $score > 999999) {
        http_response_code(400);
        echo json_encode(['error' => 'Invalid score']);
        return;
    }
    
    // Load current leaderboard
    $leaderboard = loadLeaderboard();
    
    // Create new score entry
    $newScore = [
        'playerName' => $playerName,
        'score' => $score,
        'difficulty' => $difficulty,
        'gameMode' => $gameMode,
        'timestamp' => date('c'),
        'ipHash' => hash('sha256', $_SERVER['REMOTE_ADDR']),
        'userAgent' => substr($_SERVER['HTTP_USER_AGENT'] ?? '', 0, 100)
    ];
    
    // Add to scores array
    $leaderboard['scores'][] = $newScore;
    
    // Sort by score (descending)
    usort($leaderboard['scores'], function($a, $b) {
        return $b['score'] - $a['score'];
    });
    
    // Keep only top scores
    $leaderboard['scores'] = array_slice($leaderboard['scores'], 0, $maxScores);
    
    // Save updated leaderboard
    if (saveLeaderboard($leaderboard)) {
        http_response_code(201);
        echo json_encode([
            'success' => true,
            'message' => 'Score submitted successfully',
            'rank' => array_search($playerName, array_column($leaderboard['scores'], 'playerName')) + 1
        ]);
    } else {
        http_response_code(500);
        echo json_encode(['error' => 'Failed to save score']);
    }
}

/**
 * Get top scores
 */
function getScores() {
    $limit = isset($_GET['limit']) ? intval($_GET['limit']) : 10;
    $difficulty = isset($_GET['difficulty']) ? trim($_GET['difficulty']) : null;
    
    if ($limit < 1 || $limit > 100) {
        $limit = 10;
    }
    
    $leaderboard = loadLeaderboard();
    $scores = $leaderboard['scores'];
    
    // Filter by difficulty if provided
    if ($difficulty) {
        $scores = array_filter($scores, function($entry) use ($difficulty) {
            return $entry['difficulty'] === $difficulty;
        });
    }
    
    // Return limited scores
    $scores = array_slice(array_values($scores), 0, $limit);
    
    // Remove sensitive data
    foreach ($scores as &$score) {
        unset($score['ipHash']);
        unset($score['userAgent']);
    }
    
    http_response_code(200);
    echo json_encode([
        'scores' => $scores,
        'total' => count($leaderboard['scores']),
        'lastUpdated' => $leaderboard['lastUpdated']
    ]);
}

/**
 * Get player stats
 */
function getPlayerStats() {
    $playerName = isset($_GET['name']) ? trim($_GET['name']) : null;
    
    if (!$playerName) {
        http_response_code(400);
        echo json_encode(['error' => 'Player name required']);
        return;
    }
    
    $leaderboard = loadLeaderboard();
    $playerScores = array_filter($leaderboard['scores'], function($entry) use ($playerName) {
        return strtolower($entry['playerName']) === strtolower($playerName);
    });
    
    if (empty($playerScores)) {
        http_response_code(404);
        echo json_encode(['error' => 'Player not found']);
        return;
    }
    
    // Calculate stats
    $scores = array_column($playerScores, 'score');
    $stats = [
        'playerName' => $playerName,
        'totalGames' => count($scores),
        'bestScore' => max($scores),
        'averageScore' => round(array_sum($scores) / count($scores), 2),
        'worstScore' => min($scores),
        'rank' => 0
    ];
    
    // Find rank
    $rankedScores = array_unique(array_column($leaderboard['scores'], 'score'));
    rsort($rankedScores);
    $stats['rank'] = array_search($stats['bestScore'], $rankedScores) + 1;
    
    // Remove sensitive data from scores
    foreach ($playerScores as &$score) {
        unset($score['ipHash']);
        unset($score['userAgent']);
    }
    
    $stats['recentScores'] = array_slice(array_values($playerScores), 0, 5);
    
    http_response_code(200);
    echo json_encode($stats);
}

/**
 * Route requests
 */
$method = $_SERVER['REQUEST_METHOD'];
$action = isset($_GET['action']) ? $_GET['action'] : 'get';

try {
    if ($method === 'POST' && $action === 'submit') {
        submitScore();
    } elseif ($method === 'GET' && $action === 'scores') {
        getScores();
    } elseif ($method === 'GET' && $action === 'stats') {
        getPlayerStats();
    } else {
        http_response_code(404);
        echo json_encode(['error' => 'Not found']);
    }
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(['error' => 'Server error: ' . $e->getMessage()]);
}
?>
