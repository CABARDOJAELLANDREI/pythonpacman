import pygame
import sys
import os
import random

# Prevent WASAPI sound missing endpoint crashes
os.environ["SDL_AUDIODRIVER"] = "directsound"

from settings import *
from maze import maze
from player import Player
from ghost import Ghost
from racing import run_racing_game
from space_invaders import run_space_invaders
from snake import run_snake
from tetris import run_tetris
from donkey_kong import run_donkey_kong
from agario import run_agario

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

    # Load and play happy.mp3 as background menu music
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


def play_menu_music():
    if audio_available:
        try:
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(-1)  # -1 loops endlessly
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
        # Pac-Man & Ghost Chase Animation
        self.pac_x = -30
        self.pac_y = 20
        self.pac_speed = 3

        # Racing Cars Animation
        self.car1_x = -50
        self.car2_x = WIDTH + 50

        # Falling Tetris Blocks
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
        # 1. Update and Draw Tetris Blocks
        for b in self.tetris_blocks:
            b['y'] += b['speed']
            if b['y'] > HEIGHT:
                b['y'] = random.randint(-100, -20)
                b['x'] = random.choice([random.randint(10, 80), random.randint(WIDTH - 100, WIDTH - 20)])

            pygame.draw.rect(surface, b['color'], (b['x'], b['y'], b['size'], b['size']))
            pygame.draw.rect(surface, b['color'], (b['x'] + b['size'], b['y'], b['size'], b['size']))

        # 2. Update and Draw Pac-Man & Ghost
        self.pac_x += self.pac_speed
        if self.pac_x > WIDTH + 80:
            self.pac_x = -80

        pygame.draw.circle(surface, (255, 255, 0), (int(self.pac_x), self.pac_y), 12)
        ghost_x = self.pac_x - 35
        pygame.draw.circle(surface, (255, 0, 0), (int(ghost_x), self.pac_y - 2), 11)
        pygame.draw.rect(surface, (255, 0, 0), (int(ghost_x) - 11, self.pac_y - 2, 22, 12))
        pygame.draw.circle(surface, (255, 255, 255), (int(ghost_x) - 4, self.pac_y - 4), 3)
        pygame.draw.circle(surface, (255, 255, 255), (int(ghost_x) + 4, self.pac_y - 4), 3)

        # 3. Update and Draw Racing Cars
        self.car1_x += 4.5
        self.car2_x -= 3.5

        if self.car1_x > WIDTH + 60:
            self.car1_x = -60
        if self.car2_x < -60:
            self.car2_x = WIDTH + 60

        pygame.draw.rect(surface, (255, 50, 50), (int(self.car1_x), HEIGHT - 25, 30, 14), border_radius=3)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car1_x) + 6, HEIGHT - 10), 4)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car1_x) + 24, HEIGHT - 10), 4)

        pygame.draw.rect(surface, (50, 150, 255), (int(self.car2_x), HEIGHT - 45, 30, 14), border_radius=3)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car2_x) + 6, HEIGHT - 30), 4)
        pygame.draw.circle(surface, (200, 200, 200), (int(self.car2_x) + 24, HEIGHT - 30), 4)


menu_anim = MenuAnimations()


# ---------------- PAC-MAN ENGINE ----------------
def create_pellets():
    pellet_list = []
    for row in range(ROWS):
        for col in range(COLS):
            if maze[row][col] == ".":
                pellet_list.append(
                    pygame.Rect(
                        col * TILE_SIZE + TILE_SIZE // 2 - 3,
                        row * TILE_SIZE + TILE_SIZE // 2 - 3,
                        6, 6
                    )
                )
    return pellet_list


def create_walls():
    wall_list = []
    for row in range(ROWS):
        for col in range(COLS):
            if maze[row][col] == "#":
                wall_list.append(
                    pygame.Rect(
                        col * TILE_SIZE, row * TILE_SIZE,
                        TILE_SIZE, TILE_SIZE
                    )
                )
    return wall_list


