"""
Debug Console - In-game overlay for debugging and telemetry.
Toggleable via 'd' key; logs FPS, object counts, memory, exceptions, and variable states.
"""

import sys
import time
import logging
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any, Optional, Dict, List

# Set up logging to file if debug is enabled
DEBUG_LOG_FILE = Path("logs/debug.log")

class DebugConsole:
    """
    Lightweight debug console for in-game debugging.
    - Tracks FPS, memory usage, object counts
    - Logs game state variables and exceptions
    - Toggleable overlay (press 'd' key)
    """
    
    def __init__(self, max_log_lines: int = 100, enable_file_logging: bool = False):
        self.enabled = False
        self.max_log_lines = max_log_lines
        self.log_lines: deque = deque(maxlen=max_log_lines)
        self.enable_file_logging = enable_file_logging
        self.fps_history: deque = deque(maxlen=60)
        self.start_time = time.time()
        self.last_frame_time = self.start_time
        self.frame_count = 0
        self.watch_vars: Dict[str, Any] = {}
        
        # Set up file logging if enabled
        if self.enable_file_logging:
            DEBUG_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
            self.file_handler = open(DEBUG_LOG_FILE, 'a')
        else:
            self.file_handler = None
    
    def toggle(self) -> bool:
        """Toggle debug console visibility."""
        self.enabled = not self.enabled
        self.log(f"Debug console {'enabled' if self.enabled else 'disabled'}")
        return self.enabled
    
    def log(self, message: str, level: str = "INFO") -> None:
        """Log a message to the debug console."""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        formatted = f"[{timestamp}] {level}: {message}"
        self.log_lines.append(formatted)
        
        if self.file_handler:
            self.file_handler.write(formatted + '\n')
            self.file_handler.flush()
    
    def update_fps(self, current_time: Optional[float] = None) -> float:
        """Update FPS counter."""
        if current_time is None:
            current_time = time.time()
        
        delta = current_time - self.last_frame_time
        if delta > 0:
            fps = 1.0 / delta
            self.fps_history.append(fps)
        
        self.last_frame_time = current_time
        self.frame_count += 1
        return self.get_avg_fps()
    
    def get_avg_fps(self) -> float:
        """Get average FPS over last N frames."""
        if not self.fps_history:
            return 0.0
        return sum(self.fps_history) / len(self.fps_history)
    
    def watch(self, name: str, value: Any) -> None:
        """Add a variable to watch list."""
        self.watch_vars[name] = value
    
    def get_debug_lines(self) -> List[str]:
        """Return formatted debug lines for overlay."""
        lines = []
        
        if not self.enabled:
            return lines
        
        # Header
        lines.append("=== DEBUG CONSOLE ===")
        lines.append(f"FPS: {self.get_avg_fps():.1f} (frames: {self.frame_count})")
        lines.append(f"Uptime: {time.time() - self.start_time:.1f}s")
        
        # Watched variables
        if self.watch_vars:
            lines.append("--- Variables ---")
            for name, value in self.watch_vars.items():
                val_str = str(value)[:50]  # Truncate long values
                lines.append(f"  {name}: {val_str}")
        
        # Recent logs
        if self.log_lines:
            lines.append("--- Recent Logs ---")
            # Show last 5 logs
            for log_line in list(self.log_lines)[-5:]:
                lines.append(f"  {log_line}")
        
        return lines
    
    def exception(self, exc: Exception) -> None:
        """Log an exception."""
        self.log(f"Exception: {type(exc).__name__}: {str(exc)}", level="ERROR")
    
    def close(self) -> None:
        """Close debug console and file handler."""
        if self.file_handler:
            self.file_handler.close()


# Global debug console instance
_debug_console: Optional[DebugConsole] = None


def init_debug(enable_file_logging: bool = False) -> DebugConsole:
    """Initialize the global debug console."""
    global _debug_console
    _debug_console = DebugConsole(enable_file_logging=enable_file_logging)
    return _debug_console


def get_debug() -> DebugConsole:
    """Get the global debug console (creates if needed)."""
    global _debug_console
    if _debug_console is None:
        _debug_console = DebugConsole()
    return _debug_console


def debug_log(message: str, level: str = "INFO") -> None:
    """Convenience function to log a message."""
    get_debug().log(message, level=level)


def debug_watch(name: str, value: Any) -> None:
    """Convenience function to watch a variable."""
    get_debug().watch(name, value)
