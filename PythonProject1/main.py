import pygame
import sys
from settings import *
from maze import maze
from player import Player
from ghost import Ghost

pygame.init()
pygame.mixer.init()

start_sound = pygame.mixer.Sound("sounds/starting sound.mp3")
coin_sound = pygame.mixer.Sound("sounds/coin.mp3")
game_over_sound = pygame.mixer.Sound("sounds/game-over.mp3")
victory_sound = pygame.mixer.Sound("sounds/victory.mp3")

start_sound.set_volume(0.6)
coin_sound.set_volume(0.4)
game_over_sound.set_volume(0.8)
victory_sound.set_volume(0.8)

start_sound.play()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pac-Man")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)
big_font = pygame.font.SysFont("Arial", 42)


def create_pellets():

    pellet_list = []

    for row in range(ROWS):
        for col in range(COLS):

            if maze[row][col] == ".":

                pellet_list.append(
                    pygame.Rect(
                        col * TILE_SIZE + TILE_SIZE // 2 - 3,
                        row * TILE_SIZE + TILE_SIZE // 2 - 3,
                        6,
                        6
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
                        col * TILE_SIZE,
                        row * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                )

    return wall_list


def reset_game():

    player = Player()

    ghost1 = Ghost(
        TILE_SIZE * 9 + 6,
        TILE_SIZE * 7 + 6,
        (255, 0, 0)
    )

    ghost2 = Ghost(
        TILE_SIZE * 5 + 6,
        TILE_SIZE * 11 + 6,
        (255, 105, 180)
    )

    return player, ghost1, ghost2, create_pellets()


walls = create_walls()

player, ghost1, ghost2, pellets = reset_game()

score = 0
lives = 3

winner = False
game_over = False

start_sound.play()

running = True

while running:

    clock.tick(FPS)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r and (winner or game_over):

                player, ghost1, ghost2, pellets = reset_game()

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

        ghost1.move(walls)
        ghost2.move(walls)

        player_rect = pygame.Rect(
            player.x,
            player.y,
            player.size,
            player.size
        )
        # Collect Pellets
        for pellet in pellets[:]:

            if player_rect.colliderect(pellet):
                pellets.remove(pellet)
                score += 10
                coin_sound.play()

        # Winner
        if len(pellets) == 0:
            winner = True
            victory_sound.play()

        # Ghost Collision
        if (
                player_rect.colliderect(ghost1.get_rect()) or
                player_rect.colliderect(ghost2.get_rect())
        ):

            lives -= 1

            if lives <= 0:

                game_over = True
                game_over_sound.play()

            else:

                player = Player()

                ghost1 = Ghost(
                    TILE_SIZE * 9 + 6,
                    TILE_SIZE * 7 + 6,
                    (255, 0, 0)
                )

                ghost2 = Ghost(
                    TILE_SIZE * 5 + 6,
                    TILE_SIZE * 11 + 6,
                    (255, 105, 180)
                )

    # ---------------- DRAW ----------------

    screen.fill(BLACK)

    # Draw Maze
    for wall in walls:
        pygame.draw.rect(
            screen,
            BLUE,
            wall
        )

    # Draw Pellets
    for pellet in pellets:
        pygame.draw.circle(
            screen,
            WHITE,
            pellet.center,
            3
        )

    # Draw Player
    player.draw(screen)

    # Draw Ghosts
    ghost1.draw(screen)
    ghost2.draw(screen)

    # Bottom Bar
    pygame.draw.rect(
        screen,
        (40, 40, 40),
        (0, HEIGHT - 50, WIDTH, 50)
    )

    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    lives_text = font.render(
        f"Lives: {lives}",
        True,
        WHITE
    )

    screen.blit(
        score_text,
        (10, HEIGHT - 35)
    )

    screen.blit(
        lives_text,
        (WIDTH - 120, HEIGHT - 35)
    )

    # ---------------- WINNER ----------------

    if winner:
        winner_text = big_font.render(
            "WINNER!",
            True,
            (255, 255, 0)
        )

        restart_text = font.render(
            "Press R to Play Again",
            True,
            WHITE
        )

        screen.blit(
            winner_text,
            (
                WIDTH // 2 - winner_text.get_width() // 2,
                HEIGHT // 2 - 40
            )
        )

        screen.blit(
            restart_text,
            (
                WIDTH // 2 - restart_text.get_width() // 2,
                HEIGHT // 2 + 15
            )
        )

    # ---------------- GAME OVER ----------------

    if game_over:
        game_over_text = big_font.render(
            "GAME OVER",
            True,
            (255, 0, 0)
        )

        restart_text = font.render(
            "Press R to Restart",
            True,
            WHITE
        )

        screen.blit(
            game_over_text,
            (
                WIDTH // 2 - game_over_text.get_width() // 2,
                HEIGHT // 2 - 40
            )
        )

        screen.blit(
            restart_text,
            (
                WIDTH // 2 - restart_text.get_width() // 2,
                HEIGHT // 2 + 15
            )
        )

    pygame.display.flip()

pygame.quit()
sys.exit()