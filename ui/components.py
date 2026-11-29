# ui/components.py
import math
import random
import pygame
from core.settings import (
    ACCENT_AMBER,
    ACCENT_CYAN,
    ACCENT_EMERALD,
    BG_COLOR,
    BORDER_BRIGHT,
    BORDER_COLOR,
    SURFACE_COLOR,
    SURFACE_HOVER,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    get_font,
)
from ui.sound_manager import sound_manager


def blend_color(c1, c2, t):
    """Interpolación lineal entre dos tuplas RGB."""
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def draw_panel(surface, rect, fill=SURFACE_COLOR, border=BORDER_COLOR, radius=12, accent_top=None):
    """Dibuja un panel elevado con borde limpio y línea de acento superior opcional."""
    pygame.draw.rect(surface, fill, rect, border_radius=radius)
    pygame.draw.rect(surface, border, rect, 1, border_radius=radius)
    if accent_top is not None:
        bar = pygame.Rect(rect.x + 12, rect.y + 1, rect.width - 24, 3)
        pygame.draw.rect(surface, accent_top, bar, border_radius=2)


def draw_overlay_backdrop(surface, alpha=178):
    """Dibuja un velo oscuro translúcido para menús modales (pausa, victoria, derrota)."""
    veil = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    veil.fill((8, 10, 18, alpha))
    surface.blit(veil, (0, 0))


def draw_keycap(surface, x, y, label, font=None, accent=None):
    """Dibuja una tecla estilizada (ej. WASD, ESC, R) y devuelve su ancho."""
    font = font or get_font(12, bold=True, mono=True)
    text_surf = font.render(label, True, accent or TEXT_PRIMARY)
    pad_x = 8
    w = max(24, text_surf.get_width() + pad_x * 2)
    h = 22
    rect = pygame.Rect(x, y, w, h)
    # Sombra inferior de tecla
    shadow = pygame.Rect(x, y + 2, w, h)
    pygame.draw.rect(surface, (10, 12, 20), shadow, border_radius=5)
    pygame.draw.rect(surface, (36, 44, 72), rect, border_radius=5)
    pygame.draw.rect(surface, accent or BORDER_BRIGHT, rect, 1, border_radius=5)
    surface.blit(text_surf, text_surf.get_rect(center=rect.center))
    return w


