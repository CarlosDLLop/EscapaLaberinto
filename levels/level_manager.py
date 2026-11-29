# levels/level_manager.py
from core.game_state import game_state
from core.settings import ACCENT_CRIMSON, ACCENT_EMERALD, ACCENT_VIOLET
from levels.grid_parser import LevelParser

LEVEL_1_STR = """
....#..G.E
.....#....
..#.......
......#...
...#......
.....##...
..##......
......#...
...#..#...
P..#......
"""

LEVEL_2_STR = """
......G..E
.##...#...
...#..#...
.#.#......
.#...##...
...#......
##.#.###..
...#......
.##..#..#.
P....#....
"""

LEVEL_3_STR = """
......#..E
......#G..
....#.....
......#...
...#......
.....#....
.##..#....
.....#....
..##......
P.........
"""

LEVELS = {
    1: LEVEL_1_STR,
    2: LEVEL_2_STR,
    3: LEVEL_3_STR,
}

LEVEL_METADATA = {
    1: {
        "number": 1,
        "title": "Búsqueda Heurística A*",
        "short_title": "Nivel 1 · A*",
        "agent_name": "Rastreador A*",
        "algorithm": "A* (Manhattan)",
        "description": "Calcula la ruta óptima más corta hacia ti en cada turno.",
        "tip": "Usa los muros para hacerlo rodear rumbo al portal.",
        "accent_color": ACCENT_VIOLET,
        "sprite_key": "agent_astar",
    },
    2: {
        "number": 2,
        "title": "Búsqueda Adversarial",
        "short_title": "Nivel 2 · Minimax",
        "agent_name": "Estratega Minimax",
        "algorithm": "Minimax Alfa-Beta (d=4)",
        "description": "Anticipa tus pasos y bloquea tu camino hacia la salida.",
        "tip": "Cambia de flanco para dividir su defensa del portal.",
        "accent_color": ACCENT_CRIMSON,
        "sprite_key": "agent_minimax",
    },
    3: {
        "number": 3,
        "title": "Lógica Proposicional",
        "short_title": "Nivel 3 · Lógica",
        "agent_name": "Guardián Lógico",
        "algorithm": "Base de Conoc. (TELL/ASK)",
        "description": "Patrulla el portal y captura si te detecta adyacente.",
        "tip": "Observa su patrulla y cruza al despejar el pasillo.",
        "accent_color": ACCENT_EMERALD,
        "sprite_key": "agent_logic",
    },
}


class LevelManager:
    def __init__(self, start_level=None):
        self.max_levels = len(LEVELS)
        initial = start_level if start_level in LEVELS else game_state.selected_start_level
        if initial not in LEVELS:
            initial = 1
        self.current_level = initial
        self.parser = LevelParser(LEVELS[self.current_level])

    def load_level(self, level_number):
        if level_number in LEVELS:
            self.current_level = level_number
            self.parser = LevelParser(LEVELS[self.current_level])
            return True
        return False

    def restart_level(self):
        return self.load_level(self.current_level)

    def next_level(self):
        if self.current_level < self.max_levels:
            return self.load_level(self.current_level + 1)
        return False

    def reset(self):
        game_state.selected_start_level = 1
        self.load_level(1)

    def get_current_grid(self):
        return self.parser.grid

    def get_level_info(self, level_number=None):
        lvl = self.current_level if level_number is None else level_number
        return LEVEL_METADATA.get(lvl, LEVEL_METADATA[1])