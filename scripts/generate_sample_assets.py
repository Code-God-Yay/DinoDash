#!/usr/bin/env python3
"""Generate sample assets (simple WAV files and placeholder PNG) for offline testing."""
import math
import os
import struct
import wave

import pygame

BASE = os.path.dirname(os.path.dirname(__file__))
ASSETS = os.path.join(BASE, "assets")
SOUNDS = os.path.join(ASSETS, "sounds")
MUSIC = os.path.join(ASSETS, "music")
IMAGES = os.path.join(ASSETS, "images")

os.makedirs(SOUNDS, exist_ok=True)
os.makedirs(MUSIC, exist_ok=True)
os.makedirs(IMAGES, exist_ok=True)


# Generate a short beep WAV
def make_beep(path, duration=0.2, freq=440.0, rate=44100):
    amplitude = 16000
    nframes = int(duration * rate)
    wav = wave.open(path, "w")
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(rate)
    for i in range(nframes):
        t = float(i) / rate
        val = int(amplitude * math.sin(2 * math.pi * freq * t))
        wav.writeframes(struct.pack("<h", val))
    wav.close()


make_beep(os.path.join(SOUNDS, "jump_sound.wav"))
make_beep(os.path.join(SOUNDS, "collision_sound.wav"), freq=220.0)
make_beep(os.path.join(SOUNDS, "score_sound.wav"), freq=880.0)


# Create a very short loopable music-like WAV (sine pad)
def make_pad(path, duration=2.0, freq=110.0, rate=44100):
    amplitude = 12000
    nframes = int(duration * rate)
    wav = wave.open(path, "w")
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(rate)
    for i in range(nframes):
        t = float(i) / rate
        val = int(
            amplitude
            * math.sin(2 * math.pi * freq * t)
            * (0.5 + 0.5 * math.sin(2 * math.pi * 0.5 * t))
        )
        wav.writeframes(struct.pack("<h", val))
    wav.close()


make_pad(os.path.join(MUSIC, "bg_loop.wav"), duration=3.0, freq=132.0)

# Use pygame to generate a placeholder png for preview (headless-friendly)
try:
    pygame.init()
    surf = pygame.Surface((320, 180))
    surf.fill((30, 30, 60))
    pygame.draw.circle(surf, (255, 200, 60), (260, 40), 28)
    pygame.draw.rect(surf, (200, 200, 200), (20, 120, 280, 40), border_radius=8)
    pygame.image.save(surf, os.path.join(IMAGES, "preview.png"))
    pygame.quit()
except Exception:
    # If pygame isn't available, write a tiny PNG header placeholder
    with open(os.path.join(IMAGES, "preview.png"), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")

print("Generated sample assets in", ASSETS)
