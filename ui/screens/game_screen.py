# ui/screens/game_screen.py
import pygame
from core.settings import *
from entities.player import Player
from entities.agents.a_star_agent import AStarAgent

class GameScreen:
    def __init__(self, screen, level_manager):
        self.screen = screen
        self.level_manager = level_manager
        self.parser = level_manager.parser
        
        self.offset_x = (screen.get_width() - (GRID_WIDTH * CELL_SIZE)) // 2
        self.offset_y = (screen.get_height() - (GRID_HEIGHT * CELL_SIZE)) // 2
        
        self.player = Player(*self.parser.player_pos)
        self.agent = AStarAgent(*self.parser.agent_pos)
        self.exit_pos = self.parser.exit_pos
        
        self.game_over = False
        self.paused = False
        self.message = ""
        
        self.font_main = pygame.font.SysFont("consolas", 48, bold=True)
        self.font_sub = pygame.font.SysFont("consolas", 24)

    def reset_level(self):
        """Restablece las posiciones iniciales y quita los estados de pausa/fin."""
        self.player.x, self.player.y = self.parser.player_pos
        self.agent.x, self.agent.y = self.parser.agent_pos
        self.game_over = False
        self.paused = False
        self.message = ""

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                return "QUIT"
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "START_SCREEN"
                
                # Tecla R: Reinicio manual en cualquier momento
                if event.key == pygame.K_r:
                    self.reset_level()
                    continue
                
                # Tecla P: Pausa (solo se puede pausar si el juego no ha terminado)
                if event.key == pygame.K_p and not self.game_over:
                    self.paused = not self.paused
                    continue
                
                # Movimiento (bloqueado si está pausado o si el juego terminó)
                if not self.game_over and not self.paused:
                    dx, dy = 0, 0
                    if event.key in [pygame.K_w, pygame.K_UP]: dy = -1
                    elif event.key in [pygame.K_s, pygame.K_DOWN]: dy = 1
                    elif event.key in [pygame.K_a, pygame.K_LEFT]: dx = -1
                    elif event.key in [pygame.K_d, pygame.K_RIGHT]: dx = 1
                    
                    if dx != 0 or dy != 0:
                        movimiento_valido = self.player.move(dx, dy, self.parser)
                        if movimiento_valido:
                            self.agent.take_turn((self.player.x, self.player.y), self.parser)
                            self.check_game_state()
                            
        return "GAME_SCREEN"

    def check_game_state(self):
        if (self.player.x, self.player.y) == self.exit_pos:
            self.game_over = True
            self.message = "NIVEL COMPLETADO"
        elif (self.agent.x, self.agent.y) == (self.player.x, self.player.y):
            self.game_over = True
            self.message = "CAPTURADO"

    def update(self):
        pass

    def draw(self):
        self.screen.fill(BG_COLOR)
        grid = self.parser.grid

        # 1. Escenario estático
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                char = grid[row][col]
                rect = pygame.Rect(self.offset_x + (col * CELL_SIZE), 
                                   self.offset_y + (row * CELL_SIZE), 
                                   CELL_SIZE, CELL_SIZE)
                
                if char == '#':
                    pygame.draw.rect(self.screen, SURFACE_COLOR, rect)
                else:
                    pygame.draw.rect(self.screen, GRID_LINE_COLOR, rect, 1)

        # Dibujar salida
        exit_rect = pygame.Rect(self.offset_x + (self.exit_pos[0] * CELL_SIZE),
                                self.offset_y + (self.exit_pos[1] * CELL_SIZE),
                                CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, EXIT_COLOR, exit_rect)

        # 2. Entidades dinámicas
        player_rect = pygame.Rect(self.offset_x + (self.player.x * CELL_SIZE) + 5,
                                  self.offset_y + (self.player.y * CELL_SIZE) + 5,
                                  CELL_SIZE - 10, CELL_SIZE - 10)
        pygame.draw.rect(self.screen, PLAYER_COLOR, player_rect, border_radius=8)

        agent_rect = pygame.Rect(self.offset_x + (self.agent.x * CELL_SIZE) + 5,
                                 self.offset_y + (self.agent.y * CELL_SIZE) + 5,
                                 CELL_SIZE - 10, CELL_SIZE - 10)
        pygame.draw.rect(self.screen, AGENT_COLOR, agent_rect, border_radius=8)

        # 3. Superposiciones de texto (Pausa y Fin de Juego)
        if self.paused and not self.game_over:
            self.draw_overlay("PAUSADO", "Presiona P para continuar")
            
        elif self.game_over:
            self.draw_overlay(self.message, "Presiona R para reiniciar o ESC para salir")

    def draw_overlay(self, main_text, sub_text):
        """Dibuja un panel semitransparente con texto centrado para los menús superpuestos."""
        overlay = pygame.Surface((self.screen.get_width(), self.screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180)) # Negro con transparencia
        self.screen.blit(overlay, (0, 0))

        # Texto principal
        main_surf = self.font_main.render(main_text, True, TITLE_COLOR)
        main_rect = main_surf.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2 - 20))
        self.screen.blit(main_surf, main_rect)

        # Texto secundario
        sub_surf = self.font_sub.render(sub_text, True, TEXT_COLOR)
        sub_rect = sub_surf.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2 + 30))
        self.screen.blit(sub_surf, sub_rect)