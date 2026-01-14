import json
import os
from dataclasses import dataclass, asdict
from typing import Any, Dict


@dataclass
class Settings:
    music_enabled: bool = True
    sfx_enabled: bool = True
    music_volume: float = 0.25
    sfx_volume: float = 0.8
    difficulty: str = "normal"  # easy, normal, hard
    skin_index: int = 0
    fullscreen: bool = False
    show_fps: bool = False

    @classmethod
    def load(cls, path: str = 'config.json') -> 'Settings':
        try:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    data = json.load(f)
                    # filter unknown fields
                    known = {k: v for k, v in data.items() if k in cls.__annotations__}
                    return cls(**known)
        except Exception:
            pass
        return cls()

    def save(self, path: str = 'config.json') -> bool:
        try:
            dirpath = os.path.dirname(path) or '.'
            os.makedirs(dirpath, exist_ok=True)
            with open(path, 'w') as f:
                json.dump(asdict(self), f, indent=2)
            return True
        except Exception:
            return False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
