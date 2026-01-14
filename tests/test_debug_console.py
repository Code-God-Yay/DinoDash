"""Unit tests for src.debug_console"""

import time

import pytest

from src.debug_console import (DebugConsole, debug_log, debug_watch, get_debug,
                               init_debug)


def test_debug_console_init():
    """Test DebugConsole initialization."""
    dc = DebugConsole()
    assert dc.enabled is False
    assert dc.frame_count == 0


def test_debug_console_toggle():
    """Test toggling debug console."""
    dc = DebugConsole()
    assert dc.enabled is False
    result = dc.toggle()
    assert result is True
    assert dc.enabled is True
    result = dc.toggle()
    assert result is False


def test_debug_console_log():
    """Test logging messages."""
    dc = DebugConsole()
    dc.log("Test message")
    assert len(dc.log_lines) == 1
    assert "Test message" in dc.log_lines[0]


def test_debug_console_fps():
    """Test FPS tracking."""
    dc = DebugConsole()
    dc.update_fps(time.time())
    time.sleep(0.01)  # Small delay
    dc.update_fps(time.time())
    avg_fps = dc.get_avg_fps()
    assert avg_fps > 0


def test_debug_console_watch():
    """Test watching variables."""
    dc = DebugConsole()
    dc.watch("test_var", 42)
    assert dc.watch_vars["test_var"] == 42


def test_debug_console_get_lines():
    """Test getting debug overlay lines."""
    dc = DebugConsole()
    dc.toggle()
    dc.log("Test log")
    dc.watch("var1", 100)
    lines = dc.get_debug_lines()
    assert len(lines) > 0
    assert any("DEBUG CONSOLE" in line for line in lines)


def test_global_debug_functions():
    """Test global debug helper functions."""
    dc = init_debug()
    assert dc is not None
    debug_log("Global test")
    debug_watch("global_var", "test_value")
    assert get_debug().watch_vars["global_var"] == "test_value"
