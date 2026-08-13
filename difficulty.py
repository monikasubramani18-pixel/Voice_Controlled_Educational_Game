"""
difficulty.py

Difficulty-selection screen shown after login. The chosen difficulty
controls player movement speed and the game time limit (set in main.py).
"""

import pygame

import theme


def choose_difficulty(screen):
    """Show the difficulty menu and block until a choice or quit is made.

    Returns "easy", "medium", or "hard", or None if the player closes the
    window or presses ESC.
    """

    width, height = screen.get_size()

    options = [
        ("1", "Easy", theme.GREEN),
        ("2", "Medium", theme.GOLD),
        ("3", "Hard", theme.RED),
    ]

    while True:

        theme.draw_gradient_background(screen)

        theme.draw_text(
            screen, "Select Difficulty", 44, theme.WHITE,
            (width // 2, 110), center=True
        )

        card_width, card_height = 380, 70
        start_y = 200
        gap = 24

        for i, (key, label, color) in enumerate(options):
            rect = pygame.Rect(
                width // 2 - card_width // 2,
                start_y + i * (card_height + gap),
                card_width, card_height
            )
            theme.draw_panel(screen, rect)
            pygame.draw.rect(screen, color, rect, 3, border_radius=16)
            theme.draw_text(
                screen, f"{key}  —  {label}", 32, color,
                rect.center, center=True
            )

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                # Was silently returning "easy" here, which made closing the
                # window during difficulty selection start the game instead
                # of quitting. Now it signals the caller to exit properly.
                return None

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    return None

                if event.key == pygame.K_1:
                    return "easy"

                elif event.key == pygame.K_2:
                    return "medium"

                elif event.key == pygame.K_3:
                    return "hard"
