# core/settings.py

# ==========================================
# CONFIGURACIÓN DE LA VENTANA
# ==========================================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WINDOW_TITLE = "Proyecto Final: Escape del Laberinto - IA"

# ==========================================
# CONFIGURACIÓN DE LA CUADRÍCULA
# ==========================================
# Dimensiones obligatorias para los 3 niveles[cite: 1, 3]
GRID_WIDTH = 10
GRID_HEIGHT = 10
CELL_SIZE = 60  # 10 celdas x 60px = 600px de área de juego

# ==========================================
# PALETA DE COLORES (Pixel Ahui / Twilight)
# ==========================================
# Fondos y superficies
BG_COLOR = (15, 17, 26)          # #0F111A - Fondo principal
SURFACE_COLOR = (27, 30, 47)     # #1B1E2F - Muros y obstáculos (#)
GRID_LINE_COLOR = (40, 42, 54)   # Líneas divisorias de la cuadrícula

# Entidades
PLAYER_COLOR = (0, 240, 255)     # #00F0FF - Jugador humano (P)
AGENT_COLOR = (125, 91, 166)     # #7D5BA6 - Agente perseguidor (G)
EXIT_COLOR = (224, 230, 237)     # #E0E6ED - Salida (E)

# Tipografía y UI
TEXT_COLOR = (224, 230, 237)     # #E0E6ED - Texto general
TITLE_COLOR = (0, 240, 255)      # #00F0FF - Título principal
HOVER_COLOR = (125, 91, 166)     # #7D5BA6 - Botones al pasar el cursor