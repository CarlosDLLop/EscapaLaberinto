# core/game_state.py
from enum import Enum


class GameStatus(Enum):
    MENU = "MENU"
    PLAYING = "PLAYING"
    PAUSED = "PAUSED"
    LEVEL_CLEARED = "LEVEL_CLEARED"
    GAME_OVER = "GAME_OVER"
    VICTORY = "VICTORY"


class GameState:
    """
    Estado global ligero compartido entre pantallas (menú, juego, pausa, audio y récords).
    Permite persistir preferencias de UX (sonido, nivel inicial, récords de sesión)
    entre transiciones de pantalla sin modificar main.py.
    """

    def __init__(self):
        self.status = GameStatus.MENU
        self.sound_enabled = True
        self.sound_volume = 0.55
        self.selected_start_level = 1

        # Estadísticas de la partida actual
        self.moves_current_level = 0
        self.total_moves = 0
        self.attempts_current_level = 1
        self.best_moves = {}  # {level_num: min_moves}
        self.show_sensor_overlay = True

    def set_status(self, status):
        self.status = status

    def start_level(self, level_num, reset_attempts=False):
        self.status = GameStatus.PLAYING
        self.moves_current_level = 0
        if reset_attempts:
            self.attempts_current_level = 1

    def register_move(self):
        self.moves_current_level += 1
        self.total_moves += 1

    def register_retry(self):
        self.attempts_current_level += 1
        self.moves_current_level = 0
        self.status = GameStatus.PLAYING

    def record_level_clear(self, level_num):
        prev = self.best_moves.get(level_num)
        if prev is None or self.moves_current_level < prev:
            self.best_moves[level_num] = self.moves_current_level

    def get_best_moves(self, level_num):
        return self.best_moves.get(level_num)

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled

    def reset_campaign(self):
        self.moves_current_level = 0
        self.total_moves = 0
        self.attempts_current_level = 1
        self.selected_start_level = 1
        self.status = GameStatus.PLAYING


# Instancia compartida para que StartScreen, GameScreen y LevelManager compartan UX
game_state = GameState()
