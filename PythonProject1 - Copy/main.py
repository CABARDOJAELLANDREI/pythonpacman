import pygame
import sys
import os
import random

# Prevent WASAPI sound missing endpoint crashes
os.environ["SDL_AUDIODRIVER"] = "directsound"

# Import Pac-Man engine from merged file
from pacman_game import *

# Import Maze & Chase games
from bomberman import run_bomberman
from chips_challenge import run_chips_challenge
from gauntlet import run_gauntlet

# Import Platformer games
from donkey_kong import run_donkey_kong
from super_mario import run_super_mario
from lode_runner import run_lode_runner
from prince_of_persia import run_prince_of_persia
from commander_keen import run_commander_keen
from jazz_jackrabbit import run_jazz_jackrabbit
from dangerous_dave import run_dangerous_dave

# Import other game modules
from racing import run_racing_game
from space_invaders import run_space_invaders
from snake import run_snake
from tetris import run_tetris
from agario import run_agario
from breakout import run_breakout
from dig_dug import run_dig_dug

pygame.init()

# Safe Audio Initialization
audio_available = True
try:
    pygame.mixer.init()
except pygame.error:
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    try:
        pygame.mixer.init()
    except Exception:
        audio_available = False

start_sound, coin_sound, game_over_sound, victory_sound = None, None, None, None

if audio_available:
    try:
        start_sound = pygame.mixer.Sound("sounds/starting sound.mp3")
        coin_sound = pygame.mixer.Sound("sounds/coin.mp3")
        game_over_sound = pygame.mixer.Sound("sounds/game-over.mp3")
        victory_sound = pygame.mixer.Sound("sounds/victory.mp3")

        start_sound.set_volume(0.6)
        coin_sound.set_volume(0.4)
        game_over_sound.set_volume(0.8)
        victory_sound.set_volume(0.8)
    except Exception as e:
        print(f"Warning: Sound effects could not be loaded: {e}")

    try:
        pygame.mixer.music.load("sounds/happy.mp3")
        pygame.mixer.music.set_volume(0.5)
    except Exception as e:
        print(f"Warning: Main menu music (happy.mp3) could not be loaded: {e}")

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ARCADE GAMES")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Impact", 22)
big_font = pygame.font.SysFont("Impact", 38)
font_cat = pygame.font.SysFont("Arial", 20, bold=True)
font_item = pygame.font.SysFont("Arial", 16, bold=True)
font_desc = pygame.font.SysFont("Arial", 12, italic=True)


def play_menu_music():
    if audio_available:
        try:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(-1)
        except Exception:
            pass


def stop_menu_music():
    if audio_available:
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass


# ---------------- MENU ANIMATIONS CLASS ----------------
class MenuAnimations:
    def __init__(self):
        self.pac_x = -30
        self.pac_y = 20
        self.pac_speed = 3

        self.car1_x = -50
        self.car2_x = WIDTH + 50

        self.tetris_blocks = []
        colors = [(255, 0, 0), (0, 255, 255), (255, 255, 0), (0, 255, 0), (160, 32, 240)]
        for _ in range(8):
            side_x = random.choice([random.randint(10, 80), random.randint(WIDTH - 100, WIDTH - 20)])
            self.tetris_blocks.append({
                'x': side_x,
                'y': random.randint(-400, 0),
                'speed': random.uniform(1.5, 3.0),
                'color': random.choice(colors),
                'size': random.randint(14, 22)
            })

    def update_and_draw(self, surface):
        for b in self.tetris_blocks:
            b['y'] += b['speed']
            if b['y'] > HEIGHT:
                b['y'] = random.randint(-100, -20)
                b['x'] = random.choice([random.randint(10, 80), random.randint(WIDTH - 100, WIDTH - 20)])

            pygame.draw.rect(surface, b['color'], (b['x'], b['y'], b['size'], b['size']))
            pygame.draw.rect(surface, b['color'], (b['x'] + b['size'], b['y'], b['size'], b['size']))

        self.pac_x += self.pac_speed
        if self.pac_x > WIDTH + 80:
            self.pac_x = -80

        pygame.draw.circle(surface, (255, 255, 0), (int(self.pac_x), self.pac_y), 12)
        ghost_x = self.pac_x - 35
        pygame.draw.circle(surface, (255, 0, 0), (int(ghost_x), self.pac_y - 2), 11)
        pygame.draw.rect(surface, (255, 0, 0), (int(ghost_x) - 11, self.pac_y - 2, 22, 12))
        pygame.draw.circle(surface, (255, 255, 255), (int(ghost_x) - 4, self.pac_y - 4), 3)
        pygame.draw.circle(surface, (255, 255, 255), (int(ghost_x) + 4, self.pac_y - 4), 3)

        self.car1_x += 4.5
        self.car2_x -= 3.5

        if self.car1_x > WIDTH + 60: self.car1_x = -60
        if self.car2_x < -60: self.car2_x = WIDTH + 60

        pygame.draw.rect(surface, (255, 50, 50), (int(self.car1_x), HEIGHT - 25, 30, 14), border_radius=3)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car1_x) + 6, HEIGHT - 10), 4)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car1_x) + 24, HEIGHT - 10), 4)

        pygame.draw.rect(surface, (50, 150, 255), (int(self.car2_x), HEIGHT - 45, 30, 14), border_radius=3)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car2_x) + 6, HEIGHT - 30), 4)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car2_x) + 24, HEIGHT - 30), 4)


