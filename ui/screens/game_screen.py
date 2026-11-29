# ui/screens/game_screen.py
import math
import random
import pygame
from core.game_state import GameStatus, game_state
from core.settings import (
    ACCENT_AMBER,
    ACCENT_CRIMSON,
    ACCENT_CYAN,
    ACCENT_EMERALD,
    ACCENT_VIOLET,
    BG_ALT_COLOR,
    BG_COLOR,
    BOARD_SIZE,
    BOARD_X,
    BOARD_Y,
    BOB_AMPLITUDE,
    BOB_SPEED,
    BORDER_BRIGHT,
    BORDER_COLOR,
    CELL_SIZE,
    GRID_HEIGHT,
    GRID_WIDTH,
    LERP_SPEED,
    SIDEBAR_WIDTH,
    SIDEBAR_X,
    SIDEBAR_Y,
    SURFACE_COLOR,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    TOP_BAR_HEIGHT,
    get_font,
)
from entities.agents.a_star_agent import AStarAgent
from entities.agents.logic_agent import LogicAgent
from entities.agents.minimax_agent import MinimaxAgent
from entities.player import Player
from ui.components import (
    Button,
    IconButton,
    ParticleSystem,
    blend_color,
    draw_keycap,
    draw_overlay_backdrop,
    draw_panel,
    wrap_text,
)
from ui.screens.screen import Screen
from ui.sound_manager import sound_manager
from ui.sprite_manager import sprite_manager


