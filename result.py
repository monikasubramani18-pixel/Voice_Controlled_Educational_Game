"""
result.py

Final "Game Over" screen shown once the game ends (win or time up),
summarizing the player's name, score, and current high score.
"""

import pygame

import theme


def show_result(screen, score, high_score, player_name):
    """Show the game-over summary screen and block until the player quits."""

    width, height = screen.get_size()

    while True:

        theme.draw_gradient_background(screen)

        theme.draw_text(
            screen, "GAME OVER", 56, theme.RED,
            (width // 2, 110), center=True
        )

        panel_rect = pygame.Rect(width // 2 - 220, 190, 440, 220)
        theme.draw_panel(screen, panel_rect)

        theme.draw_text(
            screen, f"Player: {player_name}", 30, theme.WHITE,
            (panel_rect.left + 30, panel_rect.top + 30), shadow=False
        )
        theme.draw_text(
            screen, f"Score: {score}", 30, theme.GOLD,
            (panel_rect.left + 30, panel_rect.top + 80), shadow=False
        )
        theme.draw_text(
            screen, f"High Score: {high_score}", 30, theme.GREEN,
            (panel_rect.left + 30, panel_rect.top + 130), shadow=False
        )

        theme.draw_text(
            screen, "Press ESC to Exit", 26, theme.BLUE,
            (width // 2, panel_rect.bottom + 50), center=True
        )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    return