def reset_pacman(level):
    player = Player()
    ghosts = []

    if level == 1:
        ghosts.append(Ghost(TILE_SIZE * 9 + 6, TILE_SIZE * 7 + 6, (255, 0, 0), speed=2))
        ghosts.append(Ghost(TILE_SIZE * 5 + 6, TILE_SIZE * 11 + 6, (255, 105, 180), speed=2))
    elif level == 2:
        ghosts.append(Ghost(TILE_SIZE * 9 + 6, TILE_SIZE * 7 + 6, (255, 0, 0), speed=2))
        ghosts.append(Ghost(TILE_SIZE * 5 + 6, TILE_SIZE * 11 + 6, (255, 105, 180), speed=2))
        ghosts.append(Ghost(TILE_SIZE * 13 + 6, TILE_SIZE * 11 + 6, (0, 255, 255), speed=2))
    elif level == 3:
        ghosts.append(Ghost(TILE_SIZE * 9 + 6, TILE_SIZE * 7 + 6, (255, 0, 0), speed=3.5))
        ghosts.append(Ghost(TILE_SIZE * 5 + 6, TILE_SIZE * 11 + 6, (255, 105, 180), speed=3.5))
        ghosts.append(Ghost(TILE_SIZE * 13 + 6, TILE_SIZE * 11 + 6, (0, 255, 255), speed=3.5))

    return player, ghosts, create_pellets()


