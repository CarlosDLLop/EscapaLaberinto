# ui/screens/screen.py
from abc import ABC, abstractmethod


class Screen(ABC):
    """
    Clase base abstracta para todas las pantallas del juego.
    Aplica el patrón State para que el gestor principal pueda intercambiarlas.
    """

    def __init__(self, screen_surface):
        self.screen = screen_surface

    def on_enter(self):
        """Hook opcional ejecutado al entrar a la pantalla."""
        pass

    def on_exit(self):
        """Hook opcional ejecutado al salir de la pantalla."""
        pass

    @abstractmethod
    def handle_events(self, events):
        """
        Procesa la entrada del usuario (teclado, ratón).
        Debe retornar una cadena con el nombre del siguiente estado
        (ej. "GAME_SCREEN", "START_SCREEN", "QUIT") o el estado actual.
        """
        pass

    @abstractmethod
    def update(self):
        """Actualiza la lógica y animaciones de la pantalla."""
        pass

    @abstractmethod
    def draw(self):
        """Renderiza los elementos gráficos en la superficie principal."""
        pass