menu_anim = MenuAnimations()


# ---------------- MAIN ARCADE MENU LOOP ----------------
def main_menu():
    catalog = {
        "Maze & Chase Games": [
            ("Pac-Man-inspired", "Navigate a maze, collect dots, avoid enemies.", "PACMAN"),
            ("Bomberman", "Place bombs to destroy blocks and defeat enemies.", "BOMBERMAN"),
            ("Chip's Challenge", "Solve tile-based puzzles while avoiding hazards.", "CHIPS_CHALLENGE"),
            ("Gauntlet-inspired", "Explore dungeons with monsters and treasure.", "GAUNTLET"),
        ],
        "Platformers": [
            ("Donkey Kong", "Classic arcade barrel dodging and ladder climbing.", "DONKEY_KONG"),
            ("Super Mario", "Platforming, secrets, and power-ups.", "SUPER_MARIO"),
            ("Lode Runner", "Collect gold while avoiding enemies and climbing ladders.", "LODE_RUNNER"),
            ("Prince of Persia (1989)", "Precision platforming with traps.", "PRINCE_OF_PERSIA"),
            ("Commander Keen", "Run, jump, collect items, and defeat enemies.", "COMMANDER_KEEN"),
            ("Jazz Jackrabbit", "Fast-paced side-scrolling shooter.", "JAZZ_JACKRABBIT"),
            ("Dangerous Dave", "Classic platformer with keys and exits.", "DANGEROUS_DAVE"),
        ],
        "Top-Down Action": [
            ("Agar.io", "Eat smaller cells and avoid larger ones to grow.", "AGARIO"),
            ("Snake", "Classic snake growth and food collecting.", "SNAKE"),
            ("Zelda-inspired", "Explore dungeons, fight enemies, collect items.", None),
            ("Alien Breed-inspired", "Top-down sci-fi shooter.", None),
            ("Chaos Engine-inspired", "Twin-stick style action.", None),
        ],
        "Arcade Shooters": [
            ("Space Invaders", "Shoot descending alien waves.", "SPACE_INVADERS"),
            ("Galaga", "Enemy formations with attack patterns.", None),
            ("1942", "Vertical scrolling airplane shooter.", None),
            ("Raiden-inspired", "Bullet-dodging vertical shooter.", None),
        ],
        "Puzzle Games": [
            ("Tetris", "Falling blocks and line clearing.", "TETRIS"),
            ("Dr. Mario", "Match colored capsules.", None),
            ("Puyo Puyo", "Chain-combo puzzle game.", None),
            ("Columns", "Match three falling gems.", None),
        ],
        "Action & Adventure": [
            ("Dig Dug", "Dig through the ground and defeat enemies.", "DIG_DUG"),
            ("Boulder Dash", "Collect gems while avoiding falling rocks.", None),
            ("Sokoban", "Push crates onto target locations.", None),
            ("Rogue-inspired", "Procedurally generated dungeon crawler.", None),
        ],
        "Racing": [
            ("Arcade Racing", "Top-down racing and dodging obstacles.", "RACING"),
            ("Micro Machines-inspired", "Top-down racing on household surfaces.", None),
            ("Super Off Road-inspired", "Arcade-style off-road racing.", None),
        ],
        "Sports & Arcade": [
            ("Pang (Buster Bros.)", "Pop bouncing balls while avoiding them.", None),
            ("Arkanoid/Breakout", "Paddle-and-ball brick breaker.", "BREAKOUT"),
            ("Snow Bros.-inspired", "Trap enemies and roll snowballs.", None),
        ]
    }

    categories = list(catalog.keys())
    selected_cat_idx = 0
    selected_game_idx = 0
    in_game_select = False

    while True:
        clock.tick(FPS)
        play_menu_music()
        mouse_pos = pygame.mouse.get_pos()

        current_cat_name = categories[selected_cat_idx]
        current_games = catalog[current_cat_name]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if not in_game_select:
                    if event.key == pygame.K_UP: selected_cat_idx = (selected_cat_idx - 1) % len(categories)
                    elif event.key == pygame.K_DOWN: selected_cat_idx = (selected_cat_idx + 1) % len(categories)
                    elif event.key in (pygame.K_RETURN, pygame.K_RIGHT):
                        in_game_select = True
                        selected_game_idx = 0
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                else:
                    if event.key == pygame.K_UP: selected_game_idx = (selected_game_idx - 1) % len(current_games)
                    elif event.key == pygame.K_DOWN: selected_game_idx = (selected_game_idx + 1) % len(current_games)
                    elif event.key in (pygame.K_ESCAPE, pygame.K_LEFT): in_game_select = False
                    elif event.key == pygame.K_RETURN:
                        game_key = current_games[selected_game_idx][2]
                        if game_key:
                            result = launch_game_by_key(game_key)
                            if result == "QUIT":
                                pygame.quit()
                                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, cat_name in enumerate(categories):
                    cat_rect = pygame.Rect(30, 75 + i * 36, 220, 32)
                    if cat_rect.collidepoint(mouse_pos):
                        selected_cat_idx = i
                        in_game_select = False

                for j, (g_title, g_desc, g_key) in enumerate(current_games):
                    game_rect = pygame.Rect(270, 105 + j * 42, WIDTH - 300, 38)
                    if game_rect.collidepoint(mouse_pos):
                        selected_game_idx = j
                        in_game_select = True
                        if g_key:
                            result = launch_game_by_key(g_key)
                            if result == "QUIT":
                                pygame.quit()
                                sys.exit()

        screen.fill((30, 30, 30))
        menu_anim.update_and_draw(screen)

        title_text = big_font.render("ARCADE GAMES", True, (70, 220, 245))
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 15))
        pygame.draw.line(screen, (80, 80, 100), (30, 65), (WIDTH - 30, 65), 2)

        for i, cat_name in enumerate(categories):
            y_pos = 75 + (i * 36)
            is_active = (i == selected_cat_idx)
            color = (255, 220, 80) if is_active else (150, 160, 180)
            prefix = "> " if is_active else "  "
            txt = font_cat.render(f"{prefix}{cat_name}", True, color)
            screen.blit(txt, (30, y_pos))

        right_x = 270
        cat_header = font_cat.render(f"[{current_cat_name.upper()}]", True, (70, 220, 245))
        screen.blit(cat_header, (right_x, 75))

        for j, (g_title, g_desc, g_key) in enumerate(current_games):
            y_pos = 105 + (j * 42)
            is_selected = in_game_select and (j == selected_game_idx)

            if is_selected:
                bg_rect = pygame.Rect(right_x - 5, y_pos - 2, WIDTH - right_x - 25, 38)
                pygame.draw.rect(screen, (50, 55, 75), bg_rect, border_radius=6)
                pygame.draw.rect(screen, (70, 220, 245), bg_rect, width=1, border_radius=6)

            title_color = (255, 255, 255) if g_key else (120, 120, 120)
            if is_selected: title_color = (0, 255, 200)

            prefix = "-> " if is_selected else "   "
            status = "" if g_key else " (Soon)"

            txt_title = font_item.render(f"{prefix}{g_title}{status}", True, title_color)
            txt_desc = font_desc.render(g_desc, True, (140, 150, 170))

            screen.blit(txt_title, (right_x, y_pos))
            screen.blit(txt_desc, (right_x + 22, y_pos + 20))

        nav_info = (
            "[UP/DOWN] Select Category | [ENTER/RIGHT] Browse Games | [ESC] Exit"
            if not in_game_select else
            "[UP/DOWN] Select Game | [ENTER] Play | [ESC/LEFT] Back to Categories"
        )
        footer = font_desc.render(nav_info, True, (160, 170, 190))
        screen.blit(footer, (30, HEIGHT - 22))

        pygame.display.flip()


