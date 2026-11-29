# ui/sprite_manager.py
import os
import pygame
from core.settings import (
    ACCENT_CRIMSON,
    ACCENT_CYAN,
    ACCENT_EMERALD,
    ACCENT_VIOLET,
    FLOOR_COLOR,
    GRID_LINE_COLOR,
    SPRITES_DIR,
    WALL_COLOR,
)


class SpriteManager:
    """
    Carga y cachea sprites PNG desde assets/sprites/ con escalado suave
    y generación procedural de respaldo si algún archivo falta.
    """

    SPRITE_FILES = {
        "player": "player.png",
        "agent_astar": "agent_astar.png",
        "agent_minimax": "agent_minimax.png",
        "agent_logic": "agent_logic.png",
        "exit_portal": "exit_portal.png",
        "wall_tile": "wall_tile.png",
        "floor_tile": "floor_tile.png",
    }

    def __init__(self):
        self._raw_cache = {}
        self._scaled_cache = {}

    def _load_raw(self, key):
        if key in self._raw_cache:
            return self._raw_cache[key]

        filename = self.SPRITE_FILES.get(key)
        surf = None
        if filename:
            path = os.path.join(SPRITES_DIR, filename)
            if os.path.isfile(path):
                try:
                    loaded = pygame.image.load(path)
                    surf = (
                        loaded.convert_alpha()
                        if pygame.display.get_surface() is not None
                        else loaded
                    )
                except Exception:
                    surf = None

        if surf is None:
            surf = self._build_fallback(key, 64)

        self._raw_cache[key] = surf
        return surf

    def get(self, key, size):
        """Obtiene un sprite escalado a (size, size) o (w, h)."""
        target = (size, size) if isinstance(size, int) else tuple(size)
        cache_key = (key, target)
        if cache_key in self._scaled_cache:
            return self._scaled_cache[cache_key]

        raw = self._load_raw(key)
        if raw.get_size() == target:
            scaled = raw
        else:
            scaled = pygame.transform.smoothscale(raw, target)
        self._scaled_cache[cache_key] = scaled
        return scaled

    @staticmethod
    def _build_fallback(key, size):
        """Respaldo procedural limpio en caso de no encontrar un archivo PNG."""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size // 2
        if key == "wall_tile":
            surf.fill(WALL_COLOR)
            pygame.draw.rect(surf, (56, 68, 108), (3, 3, size - 6, size - 6), 2, border_radius=4)
        elif key == "floor_tile":
            surf.fill(FLOOR_COLOR)
            pygame.draw.rect(surf, GRID_LINE_COLOR, (0, 0, size, size), 1)
        elif key == "player":
            pygame.draw.circle(surf, ACCENT_CYAN, (c, c), size // 3)
            pygame.draw.circle(surf, (220, 255, 255), (c, c - 4), size // 6)
        elif key == "agent_astar":
            pts = [(c, 6), (size - 6, c), (c, size - 6), (6, c)]
            pygame.draw.polygon(surf, ACCENT_VIOLET, pts)
            pygame.draw.circle(surf, (255, 110, 210), (c, c), size // 6)
        elif key == "agent_minimax":
            pygame.draw.rect(surf, ACCENT_CRIMSON, (10, 14, size - 20, size - 22), border_radius=8)
            pygame.draw.circle(surf, (255, 220, 120), (c, 16), 6)
        elif key == "agent_logic":
            pygame.draw.rect(surf, ACCENT_EMERALD, (12, 12, size - 24, size - 24), border_radius=8)
            pygame.draw.rect(surf, (255, 215, 95), (20, 20, size - 40, size - 40), 2, border_radius=4)
        elif key == "exit_portal":
            pygame.draw.circle(surf, ACCENT_EMERALD, (c, c), size // 3, 4)
            pygame.draw.circle(surf, (220, 255, 245), (c, c), size // 6)
        else:
            pygame.draw.rect(surf, (180, 180, 200), (8, 8, size - 16, size - 16), border_radius=6)
        return surf


sprite_manager = SpriteManager()
