"""
main.py

Entry point for the Voice Controlled Educational Game.

Flow: login -> difficulty select -> instructions -> main menu -> gameplay
-> result screen.

During gameplay, a background thread continuously listens for voice
commands (movement, pause/resume/exit, and quiz answers) and pushes them
onto a queue that the main loop drains once per frame. Collecting the
on-screen target triggers a quiz question; answering correctly increases
the score. The player wins at WIN_SCORE points or loses when the timer
(set by difficulty) runs out.
"""

import os
import random
import queue
import threading

import pygame

from login import login_screen
from difficulty import choose_difficulty
from instructions import show_instructions
from result import show_result
from speaker import speak
from voice import listen
from quiz import get_question
from menu import show_menu
import theme

# --- Load high score safely (don't crash if file is missing/empty) ---
HIGHSCORE_FILE = "highscore.txt"
if os.path.exists(HIGHSCORE_FILE):
    try:
        with open(HIGHSCORE_FILE, "r") as file:
            content = file.read().strip()
            high_score = int(content) if content else 0
    except (ValueError, OSError):
        high_score = 0
else:
    high_score = 0
    with open(HIGHSCORE_FILE, "w") as file:
        file.write("0")

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Window settings
WIDTH = 800
HEIGHT = 600


def load_image(path, size):
    """Load and scale an image, failing with a clear message if it's missing.

    Without this, a missing file under assets/ crashes with a raw
    FileNotFoundError/pygame error that doesn't say what to do about it.
    """
    try:
        image = pygame.image.load(path)
    except (pygame.error, FileNotFoundError) as e:
        raise SystemExit(
            f"Could not load image '{path}': {e}\n"
            f"Make sure the assets/ folder is present next to main.py."
        )
    return pygame.transform.scale(image, size)


def load_sound(path):
    """Load a sound effect, failing with a clear message if it's missing."""
    try:
        return pygame.mixer.Sound(path)
    except (pygame.error, FileNotFoundError) as e:
        raise SystemExit(
            f"Could not load sound '{path}': {e}\n"
            f"Make sure the sounds/ folder is present next to main.py."
        )


# Load images (background depends on difficulty, chosen below)
player_image = load_image("assets/player.png", (50, 50))
target_image = load_image("assets/target.png", (30, 30))

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voice Controlled Educational Game")

# --- Pre-game screens ---
player_name = login_screen(screen)
if player_name is None:
    pygame.quit()
    exit()

difficulty = choose_difficulty(screen)
if difficulty is None:
    pygame.quit()
    exit()

# Each difficulty has its own color-graded background (falls back to the
# default background.jpg if a variant is ever missing).
BACKGROUND_BY_DIFFICULTY = {
    "easy": "assets/background_easy.jpg",
    "medium": "assets/background_medium.jpg",
    "hard": "assets/background_hard.jpg",
}
background_path = BACKGROUND_BY_DIFFICULTY.get(difficulty, "assets/background.jpg")
if not os.path.exists(background_path):
    background_path = "assets/background.jpg"
background = load_image(background_path, (WIDTH, HEIGHT))

if not show_instructions(screen):
    pygame.quit()
    exit()

