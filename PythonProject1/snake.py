import pygame
import random
from settings import *

def run_snake(screen, clock):
    grid_size = TILE_SIZE
    cols = COLS
    rows = ROWS

    # Snake State
    snake = [
        [cols // 2, rows // 2],
        [cols // 2 - 1, rows // 2],
        [cols // 2 - 2, rows // 2]
    ]
    dx, dy = 1, 0  # Starting direction (moving right)

    # Spawn Food
    def get_random_food():
        while True:
            fx = random.randint(0, cols - 1)
            fy = random.randint(0, rows - 1)
            if [fx, fy] not in snake:
                return [fx, fy]

    food = get_random_food()
    score = 0
    game_over = False

    font = pygame.font.SysFont("Arial", 22, bold=True)
    big_font = pygame.font.SysFont("Arial", 38, bold=True)

    # Move timer (controls snake speed independent of screen FPS)
    move_delay = 120  # milliseconds
    last_move_time = pygame.time.get_ticks()

    while True:
        clock.tick(FPS)
        current_time = pygame.time.get_ticks()

        # ---------------- INPUT HANDLING ----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MENU"
                if event.key == pygame.K_r and game_over:
                    return run_snake(screen, clock)

                if not game_over:
                    if event.key == pygame.K_UP and dy == 0:
                        dx, dy = 0, -1
                    elif event.key == pygame.K_DOWN and dy == 0:
                        dx, dy = 0, 1
                    elif event.key == pygame.K_LEFT and dx == 0:
                        dx, dy = -1, 0
                    elif event.key == pygame.K_RIGHT and dx == 0:
                        dx, dy = 1, 0

        # ---------------- GAME LOGIC ----------------
        if not game_over and current_time - last_move_time > move_delay:
            last_move_time = current_time

            new_head = [snake[0][0] + dx, snake[0][1] + dy]

            # Wall Collision
            if new_head[0] < 0 or new_head[0] >= cols or new_head[1] < 0 or new_head[1] >= rows:
                game_over = True

            # Self Collision
            elif new_head in snake:
                game_over = True

            else:
                snake.insert(0, new_head)

                # Eat Food
                if new_head == food:
                    score += 10
                    food = get_random_food()
                    # Slightly speed up as score increases
                    move_delay = max(50, 120 - (score // 30) * 10)
                else:
                    snake.pop()

        # ---------------- DRAWING ----------------
        screen.fill((15, 20, 30))

        # Grid background
        for r in range(rows):
            for c in range(cols):
                rect = pygame.Rect(c * grid_size, r * grid_size, grid_size, grid_size)
                pygame.draw.rect(screen, (25, 30, 45), rect, 1)

        # Draw Food
        food_rect = pygame.Rect(food[0] * grid_size + 3, food[1] * grid_size + 3, grid_size - 6, grid_size - 6)
        pygame.draw.ellipse(screen, (255, 50, 50), food_rect)

        # Draw Snake
        for idx, segment in enumerate(snake):
            seg_rect = pygame.Rect(segment[0] * grid_size + 2, segment[1] * grid_size + 2, grid_size - 4, grid_size - 4)
            color = (50, 220, 80) if idx == 0 else (30, 170, 60)
            pygame.draw.rect(screen, color, seg_rect, border_radius=5)

        # HUD
        pygame.draw.rect(screen, (10, 12, 18), (0, HEIGHT - 45, WIDTH, 45))
        score_text = font.render(f"SCORE: {score}", True, WHITE)
        esc_text = font.render("ESC: Menu", True, (180, 180, 180))

        screen.blit(score_text, (20, HEIGHT - 33))
        screen.blit(esc_text, (WIDTH - 110, HEIGHT - 33))

        if game_over:
            over_text = big_font.render("GAME OVER", True, (255, 50, 50))
            restart_text = font.render("Press R to Restart | ESC for Menu", True, WHITE)
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 15))

        pygame.display.flip()