def run_pacman_game(level):
    stop_menu_music()

    if start_sound:
        start_sound.play()

    walls = create_walls()
    player, ghosts, pellets = reset_pacman(level)

    score = 0
    lives = 3
    winner = False
    game_over = False

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "PACMAN_MENU"

                if event.key == pygame.K_r and (winner or game_over):
                    player, ghosts, pellets = reset_pacman(level)
                    score = 0
                    lives = 3
                    winner = False
                    game_over = False

                if not winner and not game_over:
                    if event.key == pygame.K_LEFT:
                        player.dx = -player.speed
                        player.dy = 0
                    elif event.key == pygame.K_RIGHT:
                        player.dx = player.speed
                        player.dy = 0
                    elif event.key == pygame.K_UP:
                        player.dx = 0
                        player.dy = -player.speed
                    elif event.key == pygame.K_DOWN:
                        player.dx = 0
                        player.dy = player.speed

        if not winner and not game_over:
            player.move(walls)
            for ghost in ghosts:
                ghost.move(walls)

            player_rect = pygame.Rect(player.x, player.y, player.size, player.size)

            for pellet in pellets[:]:
                if player_rect.colliderect(pellet):
                    pellets.remove(pellet)
                    score += 10
                    if coin_sound:
                        coin_sound.play()

            if len(pellets) == 0:
                winner = True
                if victory_sound:
                    victory_sound.play()

            hit_ghost = False
            for ghost in ghosts:
                if player_rect.colliderect(ghost.get_rect()):
                    hit_ghost = True
                    break

            if hit_ghost:
                lives -= 1
                if lives <= 0:
                    game_over = True
                    if game_over_sound:
                        game_over_sound.play()
                else:
                    player, ghosts, _ = reset_pacman(level)

        screen.fill(BLACK)
        for wall in walls:
            pygame.draw.rect(screen, BLUE, wall)
        for pellet in pellets:
            pygame.draw.circle(screen, WHITE, pellet.center, 3)

        player.draw(screen)
        for ghost in ghosts:
            ghost.draw(screen)

        pygame.draw.rect(screen, (40, 40, 40), (0, HEIGHT - 50, WIDTH, 50))
        score_text = font.render(f"Score: {score}", True, WHITE)
        level_text = font.render(f"Lvl: {level}", True, YELLOW)
        lives_text = font.render(f"Lives: {lives}", True, WHITE)

        screen.blit(score_text, (10, HEIGHT - 35))
        screen.blit(level_text, (WIDTH // 2 - 25, HEIGHT - 35))
        screen.blit(lives_text, (WIDTH - 100, HEIGHT - 35))

        if winner:
            winner_text = big_font.render("WINNER!", True, YELLOW)
            restart_text = font.render("Press R to Play Again | ESC for Menu", True, WHITE)
            screen.blit(winner_text, (WIDTH // 2 - winner_text.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 15))

        if game_over:
            game_over_text = big_font.render("GAME OVER", True, (255, 0, 0))
            restart_text = font.render("Press R to Restart | ESC for Menu", True, WHITE)
            screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 15))

        pygame.display.flip()


def pacman_menu():
    selected_level = 0
    options = [
        ("LEVEL 1 (2 GHOSTS)", (255, 220, 80)),
        ("LEVEL 2 (3 GHOSTS)", (70, 220, 245)),
        ("LEVEL 3 (3 FAST GHOSTS)", (255, 80, 80)),
        ("BACK TO MAIN MENU", (130, 130, 130))
    ]

    btn_w, btn_h = 360, 48
    start_y = 120

    while True:
        clock.tick(FPS)
        play_menu_music()
        mouse_pos = pygame.mouse.get_pos()

        for idx in range(len(options)):
            bx = WIDTH // 2 - btn_w // 2
            by = start_y + idx * 60
            rect = pygame.Rect(bx, by, btn_w, btn_h)
            if rect.collidepoint(mouse_pos):
                selected_level = idx

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_level = (selected_level - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected_level = (selected_level + 1) % len(options)
                elif event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"
                elif event.key == pygame.K_RETURN:
                    if selected_level == 0:
                        res = run_pacman_game(1)
                    elif selected_level == 1:
                        res = run_pacman_game(2)
                    elif selected_level == 2:
                        res = run_pacman_game(3)
                    elif selected_level == 3:
                        return "MAIN_MENU"

                    if res == "QUIT":
                        return "QUIT"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if selected_level == 0:
                    res = run_pacman_game(1)
                elif selected_level == 1:
                    res = run_pacman_game(2)
                elif selected_level == 2:
                    res = run_pacman_game(3)
                elif selected_level == 3:
                    return "MAIN_MENU"

                if res == "QUIT":
                    return "QUIT"

        screen.fill((30, 30, 30))
        menu_anim.update_and_draw(screen)

        title_text = big_font.render("PACMAN LEVEL SELECT", True, (70, 220, 245))
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 40))

        for idx, (text, color) in enumerate(options):
            bx = WIDTH // 2 - btn_w // 2
            by = start_y + idx * 60
            rect = pygame.Rect(bx, by, btn_w, btn_h)

            pygame.draw.rect(screen, color, rect, border_radius=8)

            if idx == selected_level:
                pygame.draw.rect(screen, WHITE, rect, width=4, border_radius=8)

            txt_surf = font.render(text, True, (0, 0, 0))
            screen.blit(txt_surf, (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

        pygame.display.flip()


# ---------------- MAIN ARCADE MENU LOOP ----------------
def main_menu():
    selected_option = 0

    buttons = [
        ("PACMAN", (255, 220, 80)),
        ("RACING", (255, 60, 60)),
        ("SPACE INVADERS", (70, 220, 245)),
        ("SNAKE GAME", (125, 220, 80)),
        ("TETRIS", (110, 40, 245)),
        ("DONKEY KONG", (255, 120, 30)),
        ("AGAR.IO", (255, 105, 180)),
        ("EXIT", (130, 130, 130))
    ]

    btn_w, btn_h = 360, 38
    start_y = 80
    gap = 10

    while True:
        clock.tick(FPS)
        play_menu_music()
        mouse_pos = pygame.mouse.get_pos()

        for idx in range(len(buttons)):
            bx = WIDTH // 2 - btn_w // 2
            by = start_y + idx * (btn_h + gap)
            rect = pygame.Rect(bx, by, btn_w, btn_h)
            if rect.collidepoint(mouse_pos):
                selected_option = idx

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_option = (selected_option - 1) % len(buttons)
                elif event.key == pygame.K_DOWN:
                    selected_option = (selected_option + 1) % len(buttons)
                elif event.key == pygame.K_RETURN:
                    result = launch_game(selected_option)
                    if result == "QUIT":
                        pygame.quit()
                        sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                result = launch_game(selected_option)
                if result == "QUIT":
                    pygame.quit()
                    sys.exit()

        screen.fill((30, 30, 30))

        # Render Background Animations
        menu_anim.update_and_draw(screen)

        # Header Title
        title_text = big_font.render("ARCADE GAMES", True, (70, 220, 245))
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 22))

        # Render Buttons
        for idx, (label, color) in enumerate(buttons):
            bx = WIDTH // 2 - btn_w // 2
            by = start_y + idx * (btn_h + gap)
            rect = pygame.Rect(bx, by, btn_w, btn_h)

            pygame.draw.rect(screen, color, rect, border_radius=8)

            if idx == selected_option:
                pygame.draw.rect(screen, WHITE, rect, width=4, border_radius=8)

            txt_surf = font.render(label, True, (0, 0, 0))
            screen.blit(txt_surf, (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

        pygame.display.flip()


def launch_game(option):
    stop_menu_music()
    if option == 0:
        return pacman_menu()
    elif option == 1:
        return run_racing_game(screen, clock)
    elif option == 2:
        return run_space_invaders(screen, clock)
    elif option == 3:
        return run_snake(screen, clock)
    elif option == 4:
        return run_tetris(screen, clock)
    elif option == 5:
        return run_donkey_kong(screen, clock)
    elif option == 6:
        return run_agario(screen, clock)
    elif option == 7:
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main_menu()