pygame.mixer.music.load("sounds/background.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

# Load sound effects
collect_sound = load_sound("sounds/collect.mp3")
win_sound = load_sound("sounds/win.mp3")
wrong_sound = load_sound("sounds/wrong.mp3")

if not show_menu(screen):
    pygame.quit()
    exit()

clock = pygame.time.Clock()

# Player settings
player_size = 50
x = WIDTH // 2
y = HEIGHT // 2

if difficulty == "easy":
    speed = 70
    GAME_TIME = 90
elif difficulty == "medium":
    speed = 50
    GAME_TIME = 90
else:
    speed = 10
    GAME_TIME = 90

start_time = pygame.time.get_ticks()

# Target settings
target_size = 30
target_x = random.randint(0, WIDTH - target_size)
target_y = random.randint(0, HEIGHT - target_size)

# Score
score = 0
message = ""
message_timer = 0
MESSAGE_DURATION = 90  # frames the feedback message stays on screen (~1.5s at 60 FPS)
WIN_SCORE = 10

# Queue for voice commands
command_queue = queue.Queue()

# Quiz state: while awaiting_answer is True, the NEXT thing spoken is treated
# as the answer to current_question instead of a movement command.
awaiting_answer = False
current_question = None

# The voice_listener thread reads this on each iteration so it knows the
# current quiz answer is a valid word to listen for (see voice.py's
# get_command). Without this, listen() only recognizes movement/pause/
# resume/exit words, so spoken quiz answers like "delhi" or "seven" would
# never be recognized and the score would never update. Plain assignment
# is safe to share across threads here (CPython GIL, single writer).
expected_answer = None


def voice_listener():
    """Background thread: the ONLY thing that ever touches the microphone.

    Both movement commands and quiz answers flow through the same
    command_queue, so we never have two threads fighting over
    sr.Microphone()/sounddevice at once.
    """
    while True:
        extra_words = [expected_answer] if expected_answer else None
        command = listen(extra_words=extra_words)
        if command:
            command_queue.put(command.lower())


threading.Thread(target=voice_listener, daemon=True).start()

running = True
paused = False

while running:

    # Close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Process voice commands
    while not command_queue.empty():
        command = command_queue.get()

        if awaiting_answer:
            # This spoken command is the answer to the current question,
            # not a movement/pause/exit command.
            if command == current_question["answer"].strip().lower():
                message = "Correct Answer!"
                speak("Correct answer")
                score += 1
                if score > high_score:
                    high_score = score
                    with open(HIGHSCORE_FILE, "w") as file:
                        file.write(str(high_score))
                collect_sound.play()
            else:
                message = "Wrong Answer!"
                speak("Wrong answer")
                wrong_sound.play()

            message_timer = MESSAGE_DURATION
            target_x = random.randint(0, WIDTH - target_size)
            target_y = random.randint(0, HEIGHT - target_size)

            awaiting_answer = False
            current_question = None
            expected_answer = None
            paused = False
            continue

        # Pause the game
        if "pause" in command:
            paused = True

        # Resume the game
        elif "resume" in command:
            paused = False
            # avoid the player jumping in a stale direction on resume

        # Exit the game
        elif "exit" in command:
            running = False

        # Move only when the game is not paused
        elif not paused:
            STEP = 70  # Change this value to control movement distance
            if "left" in command:
                x -= STEP
            elif "right" in command:
                x += STEP
            elif "up" in command:
                y -= STEP
            elif "down" in command:
                y += STEP

        command = ""

    # Keep player inside the window
    x = max(0, min(x, WIDTH - player_size))
    y = max(0, min(y, HEIGHT - player_size))

    # Timer
    elapsed_time = (pygame.time.get_ticks() - start_time) // 1000
    time_left = max(0, GAME_TIME - elapsed_time)

    # Rectangles / draw background and sprites
    player = pygame.Rect(x, y, player_size, player_size)
    target = pygame.Rect(target_x, target_y, target_size, target_size)

    screen.blit(background, (0, 0))
    screen.blit(player_image, (x, y))
    screen.blit(target_image, (target_x, target_y))

    # Semi-transparent top HUD bar so text stays readable over the busy
    # background image, regardless of what's underneath it that frame.
    theme.draw_panel(screen, pygame.Rect(0, 0, WIDTH, 60), radius=0)

    # Collision with target — only start a new question if we're not
    # already waiting on an answer to the current one.
    if not awaiting_answer and player.colliderect(target):
        paused = True
        awaiting_answer = True
        current_question = get_question()
        expected_answer = current_question["answer"].strip().lower()

    # While a question is active, keep showing it every frame (non-blocking —
    # the actual answer arrives later via the command_queue above, spoken by
    # the same background listener thread that handles movement commands).
    if awaiting_answer and current_question:
        quiz_panel = pygame.Rect(30, 480, WIDTH - 60, 100)
        theme.draw_panel(screen, quiz_panel)
        theme.draw_text(screen, current_question["question"], 26, theme.WHITE, (50, 498), shadow=False)
        theme.draw_text(screen, "Speak your answer...", 22, theme.GOLD, (50, 536), shadow=False)

    # Draw feedback message (shown right after the answer is processed)
    if message_timer > 0:
        color = theme.GREEN if message == "Correct Answer!" else theme.RED
        theme.draw_text(screen, message, 32, color, (WIDTH // 2, 440), center=True)
        message_timer -= 1

    # Top HUD: score, high score, timer, player name
    theme.draw_text(screen, f"Score: {score}", 26, theme.GOLD, (14, 8), shadow=False)
    theme.draw_text(screen, f"High Score: {high_score}", 26, theme.TEAL, (14, 32), shadow=False)
    theme.draw_text(screen, f"Player: {player_name}", 22, theme.WHITE, (WIDTH - 260, 8), shadow=False)
    theme.draw_text(screen, f"Time: {time_left}", 26, theme.RED, (WIDTH - 130, 8), shadow=False)

    # Win condition
    if score >= WIN_SCORE:
        win_sound.play()
        speak("Congratulations. You won the game.")
        theme.draw_gradient_background(screen)
        theme.draw_text(screen, "YOU WIN!", 64, theme.GREEN, (WIDTH // 2, HEIGHT // 2), center=True)
        pygame.display.flip()
        pygame.time.delay(3000)
        running = False
        continue

    # Time Up
    if time_left <= 0:
        speak("Time is up.")
        theme.draw_gradient_background(screen)
        theme.draw_text(screen, "TIME UP!", 64, theme.RED, (WIDTH // 2, HEIGHT // 2), center=True)
        pygame.display.flip()
        pygame.time.delay(3000)
        running = False
        continue

    pygame.display.flip()
    clock.tick(60)

show_result(screen, score, high_score, player_name)

pygame.quit()