def launch_game_by_key(game_key):
    stop_menu_music()
    if game_key == "PACMAN": return pacman_menu()
    elif game_key == "BOMBERMAN": return run_bomberman(screen, clock)
    elif game_key == "CHIPS_CHALLENGE": return run_chips_challenge(screen, clock)
    elif game_key == "GAUNTLET": return run_gauntlet(screen, clock)
    elif game_key == "DONKEY_KONG": return run_donkey_kong(screen, clock)
    elif game_key == "SUPER_MARIO": return run_super_mario(screen, clock)
    elif game_key == "LODE_RUNNER": return run_lode_runner(screen, clock)
    elif game_key == "PRINCE_OF_PERSIA": return run_prince_of_persia(screen, clock)
    elif game_key == "COMMANDER_KEEN": return run_commander_keen(screen, clock)
    elif game_key == "JAZZ_JACKRABBIT": return run_jazz_jackrabbit(screen, clock)
    elif game_key == "DANGEROUS_DAVE": return run_dangerous_dave(screen, clock)
    elif game_key == "RACING": return run_racing_game(screen, clock)
    elif game_key == "SPACE_INVADERS": return run_space_invaders(screen, clock)
    elif game_key == "SNAKE": return run_snake(screen, clock)
    elif game_key == "TETRIS": return run_tetris(screen, clock)
    elif game_key == "AGARIO": return run_agario(screen, clock)
    elif game_key == "BREAKOUT": return run_breakout(screen, clock)
    elif game_key == "DIG_DUG": return run_dig_dug(screen, clock)
    return None


if __name__ == "__main__":
    main_menu()