def wrap_text(text, font, max_width):
    """Divide un texto en líneas que no superen max_width píxeles."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Button:
    """Botón interactivo moderno con transición de hover, acento neón y sonido."""

    def __init__(
        self,
        x,
        y,
        width,
        height,
        text,
        font=None,
        accent=ACCENT_CYAN,
        primary=False,
        radius=10,
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font or get_font(18, bold=True)
        self.accent = accent
        self.primary = primary
        self.radius = radius
        self.is_hovered = False
        self._hover_progress = 0.0

    def update(self, mouse_pos):
        was_hovered = self.is_hovered
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        if self.is_hovered and not was_hovered:
            sound_manager.play("hover")

        target = 1.0 if self.is_hovered else 0.0
        self._hover_progress += (target - self._hover_progress) * 0.25

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                sound_manager.play("click")
                return True
        return False

    def draw(self, surface):
        t = self._hover_progress
        if self.primary:
            base_bg = blend_color(SURFACE_COLOR, self.accent, 0.22)
            hover_bg = blend_color(SURFACE_COLOR, self.accent, 0.38)
            bg = blend_color(base_bg, hover_bg, t)
            border = blend_color(self.accent, (255, 255, 255), t * 0.35)
            txt_color = TEXT_PRIMARY
        else:
            bg = blend_color(SURFACE_COLOR, SURFACE_HOVER, t)
            border = blend_color(BORDER_COLOR, self.accent, t)
            txt_color = blend_color(TEXT_PRIMARY, self.accent, t * 0.55)

        # Sutil halo exterior al pasar el mouse
        if t > 0.05:
            glow_rect = self.rect.inflate(6, 6)
            glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
            pygame.draw.rect(
                glow_surf,
                (*self.accent, int(55 * t)),
                glow_surf.get_rect(),
                border_radius=self.radius + 2,
            )
            surface.blit(glow_surf, glow_rect.topleft)

        pygame.draw.rect(surface, bg, self.rect, border_radius=self.radius)
        pygame.draw.rect(surface, border, self.rect, 2 if (self.primary or t > 0.2) else 1, border_radius=self.radius)

        text_surf = self.font.render(self.text, True, txt_color)
        surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))


class IconButton:
    """
    Botón compacto con icono vectorial dibujado con PyGame (sin depender de fuentes emoji)
    y etiqueta tooltip al pasar el cursor.
    Iconos soportados: 'pause', 'play', 'restart', 'sound_on', 'sound_off', 'home', 'help'.
    """

    def __init__(self, x, y, size, icon, tooltip="", accent=ACCENT_CYAN):
        self.rect = pygame.Rect(x, y, size, size)
        self.icon = icon
        self.tooltip = tooltip
        self.accent = accent
        self.is_hovered = False
        self._hover_t = 0.0

    def update(self, mouse_pos):
        was_hovered = self.is_hovered
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        if self.is_hovered and not was_hovered:
            sound_manager.play("hover")
        target = 1.0 if self.is_hovered else 0.0
        self._hover_t += (target - self._hover_t) * 0.3

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                sound_manager.play("click")
                return True
        return False

    def draw(self, surface):
        t = self._hover_t
        bg = blend_color(SURFACE_COLOR, SURFACE_HOVER, t)
        border = blend_color(BORDER_COLOR, self.accent, t)
        fg = blend_color(TEXT_SECONDARY, self.accent, t)

        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, border, self.rect, 1, border_radius=8)

        cx, cy = self.rect.center
        self._draw_icon(surface, cx, cy, fg)

    def draw_tooltip(self, surface):
        if not self.is_hovered or not self.tooltip:
            return
        font = get_font(12, bold=True)
        txt = font.render(self.tooltip, True, TEXT_PRIMARY)
        tw = txt.get_width() + 14
        th = 24
        tx = min(surface.get_width() - tw - 8, max(8, self.rect.centerx - tw // 2))
        ty = self.rect.bottom + 6
        box = pygame.Rect(tx, ty, tw, th)
        pygame.draw.rect(surface, (16, 20, 34), box, border_radius=6)
        pygame.draw.rect(surface, self.accent, box, 1, border_radius=6)
        surface.blit(txt, txt.get_rect(center=box.center))

    def _draw_icon(self, surface, cx, cy, color):
        if self.icon == "pause":
            pygame.draw.rect(surface, color, (cx - 6, cy - 7, 4, 14), border_radius=1)
            pygame.draw.rect(surface, color, (cx + 2, cy - 7, 4, 14), border_radius=1)
        elif self.icon == "play":
            pts = [(cx - 5, cy - 7), (cx + 7, cy), (cx - 5, cy + 7)]
            pygame.draw.polygon(surface, color, pts)
        elif self.icon == "restart":
            arc_rect = pygame.Rect(cx - 8, cy - 8, 16, 16)
            pygame.draw.arc(surface, color, arc_rect, math.radians(40), math.radians(330), 2)
            # Punta de flecha superior derecha
            pygame.draw.polygon(surface, color, [(cx + 4, cy - 9), (cx + 9, cy - 4), (cx + 2, cy - 3)])
        elif self.icon in ("sound_on", "sound_off"):
            # Bocina
            pts = [(cx - 8, cy - 3), (cx - 4, cy - 3), (cx + 1, cy - 7), (cx + 1, cy + 7), (cx - 4, cy + 3), (cx - 8, cy + 3)]
            pygame.draw.polygon(surface, color, pts)
            if self.icon == "sound_on":
                pygame.draw.arc(surface, color, (cx, cy - 5, 7, 10), -0.8, 0.8, 2)
                pygame.draw.arc(surface, color, (cx + 2, cy - 8, 9, 16), -0.8, 0.8, 2)
            else:
                pygame.draw.line(surface, (255, 95, 115), (cx + 3, cy - 4), (cx + 9, cy + 4), 2)
                pygame.draw.line(surface, (255, 95, 115), (cx + 9, cy - 4), (cx + 3, cy + 4), 2)
        elif self.icon == "home":
            # Techo y casa
            pygame.draw.polygon(surface, color, [(cx, cy - 8), (cx - 8, cy - 1), (cx + 8, cy - 1)])
            pygame.draw.rect(surface, color, (cx - 6, cy - 1, 12, 8), border_radius=1)
            pygame.draw.rect(surface, BG_COLOR, (cx - 2, cy + 2, 4, 5))
        elif self.icon == "help":
            font = get_font(16, bold=True)
            q = font.render("?", True, color)
            surface.blit(q, q.get_rect(center=(cx, cy)))


class ParticleSystem:
    """Sistema ligero de partículas para pasos, victoria, captura y ambiente de menú."""

    def __init__(self):
        self.particles = []

    def emit(self, x, y, color, count=12, speed_min=0.8, speed_max=3.2, radius=3, life=28):
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(speed_min, speed_max)
            self.particles.append(
                {
                    "x": float(x),
                    "y": float(y),
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed,
                    "color": color,
                    "radius": random.uniform(max(1.5, radius - 1), radius + 1.2),
                    "life": life,
                    "max_life": life,
                }
            )

    def update(self):
        alive = []
        for p in self.particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vx"] *= 0.94
            p["vy"] *= 0.94
            p["life"] -= 1
            if p["life"] > 0:
                alive.append(p)
        self.particles = alive

    def draw(self, surface):
        for p in self.particles:
            ratio = p["life"] / p["max_life"]
            r = max(1, int(p["radius"] * ratio))
            alpha = max(0, min(255, int(230 * ratio)))
            dot = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(dot, (*p["color"], alpha), (r + 1, r + 1), r)
            surface.blit(dot, (int(p["x"]) - r - 1, int(p["y"]) - r - 1))
