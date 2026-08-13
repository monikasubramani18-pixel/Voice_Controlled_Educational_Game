"""
theme.py

Shared visual style for every screen in the game: a bundled TTF font
(instead of relying on pygame's plain default font), a consistent color
palette, and small drawing helpers (gradient background, drop-shadow
text) so every screen looks like part of the same game.
"""

import os

import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_BOLD_PATH = os.path.join(BASE_DIR, "assets", "fonts", "GameFont-Bold.ttf")
FONT_REGULAR_PATH = os.path.join(BASE_DIR, "assets", "fonts", "GameFont-Regular.ttf")

# ----------------------------
# Color palette
# ----------------------------
BG_TOP = (28, 24, 58)
BG_BOTTOM = (88, 46, 130)

WHITE = (245, 245, 250)
INK = (28, 24, 40)
GOLD = (255, 196, 61)
TEAL = (90, 220, 210)
GREEN = (99, 222, 145)
RED = (255, 99, 99)
BLUE = (140, 180, 255)
PANEL = (20, 18, 40)

_font_cache = {}


def get_font(size, bold=True):
    """Return a cached pygame Font at `size`, using the bundled game font.

    Falls back to pygame's built-in default font if the bundled .ttf is
    missing for some reason, so the game never crashes over a font file.
    """
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]

    path = FONT_BOLD_PATH if bold else FONT_REGULAR_PATH
    if os.path.exists(path):
        font = pygame.font.Font(path, size)
    else:
        font = pygame.font.Font(None, size)

    _font_cache[key] = font
    return font


def draw_gradient_background(screen, top_color=BG_TOP, bottom_color=BG_BOTTOM):
    """Fill the screen with a smooth vertical gradient instead of a flat color."""
    width, height = screen.get_size()
    for y in range(height):
        ratio = y / height
        r = top_color[0] + (bottom_color[0] - top_color[0]) * ratio
        g = top_color[1] + (bottom_color[1] - top_color[1]) * ratio
        b = top_color[2] + (bottom_color[2] - top_color[2]) * ratio
        pygame.draw.line(screen, (int(r), int(g), int(b)), (0, y), (width, y))


def draw_text(screen, text, size, color, pos, bold=True, shadow=True, center=False):
    """Render `text` with the theme font, optionally with a soft drop shadow.

    If `center` is True, `pos` is treated as the text's center point
    rather than its top-left corner.
    """
    font = get_font(size, bold=bold)

    if center:
        if shadow:
            shadow_surface = font.render(text, True, (0, 0, 0))
            shadow_rect = shadow_surface.get_rect(center=(pos[0] + 2, pos[1] + 2))
            screen.blit(shadow_surface, shadow_rect)
        label = font.render(text, True, color)
        rect = label.get_rect(center=pos)
        screen.blit(label, rect)
        return rect

    if shadow:
        shadow_surface = font.render(text, True, (0, 0, 0))
        screen.blit(shadow_surface, (pos[0] + 2, pos[1] + 2))
    label = font.render(text, True, color)
    screen.blit(label, pos)
    return label.get_rect(topleft=pos)


def draw_panel(screen, rect, color=PANEL, alpha=160, radius=16):
    """Draw a semi-transparent rounded panel behind text/UI, e.g. an
    input box, so content stays readable over the gradient background.
    """
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*color, alpha), panel.get_rect(), border_radius=radius)
    screen.blit(panel, rect.topleft)
