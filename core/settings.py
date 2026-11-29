# core/settings.py
import os
import pygame

# --- Dimensiones de ventana y rendimiento ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
GAME_TITLE = "Escape del Laberinto - IA"

# --- Cuadrícula y distribución del tablero (ajustado para 800x600) ---
GRID_WIDTH = 10
GRID_HEIGHT = 10
CELL_SIZE = 48  # 10x10 = 480x480 px

TOP_BAR_HEIGHT = 60
BOARD_X = 28
BOARD_Y = 82
BOARD_SIZE = GRID_WIDTH * CELL_SIZE  # 480 px

SIDEBAR_X = 526
SIDEBAR_Y = 82
SIDEBAR_WIDTH = 248
SIDEBAR_HEIGHT = BOARD_SIZE

# --- Animaciones ---
LERP_SPEED = 0.30
BOB_SPEED = 0.08
BOB_AMPLITUDE = 2.5

# --- Paleta "Cyber Labyrinth" ---
BG_COLOR = (13, 16, 26)            # Fondo principal azul medianoche
BG_ALT_COLOR = (18, 22, 36)        # Barra superior / fondo secundario
SURFACE_COLOR = (23, 28, 46)       # Tarjetas y paneles elevados
SURFACE_HOVER = (33, 40, 66)       # Hover de botones y tarjetas
BORDER_COLOR = (54, 66, 102)       # Borde sutil de paneles
BORDER_BRIGHT = (88, 106, 158)     # Borde activo

WALL_COLOR = (34, 40, 66)
FLOOR_COLOR = (16, 19, 31)
GRID_LINE_COLOR = (28, 34, 54)

TEXT_PRIMARY = (242, 246, 255)     # Blanco frío de alto contraste
TEXT_SECONDARY = (164, 178, 212)   # Gris azulado legible
TEXT_MUTED = (106, 120, 156)       # Etiquetas secundarias

ACCENT_CYAN = (0, 240, 255)        # Jugador / CTA principal
ACCENT_VIOLET = (189, 147, 249)    # Nivel 1: Agente A*
ACCENT_CRIMSON = (255, 85, 112)    # Nivel 2: Agente Minimax / Peligro
ACCENT_EMERALD = (80, 250, 160)    # Nivel 3: Agente Lógico / Salida / Victoria
ACCENT_AMBER = (255, 198, 92)      # Pausa / Advertencias / Destacados

# Alias de compatibilidad con versiones anteriores
TITLE_COLOR = ACCENT_EMERALD
TEXT_COLOR = TEXT_PRIMARY
HOVER_COLOR = ACCENT_VIOLET
PLAYER_COLOR = ACCENT_CYAN
AGENT_COLOR = ACCENT_VIOLET
EXIT_COLOR = ACCENT_EMERALD

# --- Rutas de recursos ---
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "assets")
SPRITES_DIR = os.path.join(ASSETS_DIR, "sprites")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")

# --- Cache de fuentes ---
_FONT_CACHE = {}


def get_font(size, bold=False, mono=False):
    """Devuelve una fuente del sistema con respaldo seguro y caché."""
    key = (size, bold, mono)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    candidates = (
        ["consolas", "dejavusansmono", "couriernew", "monospace"]
        if mono
        else ["segoeui", "dejavusans", "arial", "helvetica", "sans"]
    )
    font = None
    for name in candidates:
        matched = pygame.font.match_font(name, bold=bold)
        if matched:
            font = pygame.font.Font(matched, size)
            break
    if font is None:
        font = pygame.font.SysFont(None, size, bold=bold)

    _FONT_CACHE[key] = font
    return font
