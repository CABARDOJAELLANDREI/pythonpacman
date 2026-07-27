import pygame
import sys
import os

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

pygame.init()
pygame.mixer.init()

# Audio Setup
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
    print(f"Warning: Sound files could not be loaded: {e}")

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arcade Game Center")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 22)
big_font = pygame.font.SysFont("Arial", 38)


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
    try:
        start_sound.play()
    except NameError:
        pass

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
                    try:
                        coin_sound.play()
                    except NameError:
                        pass

            if len(pellets) == 0:
                winner = True
                try:
                    victory_sound.play()
                except NameError:
                    pass

            hit_ghost = False
            for ghost in ghosts:
                if player_rect.colliderect(ghost.get_rect()):
                    hit_ghost = True
                    break

            if hit_ghost:
                lives -= 1
                if lives <= 0:
                    game_over = True
                    try:
                        game_over_sound.play()
                    except NameError:
                        pass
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
        "Level 1 (2 Ghosts)",
        "Level 2 (3 Ghosts)",
        "Level 3 (3 Fast Ghosts)",
        "Back to Main Menu"
    ]

    while True:
        clock.tick(FPS)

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

        screen.fill(BLACK)
        title_text = big_font.render("PAC-MAN LEVEL SELECT", True, YELLOW)
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 80))

        inst_text = font.render("Choose your difficulty:", True, WHITE)
        screen.blit(inst_text, (WIDTH // 2 - inst_text.get_width() // 2, 140))

        for idx, option in enumerate(options):
            color = YELLOW if idx == selected_level else WHITE
            prefix = "> " if idx == selected_level else "  "
            opt_text = font.render(prefix + option, True, color)
            screen.blit(opt_text, (WIDTH // 2 - 120, 210 + idx * 50))

        pygame.display.flip()


# ---------------- MAIN ARCADE MENU LOOP ----------------
def main_menu():
    selected_option = 0
    options = [
        "1. Pac-Man (3 Levels)",
        "2. Sports & Racing",
        "3. Space Invaders",
        "4. Snake",
        "5. Tetris",
        "6. Donkey Kong",
        "7. Exit"
    ]

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_option = (selected_option - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected_option = (selected_option + 1) % len(options)
                elif event.key == pygame.K_RETURN:
                    result = None
                    if selected_option == 0:
                        result = pacman_menu()
                    elif selected_option == 1:
                        result = run_racing_game(screen, clock)
                    elif selected_option == 2:
                        result = run_space_invaders(screen, clock)
                    elif selected_option == 3:
                        result = run_snake(screen, clock)
                    elif selected_option == 4:
                        result = run_tetris(screen, clock)
                    elif selected_option == 5:
                        result = run_donkey_kong(screen, clock)
                    elif selected_option == 6:
                        pygame.quit()
                        sys.exit()

                    if result == "QUIT":
                        pygame.quit()
                        sys.exit()

        screen.fill(BLACK)

        title_text = big_font.render("ARCADE GAME CENTER", True, YELLOW)
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 40))

        instruction_text = font.render("Use UP/DOWN arrows & ENTER to select", True, WHITE)
        screen.blit(instruction_text, (WIDTH // 2 - instruction_text.get_width() // 2, 90))

        for idx, option in enumerate(options):
            color = YELLOW if idx == selected_option else WHITE
            prefix = "> " if idx == selected_option else "  "
            opt_text = font.render(prefix + option, True, color)
            screen.blit(opt_text, (WIDTH // 2 - 120, 145 + idx * 40))

        pygame.display.flip()


if __name__ == "__main__":
    main_menu()