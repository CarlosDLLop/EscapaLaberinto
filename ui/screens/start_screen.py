# ui/screens/start_screen.py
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
    BG_COLOR,
    BORDER_BRIGHT,
    BORDER_COLOR,
    FPS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SURFACE_COLOR,
    SURFACE_HOVER,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    get_font,
)
from levels.level_manager import LEVEL_METADATA
from ui.components import (
    Button,
    IconButton,
    blend_color,
    draw_keycap,
    draw_overlay_backdrop,
    draw_panel,
    wrap_text,
)
from ui.screens.screen import Screen
from ui.sound_manager import sound_manager
from ui.sprite_manager import sprite_manager


class StartScreen(Screen):
    """
    Pantalla de inicio rediseñada para 'Escape del Laberinto'.
    Incluye selección visual de nivel con sprites de los 3 agentes de IA,
    control de sonido, modal de controles y navegación por teclado y ratón.
    """

    def __init__(self, screen):
        super().__init__(screen)
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.tick = 0
        self.show_help = False
        self.hovered_card = None

        game_state.set_status(GameStatus.MENU)

        # Nodos decorativos flotantes del fondo
        rng = random.Random(42)
        self.bg_nodes = [
            {
                "x": rng.uniform(30, self.width - 30),
                "y": rng.uniform(30, self.height - 30),
                "vy": rng.uniform(-0.35, -0.12),
                "r": rng.choice([2, 2, 3]),
                "color": rng.choice([ACCENT_CYAN, ACCENT_VIOLET, ACCENT_EMERALD]),
                "phase": rng.uniform(0, math.tau),
            }
            for _ in range(28)
        ]

        # Rectángulos de las 3 tarjetas de nivel
        card_w, card_h, gap = 222, 188, 18
        total_w = card_w * 3 + gap * 2
        start_x = (self.width - total_w) // 2
        self.level_cards = []
        for idx, lvl_num in enumerate((1, 2, 3)):
            rect = pygame.Rect(start_x + idx * (card_w + gap), 188, card_w, card_h)
            self.level_cards.append((lvl_num, rect))

        # Botones principales
        btn_y = 414
        btn_h = 50
        play_w, help_w, quit_w = 240, 165, 140
        btn_gap = 18
        row_x = (self.width - (play_w + help_w + quit_w + btn_gap * 2)) // 2

        self.btn_play = Button(
            row_x, btn_y, play_w, btn_h, "JUGAR", get_font(18, bold=True), ACCENT_CYAN, primary=True
        )
        self.btn_help = Button(
            row_x + play_w + btn_gap,
            btn_y,
            help_w,
            btn_h,
            "CONTROLES",
            get_font(16, bold=True),
            ACCENT_VIOLET,
        )
        self.btn_quit = Button(
            row_x + play_w + help_w + btn_gap * 2,
            btn_y,
            quit_w,
            btn_h,
            "SALIR",
            get_font(16, bold=True),
            ACCENT_CRIMSON,
        )

        # Botones rápidos en esquina superior derecha
        self.btn_sound = IconButton(
            self.width - 54,
            18,
            36,
            "sound_on" if game_state.sound_enabled else "sound_off",
            "Sonido (M)",
            ACCENT_CYAN,
        )
        self.btn_help_icon = IconButton(
            self.width - 98, 18, 36, "help", "Controles (H)", ACCENT_VIOLET
        )

        # Botón para cerrar el modal de controles
        self.btn_close_help = Button(
            self.width // 2 - 90,
            458,
            180,
            42,
            "ENTENDIDO",
            get_font(16, bold=True),
            ACCENT_CYAN,
            primary=True,
        )

    def _sync_play_label(self):
        lvl = game_state.selected_start_level
        self.btn_play.text = f"JUGAR NIVEL {lvl}"

    def _sync_sound_icon(self):
        self.btn_sound.icon = "sound_on" if game_state.sound_enabled else "sound_off"

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        self._sync_play_label()
        self._sync_sound_icon()

        if self.show_help:
            self.btn_close_help.update(mouse_pos)
            for event in events:
                if event.type == pygame.QUIT:
                    return "QUIT"
                if event.type == pygame.KEYDOWN and event.key in (
                    pygame.K_ESCAPE,
                    pygame.K_RETURN,
                    pygame.K_SPACE,
                    pygame.K_h,
                ):
                    sound_manager.play("click")
                    self.show_help = False
                elif self.btn_close_help.handle_event(event):
                    self.show_help = False
            return "START_SCREEN"

        # Hover de botones y tarjetas
        self.btn_play.update(mouse_pos)
        self.btn_help.update(mouse_pos)
        self.btn_quit.update(mouse_pos)
        self.btn_sound.update(mouse_pos)
        self.btn_help_icon.update(mouse_pos)

        prev_hover = self.hovered_card
        self.hovered_card = None
        for lvl_num, rect in self.level_cards:
            if rect.collidepoint(mouse_pos):
                self.hovered_card = lvl_num
                break
        if self.hovered_card is not None and self.hovered_card != prev_hover:
            sound_manager.play("hover")

        for event in events:
            if event.type == pygame.QUIT:
                return "QUIT"

            if self.btn_sound.handle_event(event):
                sound_manager.toggle()
                self._sync_sound_icon()
                continue

            if self.btn_help_icon.handle_event(event) or self.btn_help.handle_event(event):
                self.show_help = True
                continue

            if self.btn_play.handle_event(event):
                return "GAME_SCREEN"

            if self.btn_quit.handle_event(event):
                return "QUIT"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for lvl_num, rect in self.level_cards:
                    if rect.collidepoint(event.pos):
                        game_state.selected_start_level = lvl_num
                        sound_manager.play("click")
                        break

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    sound_manager.play("click")
                    return "GAME_SCREEN"
                elif event.key == pygame.K_ESCAPE:
                    return "QUIT"
                elif event.key == pygame.K_m:
                    sound_manager.toggle()
                    self._sync_sound_icon()
                elif event.key == pygame.K_h:
                    sound_manager.play("click")
                    self.show_help = True
                elif event.key == pygame.K_1:
                    game_state.selected_start_level = 1
                    sound_manager.play("click")
                elif event.key == pygame.K_2:
                    game_state.selected_start_level = 2
                    sound_manager.play("click")
                elif event.key == pygame.K_3:
                    game_state.selected_start_level = 3
                    sound_manager.play("click")
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    game_state.selected_start_level = max(1, game_state.selected_start_level - 1)
                    sound_manager.play("hover")
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    game_state.selected_start_level = min(3, game_state.selected_start_level + 1)
                    sound_manager.play("hover")

        return "START_SCREEN"

    def update(self):
        self.tick += 1
        for node in self.bg_nodes:
            node["y"] += node["vy"]
            if node["y"] < -10:
                node["y"] = self.height + 10

    def _draw_background(self):
        self.screen.fill(BG_COLOR)

        # Cuadrícula sutil animada
        grid_step = 40
        offset_y = (self.tick // 3) % grid_step
        grid_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for x in range(0, self.width, grid_step):
            pygame.draw.line(grid_surf, (38, 48, 82, 42), (x, 0), (x, self.height), 1)
        for y in range(-grid_step, self.height + grid_step, grid_step):
            pygame.draw.line(grid_surf, (38, 48, 82, 42), (0, y + offset_y), (self.width, y + offset_y), 1)
        self.screen.blit(grid_surf, (0, 0))

        # Nodos flotantes brillantes
        for node in self.bg_nodes:
            pulse = 0.55 + 0.45 * math.sin(self.tick * 0.05 + node["phase"])
            alpha = int(120 * pulse)
            r = node["r"]
            dot = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            pygame.draw.circle(dot, (*node["color"], alpha), (r * 2, r * 2), r)
            self.screen.blit(dot, (int(node["x"]) - r * 2, int(node["y"]) - r * 2))

    def _draw_header(self):
        cx = self.width // 2

        # Etiqueta superior del curso
        badge_font = get_font(12, bold=True, mono=True)
        badge_txt = badge_font.render("INTELIGENCIA ARTIFICIAL 0406", True, ACCENT_CYAN)
        badge_rect = pygame.Rect(0, 0, badge_txt.get_width() + 26, 26)
        badge_rect.center = (cx, 44)
        pygame.draw.rect(self.screen, (18, 34, 52), badge_rect, border_radius=13)
        pygame.draw.rect(self.screen, ACCENT_CYAN, badge_rect, 1, border_radius=13)
        self.screen.blit(badge_txt, badge_txt.get_rect(center=badge_rect.center))

        # Título principal con halo sutil
        title_font = get_font(40, bold=True)
        title_str = "ESCAPE DEL LABERINTO"
        glow_surf = title_font.render(title_str, True, blend_color(BG_COLOR, ACCENT_CYAN, 0.35))
        title_surf = title_font.render(title_str, True, TEXT_PRIMARY)
        title_pos = title_surf.get_rect(center=(cx, 96))
        self.screen.blit(glow_surf, (title_pos.x, title_pos.y + 3))
        self.screen.blit(title_surf, title_pos)

        # Subtítulo
        sub_font = get_font(15)
        sub_surf = sub_font.render(
            "Elige un desafío o inicia desde el Nivel 1 y evade a cada agente inteligente",
            True,
            TEXT_SECONDARY,
        )
        self.screen.blit(sub_surf, sub_surf.get_rect(center=(cx, 138)))

        # Línea divisoria luminosa corta
        pygame.draw.line(self.screen, BORDER_COLOR, (cx - 160, 162), (cx + 160, 162), 1)
        pygame.draw.line(self.screen, ACCENT_CYAN, (cx - 48, 162), (cx + 48, 162), 2)

    def _draw_level_cards(self):
        name_font = get_font(16, bold=True)
        algo_font = get_font(12, bold=True, mono=True)
        desc_font = get_font(12)
        tag_font = get_font(11, bold=True, mono=True)

        for lvl_num, rect in self.level_cards:
            meta = LEVEL_METADATA[lvl_num]
            accent = meta["accent_color"]
            selected = game_state.selected_start_level == lvl_num
            hovered = self.hovered_card == lvl_num

            fill = SURFACE_HOVER if (selected or hovered) else SURFACE_COLOR
            border = accent if selected else (BORDER_BRIGHT if hovered else BORDER_COLOR)

            if selected:
                glow = rect.inflate(8, 8)
                glow_surf = pygame.Surface(glow.size, pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (*accent, 52), glow_surf.get_rect(), border_radius=15)
                self.screen.blit(glow_surf, glow.topleft)

            draw_panel(self.screen, rect, fill=fill, border=border, radius=12, accent_top=accent)
            if selected:
                pygame.draw.rect(self.screen, accent, rect, 2, border_radius=12)

            # Número de nivel y récord (si existe)
            lvl_label = tag_font.render(f"NIVEL {lvl_num}", True, accent)
            self.screen.blit(lvl_label, (rect.x + 14, rect.y + 14))

            best = game_state.get_best_moves(lvl_num)
            if best is not None:
                best_txt = tag_font.render(f"MEJOR: {best}", True, ACCENT_AMBER)
                self.screen.blit(best_txt, (rect.right - best_txt.get_width() - 14, rect.y + 14))
            elif selected:
                sel_txt = tag_font.render("ACTIVO", True, TEXT_PRIMARY)
                self.screen.blit(sel_txt, (rect.right - sel_txt.get_width() - 14, rect.y + 14))

            # Sprite del agente con flotación suave
            bob = math.sin(self.tick * 0.08 + lvl_num * 1.4) * (3.0 if selected else 1.5)
            sprite = sprite_manager.get(meta["sprite_key"], 54)
            sprite_cx = rect.centerx
            sprite_cy = rect.y + 68 + int(bob)

            # Pedestal circular sutil detrás del sprite
            ring_surf = pygame.Surface((68, 68), pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (*accent, 34 if selected else 18), (34, 34), 30)
            pygame.draw.circle(ring_surf, (*accent, 110 if selected else 50), (34, 34), 30, 1)
            self.screen.blit(ring_surf, (sprite_cx - 34, rect.y + 34))
            self.screen.blit(sprite, sprite.get_rect(center=(sprite_cx, sprite_cy)))

            # Nombre y algoritmo
            title_s = name_font.render(meta["agent_name"], True, TEXT_PRIMARY)
            self.screen.blit(title_s, title_s.get_rect(center=(rect.centerx, rect.y + 114)))

            algo_s = algo_font.render(meta["algorithm"], True, accent)
            self.screen.blit(algo_s, algo_s.get_rect(center=(rect.centerx, rect.y + 134)))

            # Descripción breve (2 líneas máx.)
            lines = wrap_text(meta["description"], desc_font, rect.width - 24)[:2]
            for i, line in enumerate(lines):
                ls = desc_font.render(line, True, TEXT_SECONDARY)
                self.screen.blit(ls, ls.get_rect(center=(rect.centerx, rect.y + 156 + i * 15)))

    def _draw_footer_hints(self):
        hint_font = get_font(12)
        y = 544
        items = [
            ("ENTER", "Iniciar", ACCENT_CYAN),
            ("1-3", "Nivel", ACCENT_VIOLET),
            ("M", "Sonido", ACCENT_EMERALD),
            ("ESC", "Salir", ACCENT_CRIMSON),
        ]
        # Calcular ancho total para centrar
        total_w = 0
        widths = []
        for key, desc, _ in items:
            kw = max(24, get_font(12, bold=True, mono=True).size(key)[0] + 16)
            dw = hint_font.size(desc)[0]
            widths.append((kw, dw))
            total_w += kw + 6 + dw + 22
        total_w -= 22

        x = (self.width - total_w) // 2
        for (key, desc, accent), (kw, dw) in zip(items, widths):
            draw_keycap(self.screen, x, y, key, accent=accent)
            x += kw + 6
            ds = hint_font.render(desc, True, TEXT_MUTED)
            self.screen.blit(ds, (x, y + 4))
            x += dw + 22

    def _draw_help_modal(self):
        draw_overlay_backdrop(self.screen, alpha=190)
        modal = pygame.Rect(0, 0, 560, 420)
        modal.center = (self.width // 2, self.height // 2)
        draw_panel(self.screen, modal, fill=(19, 24, 40), border=ACCENT_CYAN, radius=14, accent_top=ACCENT_CYAN)

        title = get_font(22, bold=True).render("CÓMO JUGAR Y CONTROLES", True, TEXT_PRIMARY)
        self.screen.blit(title, title.get_rect(center=(modal.centerx, modal.y + 34)))

        body_font = get_font(14)
        sub_font = get_font(13, bold=True)

        # Objetivo
        obj_lines = wrap_text(
            "El juego es por turnos: cada vez que mueves al explorador (cyan) una casilla, "
            "el agente inteligente ejecuta su turno. Llega al portal verde sin ser capturado.",
            body_font,
            modal.width - 56,
        )
        y = modal.y + 68
        for line in obj_lines:
            self.screen.blit(body_font.render(line, True, TEXT_SECONDARY), (modal.x + 28, y))
            y += 20

        # Fila de sprites leyenda
        y += 12
        legend = [
            ("player", "Tú (Explorador)", ACCENT_CYAN),
            ("exit_portal", "Portal de Salida", ACCENT_EMERALD),
            ("agent_astar", "A* (Nivel 1)", ACCENT_VIOLET),
            ("agent_minimax", "Minimax (Niv. 2)", ACCENT_CRIMSON),
            ("agent_logic", "Lógica (Niv. 3)", ACCENT_EMERALD),
        ]
        col_w = (modal.width - 40) // len(legend)
        for i, (skey, label, col) in enumerate(legend):
            lx = modal.x + 20 + i * col_w + col_w // 2
            sp = sprite_manager.get(skey, 38)
            self.screen.blit(sp, sp.get_rect(center=(lx, y + 20)))
            lbl = get_font(11, bold=True).render(label, True, col)
            self.screen.blit(lbl, lbl.get_rect(center=(lx, y + 48)))

        # Tabla de atajos
        y += 74
        pygame.draw.line(self.screen, BORDER_COLOR, (modal.x + 28, y), (modal.right - 28, y), 1)
        y += 16
        shortcuts = [
            ("WASD / ↑↓←→", "Mover una casilla por turno"),
            ("P / ESC", "Abrir o cerrar el menú de pausa"),
            ("R", "Reiniciar el nivel actual al instante"),
            ("M", "Activar o silenciar efectos de sonido"),
        ]
        for key, desc in shortcuts:
            kw = draw_keycap(self.screen, modal.x + 42, y, key, accent=ACCENT_CYAN)
            self.screen.blit(sub_font.render(desc, True, TEXT_PRIMARY), (modal.x + 56 + kw, y + 3))
            y += 32

        self.btn_close_help.draw(self.screen)

    def draw(self):
        self._draw_background()
        self._draw_header()
        self._draw_level_cards()

        self.btn_play.draw(self.screen)
        self.btn_help.draw(self.screen)
        self.btn_quit.draw(self.screen)
        self.btn_sound.draw(self.screen)
        self.btn_help_icon.draw(self.screen)

        self._draw_footer_hints()

        if not self.show_help:
            self.btn_sound.draw_tooltip(self.screen)
            self.btn_help_icon.draw_tooltip(self.screen)
        else:
            self._draw_help_modal()


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Escape del Laberinto - Menú")
    clock = pygame.time.Clock()
    start_screen = StartScreen(screen)
    running = True
    while running:
        events = pygame.event.get()
        if start_screen.handle_events(events) == "QUIT":
            running = False
        start_screen.update()
        start_screen.draw()
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()