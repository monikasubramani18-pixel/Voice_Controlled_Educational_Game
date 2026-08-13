"""
instructions.py

"How to play" screen shown before the game starts, explaining the voice
commands and win condition.
"""

import pygame

import theme


def show_instructions(screen):
    """Show the instructions screen and block until the player starts or quits.

    Returns True if the player presses SPACE to start, or False if they
    close the window or press ESC.
    """

    width, height = screen.get_size()

    lines = [
        ("Say 'left'  -  Move Left", theme.BLUE),
        ("Say 'right' -  Move Right", theme.BLUE),
        ("Say 'up'    -  Move Up", theme.BLUE),
        ("Say 'down'  -  Move Down", theme.BLUE),
        ("", None),
        ("Collect the target.", theme.WHITE),
        ("Answer the quiz correctly.", theme.WHITE),
        ("Score 10 points to win.", theme.GOLD),
    ]

    while True:

        theme.draw_gradient_background(screen)

        theme.draw_text(
            screen, "HOW TO PLAY", 46, theme.WHITE,
            (width // 2, 70), center=True
        )

        panel_rect = pygame.Rect(width // 2 - 260, 130, 520, 300)
        theme.draw_panel(screen, panel_rect)

        y = panel_rect.top + 24
        for line, color in lines:
            if line:
                theme.draw_text(screen, line, 26, color, (panel_rect.left + 30, y), shadow=False)
            y += 34

        theme.draw_text(
            screen, "Press SPACE to Start", 30, theme.GREEN,
            (width // 2, panel_rect.bottom + 50), center=True
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE:
                    return True

                # Was missing: every other screen lets you back out with ESC,
                # this one only quit on the window's close button.
                if event.key == pygame.K_ESCAPE:
                    return False
