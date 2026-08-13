"""
login.py

First screen shown to the player: a simple text-input box for entering
their name before the game starts.
"""

import pygame

import theme


def login_screen(screen):
    """Show a name-entry screen and block until the player confirms or quits.

    Returns the trimmed username on ENTER (if non-blank), or None if the
    player closes the window or presses ESC.
    """

    width, height = screen.get_size()
    input_box = pygame.Rect(width // 2 - 160, height // 2 - 10, 320, 56)

    MAX_NAME_LENGTH = 15

    username = ""
    active = True

    while active:

        theme.draw_gradient_background(screen)

        theme.draw_text(
            screen, "Enter Your Name", 42, theme.WHITE,
            (width // 2, height // 2 - 90), center=True
        )

        theme.draw_panel(screen, input_box)
        pygame.draw.rect(screen, theme.GOLD, input_box, 3, border_radius=16)

        text_font = theme.get_font(34)
        text = text_font.render(username, True, theme.WHITE)
        screen.blit(text, (input_box.x + 16, input_box.y + 12))

        # blinking cursor so the box doesn't look inert while empty
        if pygame.time.get_ticks() % 1000 < 500:
            cursor_x = input_box.x + 16 + text.get_width() + 2
            pygame.draw.line(
                screen, theme.WHITE,
                (cursor_x, input_box.y + 10),
                (cursor_x, input_box.y + input_box.height - 10), 2
            )

        theme.draw_text(
            screen, "Press ENTER to continue", 24, theme.GREEN,
            (width // 2, input_box.bottom + 40), center=True
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_RETURN:
                    # Don't let the player continue with a blank/whitespace-only name
                    if username.strip():
                        return username.strip()

                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.key == pygame.K_ESCAPE:
                    return None

                # Only accept printable characters, and cap the name length
                elif event.unicode.isprintable() and len(username) < MAX_NAME_LENGTH:
                    username += event.unicode