class GameScreen(Screen):
    """
    Pantalla principal de juego rediseñada.
    Compatible al 100% con el último commit de LogicAgent (percepción con pos_jugador_antes
    y monitoreo de la Base de Conocimiento en consola y en el HUD visual).
    """

    def __init__(self, screen, level_manager):
        super().__init__(screen)
        self.level_manager = level_manager
        self.width = screen.get_width()
        self.height = screen.get_height()

        self.board_x = BOARD_X
        self.board_y = BOARD_Y
        self.sidebar_x = SIDEBAR_X
        self.sidebar_y = SIDEBAR_Y

        self.tick = 0
        self.shake_frames = 0
        self.particles = ParticleSystem()
        self.player_trail = []

        # Telemetría visual de la BC para el Agente Lógico (Nivel 3)
        self.last_bc_percepciones = {"Arriba": False, "Abajo": False, "Izq": False, "Der": False}
        self.last_bc_pos_percibida = None

        # Botones HUD en barra superior derecha
        btn_y = (TOP_BAR_HEIGHT - 36) // 2
        self.btn_home = IconButton(self.width - 48, btn_y, 36, "home", "Menú Principal", ACCENT_CRIMSON)
        self.btn_sound = IconButton(self.width - 92, btn_y, 36, "sound_on", "Sonido (M)", ACCENT_EMERALD)
        self.btn_restart = IconButton(self.width - 136, btn_y, 36, "restart", "Reiniciar (R)", ACCENT_AMBER)
        self.btn_pause = IconButton(self.width - 180, btn_y, 36, "pause", "Pausa (P / ESC)", ACCENT_CYAN)
        self.hud_buttons = [self.btn_pause, self.btn_restart, self.btn_sound, self.btn_home]

        # Botones del menú de pausa
        cx, cy = self.width // 2, self.height // 2
        pw = 244
        self.btn_resume = Button(cx - pw // 2, cy - 68, pw, 42, "CONTINUAR", get_font(16, bold=True), ACCENT_CYAN, primary=True)
        self.btn_pause_restart = Button(cx - pw // 2, cy - 16, pw, 42, "REINICIAR NIVEL", get_font(15, bold=True), ACCENT_AMBER)
        self.btn_pause_sound = Button(cx - pw // 2, cy + 36, pw, 42, "SONIDO: ACTIVADO", get_font(15, bold=True), ACCENT_EMERALD)
        self.btn_pause_menu = Button(cx - pw // 2, cy + 88, pw, 42, "MENÚ PRINCIPAL", get_font(15, bold=True), ACCENT_CRIMSON)

        # Botones del modal de fin de nivel / captura / victoria
        self.btn_end_primary = Button(cx - 166, cy + 62, 166, 44, "SIGUIENTE NIVEL", get_font(15, bold=True), ACCENT_EMERALD, primary=True)
        self.btn_end_menu = Button(cx + 12, cy + 62, 154, 44, "MENÚ PRINCIPAL", get_font(15, bold=True), ACCENT_VIOLET)

        self._setup_level(reset_attempts=True)

    def _create_agent_for_level(self, level_num, agent_pos):
        if level_num == 1:
            return AStarAgent(*agent_pos)
        elif level_num == 2:
            return MinimaxAgent(*agent_pos)
        elif level_num == 3:
            return LogicAgent(*agent_pos)
        raise ValueError(f"Nivel no soportado: {level_num}")

    def _setup_level(self, reset_attempts=False):
        self.parser = self.level_manager.parser
        self.level_info = self.level_manager.get_level_info()
        self.player = Player(*self.parser.player_pos)
        self.agent = self._create_agent_for_level(
            self.level_manager.current_level,
            self.parser.agent_pos,
        )
        self.exit_pos = self.parser.exit_pos

        # Posiciones visuales interpoladas (en coordenadas de celda flotantes)
        self.vis_player_x = float(self.player.x)
        self.vis_player_y = float(self.player.y)
        self.vis_agent_x = float(self.agent.x)
        self.vis_agent_y = float(self.agent.y)

        self.player_trail = [(self.player.x, self.player.y)]
        self.particles.particles.clear()
        self.shake_frames = 0
        self.last_bc_percepciones = {"Arriba": False, "Abajo": False, "Izq": False, "Der": False}
        self.last_bc_pos_percibida = (self.player.x, self.player.y)

        self.game_over = False
        self.level_cleared = False
        self.campaign_completed = False
        self.paused = False
        self.message = ""

        game_state.start_level(self.level_manager.current_level, reset_attempts=reset_attempts)
        self._sync_ui_labels()

    def _sync_ui_labels(self):
        self.btn_sound.icon = "sound_on" if game_state.sound_enabled else "sound_off"
        self.btn_pause.icon = "play" if self.paused else "pause"
        self.btn_pause_sound.text = (
            "SONIDO: ACTIVADO" if game_state.sound_enabled else "SONIDO: SILENCIADO"
        )
        if self.campaign_completed:
            self.btn_end_primary.text = "JUGAR DE NUEVO"
            self.btn_end_primary.accent = ACCENT_CYAN
        elif self.level_cleared:
            self.btn_end_primary.text = "SIGUIENTE NIVEL"
            self.btn_end_primary.accent = ACCENT_EMERALD
        else:
            self.btn_end_primary.text = "REINTENTAR"
            self.btn_end_primary.accent = ACCENT_AMBER

    def _cell_center(self, gx, gy):
        return (
            self.board_x + gx * CELL_SIZE + CELL_SIZE // 2,
            self.board_y + gy * CELL_SIZE + CELL_SIZE // 2,
        )

    def _toggle_pause(self):
        if self.game_over:
            return
        self.paused = not self.paused
        game_state.set_status(GameStatus.PAUSED if self.paused else GameStatus.PLAYING)
        sound_manager.play("pause")
        self._sync_ui_labels()

    def _restart_current_level(self):
        self.level_manager.restart_level()
        game_state.register_retry()
        self._setup_level(reset_attempts=False)

    def _advance_or_restart_after_end(self):
        if self.level_cleared and not self.campaign_completed:
            if self.level_manager.next_level():
                self._setup_level(reset_attempts=True)
        elif self.campaign_completed:
            game_state.reset_campaign()
            self.level_manager.reset()
            self._setup_level(reset_attempts=True)
        else:
            self._restart_current_level()

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        self._sync_ui_labels()

        # Actualizar estado hover de botones activos
        for btn in self.hud_buttons:
            btn.update(mouse_pos)
        if self.paused:
            for btn in (
                self.btn_resume,
                self.btn_pause_restart,
                self.btn_pause_sound,
                self.btn_pause_menu,
            ):
                btn.update(mouse_pos)
        elif self.game_over:
            self.btn_end_primary.update(mouse_pos)
            self.btn_end_menu.update(mouse_pos)

        for event in events:
            if event.type == pygame.QUIT:
                return "QUIT"

            # 1. Eventos del menú de pausa
            if self.paused:
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_p):
                        self._toggle_pause()
                    elif event.key == pygame.K_r:
                        sound_manager.play("click")
                        self._restart_current_level()
                    elif event.key == pygame.K_m:
                        sound_manager.toggle()
                        self._sync_ui_labels()
                elif self.btn_resume.handle_event(event):
                    self._toggle_pause()
                elif self.btn_pause_restart.handle_event(event):
                    self._restart_current_level()
                elif self.btn_pause_sound.handle_event(event):
                    sound_manager.toggle()
                    self._sync_ui_labels()
                elif self.btn_pause_menu.handle_event(event):
                    return "START_SCREEN"
                continue

            # 2. Eventos de la barra HUD superior (siempre accesibles)
            if self.btn_pause.handle_event(event):
                self._toggle_pause()
                continue
            if self.btn_restart.handle_event(event):
                self._restart_current_level()
                continue
            if self.btn_sound.handle_event(event):
                sound_manager.toggle()
                self._sync_ui_labels()
                continue
            if self.btn_home.handle_event(event):
                return "START_SCREEN"

            # 3. Eventos cuando el nivel terminó (victoria / derrota / campaña completa)
            if self.game_over:
                if self.btn_end_primary.handle_event(event):
                    self._advance_or_restart_after_end()
                    continue
                if self.btn_end_menu.handle_event(event):
                    return "START_SCREEN"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        sound_manager.play("click")
                        return "START_SCREEN"
                    elif event.key == pygame.K_m:
                        sound_manager.toggle()
                        self._sync_ui_labels()
                    elif self.level_cleared and not self.campaign_completed:
                        if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            sound_manager.play("click")
                            self._advance_or_restart_after_end()
                    elif event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                        sound_manager.play("click")
                        self._advance_or_restart_after_end()
                continue

            # 4. Eventos durante la partida activa
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    self._toggle_pause()
                    continue
                if event.key == pygame.K_r:
                    sound_manager.play("click")
                    self._restart_current_level()
                    continue
                if event.key == pygame.K_m:
                    sound_manager.toggle()
                    self._sync_ui_labels()
                    continue

                dx, dy = 0, 0
                if event.key in (pygame.K_w, pygame.K_UP):
                    dy = -1
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    dy = 1
                elif event.key in (pygame.K_a, pygame.K_LEFT):
                    dx = -1
                elif event.key in (pygame.K_d, pygame.K_RIGHT):
                    dx = 1

                if dx != 0 or dy != 0:
                    self._execute_turn(dx, dy)

        return "GAME_SCREEN"

    def _execute_turn(self, dx, dy):
        """
        Ejecuta el turno estándar respetando la lógica del último commit:
        guarda pos_jugador_antes para el sensor del Nivel 3 (LogicAgent).
        """
        pos_jugador_antes = (self.player.x, self.player.y)
        movimiento_valido = self.player.move(dx, dy, self.parser)

        if not movimiento_valido:
            self.shake_frames = 6
            sound_manager.play("bump")
            return

        game_state.register_move()
        sound_manager.play("move")

        px, py = self._cell_center(self.player.x, self.player.y)
        self.particles.emit(px, py, ACCENT_CYAN, count=6, speed_min=0.5, speed_max=1.8, radius=2.5, life=18)
        self.player_trail.append((self.player.x, self.player.y))
        if len(self.player_trail) > 5:
            self.player_trail.pop(0)

        # 1. Evaluar si llegó a la salida o chocó con el agente
        self.check_game_state()
        if not self.game_over:
            # 2. Turno del agente (compatibilidad con LogicAgent usando pos_jugador_antes)
            pos_percibida = (
                pos_jugador_antes
                if isinstance(self.agent, LogicAgent)
                else (self.player.x, self.player.y)
            )
            if isinstance(self.agent, LogicAgent):
                percs, _, _ = self.agent.percibir_alrededor(pos_percibida, self.parser)
                self.last_bc_percepciones = percs
                self.last_bc_pos_percibida = pos_percibida

            self.agent.take_turn(pos_percibida, self.parser)
            # 3. Evaluar captura tras movimiento del agente
            self.check_game_state()

            if not self.game_over:
                dist = self.parser.manhattan_distance(
                    (self.player.x, self.player.y), (self.agent.x, self.agent.y)
                )
                if dist <= 2:
                    sound_manager.play("alert")

    def check_game_state(self):
        lvl = self.level_manager.current_level
        if (self.player.x, self.player.y) == self.exit_pos:
            self.game_over = True
            self.level_cleared = True
            game_state.record_level_clear(lvl)
            ex, ey = self._cell_center(*self.exit_pos)
            self.particles.emit(ex, ey, ACCENT_EMERALD, count=28, speed_min=1.2, speed_max=4.2, radius=4, life=42)
            if lvl < self.level_manager.max_levels:
                game_state.set_status(GameStatus.LEVEL_CLEARED)
                sound_manager.play("win_level")
                self.message = f"¡NIVEL {lvl} COMPLETADO!"
            else:
                self.campaign_completed = True
                game_state.set_status(GameStatus.VICTORY)
                sound_manager.play("win_game")
                self.message = "¡LABERINTO SUPERADO!"
            self._sync_ui_labels()
        elif (self.agent.x, self.agent.y) == (self.player.x, self.player.y):
            self.game_over = True
            self.level_cleared = False
            self.shake_frames = 12
            game_state.set_status(GameStatus.GAME_OVER)
            sound_manager.play("caught")
            px, py = self._cell_center(self.player.x, self.player.y)
            self.particles.emit(px, py, ACCENT_CRIMSON, count=26, speed_min=1.2, speed_max=4.0, radius=4, life=36)
            self.message = "¡HAS SIDO CAPTURADO!"
            self._sync_ui_labels()

    def update(self):
        self.tick += 1
        if self.shake_frames > 0:
            self.shake_frames -= 1

        # Interpolación visual suave de entidades
        self.vis_player_x += (self.player.x - self.vis_player_x) * LERP_SPEED
        self.vis_player_y += (self.player.y - self.vis_player_y) * LERP_SPEED
        self.vis_agent_x += (self.agent.x - self.vis_agent_x) * LERP_SPEED
        self.vis_agent_y += (self.agent.y - self.vis_agent_y) * LERP_SPEED

        self.particles.update()

    def _draw_top_bar(self):
        bar_rect = pygame.Rect(0, 0, self.width, TOP_BAR_HEIGHT)
        pygame.draw.rect(self.screen, BG_ALT_COLOR, bar_rect)
        pygame.draw.line(self.screen, BORDER_COLOR, (0, TOP_BAR_HEIGHT - 1), (self.width, TOP_BAR_HEIGHT - 1), 1)

        accent = self.level_info["accent_color"]
        lvl = self.level_manager.current_level

        # Pill del nivel
        pill_font = get_font(13, bold=True, mono=True)
        pill_txt = pill_font.render(f"NIVEL {lvl}/{self.level_manager.max_levels}", True, accent)
        pill_rect = pygame.Rect(24, 15, pill_txt.get_width() + 22, 30)
        pygame.draw.rect(self.screen, blend_color(SURFACE_COLOR, accent, 0.16), pill_rect, border_radius=8)
        pygame.draw.rect(self.screen, accent, pill_rect, 1, border_radius=8)
        self.screen.blit(pill_txt, pill_txt.get_rect(center=pill_rect.center))

        # Título del nivel
        title_s = get_font(18, bold=True).render(self.level_info["title"], True, TEXT_PRIMARY)
        self.screen.blit(title_s, (pill_rect.right + 14, 18))

        # Contador rápido de turnos en barra superior
        turns_txt = get_font(13, bold=True, mono=True).render(
            f"TURNOS: {game_state.moves_current_level}", True, TEXT_SECONDARY
        )
        turns_rect = pygame.Rect(self.btn_pause.rect.x - turns_txt.get_width() - 32, 16, turns_txt.get_width() + 20, 28)
        pygame.draw.rect(self.screen, SURFACE_COLOR, turns_rect, border_radius=7)
        pygame.draw.rect(self.screen, BORDER_COLOR, turns_rect, 1, border_radius=7)
        self.screen.blit(turns_txt, turns_txt.get_rect(center=turns_rect.center))

        # Botones HUD
        for btn in self.hud_buttons:
            btn.draw(self.screen)

    def _draw_board(self):
        shake_x = random.randint(-3, 3) if self.shake_frames > 0 else 0
        shake_y = random.randint(-2, 2) if self.shake_frames > 0 else 0
        ox = self.board_x + shake_x
        oy = self.board_y + shake_y

        accent = self.level_info["accent_color"]
        dist = self.parser.manhattan_distance((self.player.x, self.player.y), (self.agent.x, self.agent.y))
        danger = dist <= 2 and not self.game_over

        # Marco exterior del tablero con brillo reactivo al peligro
        frame_rect = pygame.Rect(ox - 4, oy - 4, BOARD_SIZE + 8, BOARD_SIZE + 8)
        if danger:
            pulse = 0.5 + 0.5 * math.sin(self.tick * 0.22)
            frame_border = blend_color(ACCENT_CRIMSON, (255, 190, 190), pulse * 0.4)
        else:
            frame_border = blend_color(BORDER_BRIGHT, accent, 0.45)

        pygame.draw.rect(self.screen, (10, 12, 22), frame_rect, border_radius=8)
        pygame.draw.rect(self.screen, frame_border, frame_rect, 2, border_radius=8)

        wall_tile = sprite_manager.get("wall_tile", CELL_SIZE)
        floor_tile = sprite_manager.get("floor_tile", CELL_SIZE)
        grid = self.parser.grid

        # 1. Suelo y muros
        for row in range(GRID_HEIGHT):
            for col in range(GRID_WIDTH):
                tx = ox + col * CELL_SIZE
                ty = oy + row * CELL_SIZE
                if grid[row][col] == "#":
                    self.screen.blit(wall_tile, (tx, ty))
                else:
                    self.screen.blit(floor_tile, (tx, ty))

        # 2. Indicadores visuales del agente lógico (patrulla + sensores ortogonales)
        if isinstance(self.agent, LogicAgent) and game_state.show_sensor_overlay:
            for px_c, py_c in self.agent.patrol_route:
                cx = ox + px_c * CELL_SIZE + CELL_SIZE // 2
                cy = oy + py_c * CELL_SIZE + CELL_SIZE // 2
                dot = pygame.Surface((14, 14), pygame.SRCALPHA)
                pygame.draw.circle(dot, (*ACCENT_EMERALD, 65), (7, 7), 4)
                self.screen.blit(dot, (cx - 7, cy - 7))

            sensor_surf = pygame.Surface((CELL_SIZE - 6, CELL_SIZE - 6), pygame.SRCALPHA)
            is_chasing = self.agent.last_inference.startswith("BC |= Mover")
            s_col = ACCENT_CRIMSON if is_chasing else ACCENT_EMERALD
            pygame.draw.rect(sensor_surf, (*s_col, 26), sensor_surf.get_rect(), border_radius=6)
            pygame.draw.rect(sensor_surf, (*s_col, 85), sensor_surf.get_rect(), 1, border_radius=6)
            for sx, sy in self.parser.get_orthogonal_walkable(self.agent.x, self.agent.y):
                self.screen.blit(sensor_surf, (ox + sx * CELL_SIZE + 3, oy + sy * CELL_SIZE + 3))

        # 3. Estela sutil del jugador
        for idx, (tx_c, ty_c) in enumerate(self.player_trail[:-1]):
            alpha = int(28 + (idx / max(1, len(self.player_trail))) * 40)
            cx = ox + tx_c * CELL_SIZE + CELL_SIZE // 2
            cy = oy + ty_c * CELL_SIZE + CELL_SIZE // 2
            crumb = pygame.Surface((12, 12), pygame.SRCALPHA)
            pygame.draw.circle(crumb, (*ACCENT_CYAN, alpha), (6, 6), 4)
            self.screen.blit(crumb, (cx - 6, cy - 6))

        # 4. Portal de salida animado
        ex = ox + self.exit_pos[0] * CELL_SIZE + CELL_SIZE // 2
        ey = oy + self.exit_pos[1] * CELL_SIZE + CELL_SIZE // 2
        pulse_r = int(19 + math.sin(self.tick * 0.1) * 3)
        ring = pygame.Surface((48, 48), pygame.SRCALPHA)
        pygame.draw.circle(ring, (*ACCENT_EMERALD, 75), (24, 24), pulse_r, 2)
        self.screen.blit(ring, (ex - 24, ey - 24))
        exit_sprite = sprite_manager.get("exit_portal", CELL_SIZE - 4)
        self.screen.blit(exit_sprite, exit_sprite.get_rect(center=(ex, ey)))

        # 5. Entidades con interpolación y flotación suave
        bob_p = math.sin(self.tick * BOB_SPEED) * BOB_AMPLITUDE
        bob_a = math.sin(self.tick * BOB_SPEED + 2.0) * BOB_AMPLITUDE

        p_cx = ox + self.vis_player_x * CELL_SIZE + CELL_SIZE / 2
        p_cy = oy + self.vis_player_y * CELL_SIZE + CELL_SIZE / 2 + bob_p
        player_sprite = sprite_manager.get("player", CELL_SIZE - 4)
        self.screen.blit(player_sprite, player_sprite.get_rect(center=(int(p_cx), int(p_cy))))

        a_cx = ox + self.vis_agent_x * CELL_SIZE + CELL_SIZE / 2
        a_cy = oy + self.vis_agent_y * CELL_SIZE + CELL_SIZE / 2 + bob_a
        agent_sprite = sprite_manager.get(self.level_info["sprite_key"], CELL_SIZE - 2)
        self.screen.blit(agent_sprite, agent_sprite.get_rect(center=(int(a_cx), int(a_cy))))

        # 6. Partículas sobre el tablero
        self.particles.draw(self.screen)

    def _draw_sidebar(self):
        sx, sy, sw = self.sidebar_x, self.sidebar_y, SIDEBAR_WIDTH
        accent = self.level_info["accent_color"]

        # --- Tarjeta 1: Agente Activo y Telemetría de IA ---
        is_logic = isinstance(self.agent, LogicAgent)
        agent_card_h = 246 if is_logic else 224
        agent_card = pygame.Rect(sx, sy, sw, agent_card_h)
        draw_panel(self.screen, agent_card, accent_top=accent)

        # Cabecera con sprite del agente
        sp = sprite_manager.get(self.level_info["sprite_key"], 46)
        badge_bg = pygame.Rect(sx + 14, sy + 18, 52, 52)
        pygame.draw.rect(self.screen, (16, 20, 34), badge_bg, border_radius=10)
        pygame.draw.rect(self.screen, accent, badge_bg, 1, border_radius=10)
        self.screen.blit(sp, sp.get_rect(center=badge_bg.center))

        self.screen.blit(get_font(15, bold=True).render(self.level_info["agent_name"], True, TEXT_PRIMARY), (sx + 76, sy + 20))
        self.screen.blit(get_font(11, bold=True, mono=True).render(self.level_info["algorithm"], True, accent), (sx + 76, sy + 42))

        # Descripción breve
        desc_font = get_font(12)
        y = sy + 80
        for line in wrap_text(self.level_info["description"], desc_font, sw - 28)[:2]:
            self.screen.blit(desc_font.render(line, True, TEXT_SECONDARY), (sx + 14, y))
            y += 16

        # Barra de proximidad / nivel de amenaza
        dist_agent = self.parser.manhattan_distance((self.player.x, self.player.y), (self.agent.x, self.agent.y))
        threat = max(0.0, min(1.0, (10 - dist_agent) / 9.0))
        threat_col = ACCENT_CRIMSON if dist_agent <= 2 else (ACCENT_AMBER if dist_agent <= 4 else ACCENT_EMERALD)

        y = sy + 122
        self.screen.blit(get_font(11, bold=True, mono=True).render("PROXIMIDAD AGENTE", True, TEXT_MUTED), (sx + 14, y))
        dist_lbl = get_font(11, bold=True, mono=True).render(f"{dist_agent} celdas", True, threat_col)
        self.screen.blit(dist_lbl, (sx + sw - dist_lbl.get_width() - 14, y))

        bar_bg = pygame.Rect(sx + 14, y + 17, sw - 28, 7)
        pygame.draw.rect(self.screen, (16, 20, 34), bar_bg, border_radius=4)
        fill_w = max(6, int((sw - 28) * threat))
        pygame.draw.rect(self.screen, threat_col, (bar_bg.x, bar_bg.y, fill_w, 7), border_radius=4)

        # Monitor de BC para Nivel 3 o consejo táctico para Niveles 1 y 2
        info_h = 74 if is_logic else 48
        info_box = pygame.Rect(sx + 14, sy + 158, sw - 28, info_h)
        pygame.draw.rect(self.screen, (16, 20, 34), info_box, border_radius=8)
        pygame.draw.rect(self.screen, BORDER_COLOR, info_box, 1, border_radius=8)

        if is_logic:
            chasing = self.agent.last_inference.startswith("BC |= Mover")
            inf_col = ACCENT_CRIMSON if chasing else ACCENT_EMERALD
            self.screen.blit(
                get_font(10, bold=True, mono=True).render("MONITOR BC (TELL / ASK)", True, TEXT_MUTED),
                (info_box.x + 10, info_box.y + 6),
            )
            self.screen.blit(
                get_font(13, bold=True, mono=True).render(self.agent.last_inference, True, inf_col),
                (info_box.x + 10, info_box.y + 22),
            )
            # Indicadores en vivo de los 4 sensores (Perc_Arriba/Abajo/Izq/Der)
            pill_labels = [("Ar", "Arriba"), ("Ab", "Abajo"), ("Iz", "Izq"), ("De", "Der")]
            px_i = info_box.x + 10
            py_i = info_box.y + 44
            s_font = get_font(10, bold=True, mono=True)
            for short, key in pill_labels:
                active = self.last_bc_percepciones.get(key, False)
                p_col = ACCENT_CRIMSON if active else TEXT_MUTED
                p_bg = blend_color((16, 20, 34), ACCENT_CRIMSON, 0.25) if active else (24, 30, 48)
                pr = pygame.Rect(px_i, py_i, 46, 20)
                pygame.draw.rect(self.screen, p_bg, pr, border_radius=5)
                pygame.draw.rect(self.screen, p_col, pr, 1, border_radius=5)
                val_txt = s_font.render(f"{short}:{'1' if active else '0'}", True, p_col if not active else TEXT_PRIMARY)
                self.screen.blit(val_txt, val_txt.get_rect(center=pr.center))
                px_i += 51
        else:
            self.screen.blit(get_font(10, bold=True, mono=True).render("CONSEJO TÁCTICO", True, TEXT_MUTED), (info_box.x + 10, info_box.y + 6))
            tip_lines = wrap_text(self.level_info["tip"], get_font(11), info_box.width - 18)[:2]
            for i, tl in enumerate(tip_lines):
                self.screen.blit(get_font(11).render(tl, True, TEXT_SECONDARY), (info_box.x + 10, info_box.y + 20 + i * 13))

        # --- Tarjeta 2: Estadísticas de la partida ---
        stats_y = sy + agent_card_h + 10
        stats_h = 102 if is_logic else 112
        stats_card = pygame.Rect(sx, stats_y, sw, stats_h)
        draw_panel(self.screen, stats_card, accent_top=ACCENT_CYAN)

        dist_exit = self.parser.manhattan_distance((self.player.x, self.player.y), self.exit_pos)
        best = game_state.get_best_moves(self.level_manager.current_level)
        stats = [
            ("MOVIMIENTOS", str(game_state.moves_current_level), ACCENT_CYAN),
            ("A LA SALIDA", f"{dist_exit} cel.", ACCENT_EMERALD),
            ("INTENTO", f"#{game_state.attempts_current_level}", TEXT_PRIMARY),
            ("RÉCORD", str(best) if best is not None else "—", ACCENT_AMBER),
        ]
        row_step = 42 if is_logic else 46
        for idx, (lbl, val, col) in enumerate(stats):
            col_i = idx % 2
            row_i = idx // 2
            cx = sx + 14 + col_i * 114
            cy = stats_card.y + 13 + row_i * row_step
            self.screen.blit(get_font(10, bold=True, mono=True).render(lbl, True, TEXT_MUTED), (cx, cy))
            self.screen.blit(get_font(16, bold=True, mono=True).render(val, True, col), (cx, cy + 14))

        # --- Tarjeta 3: Controles rápidos ---
        ctrl_y = stats_y + stats_h + 10
        ctrl_h = (sy + BOARD_SIZE) - ctrl_y
        ctrl_card = pygame.Rect(sx, ctrl_y, sw, ctrl_h)
        draw_panel(self.screen, ctrl_card)
        self.screen.blit(get_font(11, bold=True, mono=True).render("CONTROLES", True, TEXT_MUTED), (sx + 14, ctrl_card.y + 9))

        rows = [
            ("WASD / ↑↓←→", "Mover", ACCENT_CYAN),
            ("P / ESC", "Pausa", ACCENT_AMBER),
            ("R  ·  M", "Reiniciar / Audio", ACCENT_VIOLET),
        ]
        ry = ctrl_card.y + 30
        step_r = 26 if is_logic else 28
        for key, desc, col in rows:
            kw = draw_keycap(self.screen, sx + 14, ry, key, font=get_font(11, bold=True, mono=True), accent=col)
            self.screen.blit(get_font(12).render(desc, True, TEXT_SECONDARY), (sx + 22 + kw, ry + 4))
            ry += step_r

    def _draw_pause_modal(self):
        draw_overlay_backdrop(self.screen, alpha=185)
        modal = pygame.Rect(0, 0, 340, 326)
        modal.center = (self.width // 2, self.height // 2)
        draw_panel(self.screen, modal, fill=(19, 24, 40), border=ACCENT_AMBER, radius=14, accent_top=ACCENT_AMBER)

        title = get_font(24, bold=True).render("JUEGO EN PAUSA", True, TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(center=(modal.centerx, modal.y + 38)))

        sub = get_font(13).render(
            f"Nivel {self.level_manager.current_level} · {self.level_info['agent_name']}",
            True,
            TEXT_SECONDARY,
        )
        self.screen.blit(sub, sub.get_rect(center=(modal.centerx, modal.y + 66)))

        self.btn_resume.draw(self.screen)
        self.btn_pause_restart.draw(self.screen)
        self.btn_pause_sound.draw(self.screen)
        self.btn_pause_menu.draw(self.screen)

    def _draw_end_modal(self):
        draw_overlay_backdrop(self.screen, alpha=182)
        accent = ACCENT_EMERALD if self.level_cleared else ACCENT_CRIMSON

        modal = pygame.Rect(0, 0, 420, 270)
        modal.center = (self.width // 2, self.height // 2)
        draw_panel(self.screen, modal, fill=(19, 24, 40), border=accent, radius=14, accent_top=accent)

        sp_key = "exit_portal" if self.level_cleared else self.level_info["sprite_key"]
        sp = sprite_manager.get(sp_key, 52)
        self.screen.blit(sp, sp.get_rect(center=(modal.centerx, modal.y + 48)))

        title = get_font(24, bold=True).render(self.message, True, accent)
        self.screen.blit(title, title.get_rect(center=(modal.centerx, modal.y + 98)))

        if self.campaign_completed:
            sub_str = f"Completaste los 3 niveles en {game_state.total_moves} turnos totales."
        elif self.level_cleared:
            best = game_state.get_best_moves(self.level_manager.current_level)
            sub_str = f"Turnos: {game_state.moves_current_level}  ·  Récord del nivel: {best}"
        else:
            sub_str = f"{self.level_info['agent_name']} te interceptó en el turno {game_state.moves_current_level}."

        sub = get_font(14).render(sub_str, True, TEXT_SECONDARY)
        self.screen.blit(sub, sub.get_rect(center=(modal.centerx, modal.y + 132)))

        hint_key = "ENTER para continuar" if (self.level_cleared and not self.campaign_completed) else "R o ENTER para reintentar"
        hint = get_font(12, mono=True).render(f"[{hint_key}]  ·  [ESC Menú]", True, TEXT_MUTED)
        self.screen.blit(hint, hint.get_rect(center=(modal.centerx, modal.y + 162)))

        self.btn_end_primary.draw(self.screen)
        self.btn_end_menu.draw(self.screen)

    def draw(self):
        self.screen.fill(BG_COLOR)
        self._draw_top_bar()
        self._draw_board()
        self._draw_sidebar()

        if self.paused:
            self._draw_pause_modal()
        elif self.game_over:
            self._draw_end_modal()
        else:
            for btn in self.hud_buttons:
                btn.draw_tooltip(self.screen)