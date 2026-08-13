"""
menu.py

Main menu shown after login/difficulty/instructions and right before
gameplay begins.
"""

import pygame

import theme


def show_menu(screen):
    """Show the main menu and block until the player starts or quits.

    Returns True if the player presses SPACE to play, or False if they
    close the window or press ESC.
    """

    width, height = screen.get_size()

    while True:

        theme.draw_gradient_background(screen)

        theme.draw_text(
            screen, "VOICE CONTROLLED", 46, theme.WHITE,
            (width // 2, height // 2 - 110), center=True
        )
        theme.draw_text(
            screen, "EDUCATIONAL GAME", 46, theme.GOLD,
            (width // 2, height // 2 - 55), center=True
        )

        theme.draw_text(
            screen, "Press SPACE to Play", 32, theme.GREEN,
            (width // 2, height // 2 + 40), center=True
        )
        theme.draw_text(
            screen, "Press ESC to Exit", 28, theme.RED,
            (width // 2, height // 2 + 90), center=True
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_SPACE:
                    return True

                if event.key == pygame.K_ESCAPE:
                    return False
