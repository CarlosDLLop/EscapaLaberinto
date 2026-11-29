# ui/sound_manager.py
import os
import pygame
from core.game_state import game_state
from core.settings import SOUNDS_DIR


class SoundManager:
    """
    Gestor seguro de efectos de sonido.
    Inicializa pygame.mixer de forma diferida y tolera entornos sin dispositivo de audio.
    """

    SOUND_FILES = {
        "move": "move.wav",
        "bump": "bump.wav",
        "hover": "hover.wav",
        "click": "click.wav",
        "pause": "pause.wav",
        "alert": "alert.wav",
        "win_level": "win_level.wav",
        "win_game": "win_game.wav",
        "caught": "caught.wav",
    }

    def __init__(self):
        self._initialized = False
        self._available = False
        self._sounds = {}

    def _ensure_init(self):
        if self._initialized:
            return
        self._initialized = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self._available = True
            self._load_all()
        except Exception:
            self._available = False

    def _load_all(self):
        for key, filename in self.SOUND_FILES.items():
            path = os.path.join(SOUNDS_DIR, filename)
            if os.path.isfile(path):
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(game_state.sound_volume)
                    self._sounds[key] = snd
                except Exception:
                    pass

    def play(self, key):
        if not game_state.sound_enabled:
            return
        self._ensure_init()
        if not self._available:
            return
        snd = self._sounds.get(key)
        if snd is not None:
            try:
                snd.set_volume(game_state.sound_volume)
                snd.play()
            except Exception:
                pass

    def toggle(self):
        enabled = game_state.toggle_sound()
        if enabled:
            self.play("click")
        return enabled


sound_manager = SoundManager()
