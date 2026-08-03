import pygame
import random

def run_bomberman(screen, clock):
    sw, sh = screen.get_size()
    grid_w, grid_h = 13, 11
    tile_size = min(sw // (grid_w + 2), sh // (grid_h + 2))
    offset_x = (sw - grid_w * tile_size) // 2
    offset_y = (sh - grid_h * tile_size) // 2

    # Map grid: 0=empty, 1=indestructible, 2=destructible
    grid = [[0 for _ in range(grid_w)] for _ in range(grid_h)]
    for r in range(grid_h):
        for c in range(grid_w):
            if r % 2 == 1 and c % 2 == 1:
                grid[r][c] = 1
            elif not (r < 2 and c < 2) and random.random() < 0.3:
                grid[r][c] = 2

    player_r, player_c = 0, 0
    bombs = []  # dicts: {r, c, timer}
    explosions = []  # dicts: {r, c, timer}
    score = 0
    game_over = False

    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"
                if not game_over:
                    new_r, new_c = player_r, player_c
                    if event.key == pygame.K_LEFT and player_c > 0:
                        new_c -= 1
                    elif event.key == pygame.K_RIGHT and player_c < grid_w - 1:
                        new_c += 1
                    elif event.key == pygame.K_UP and player_r > 0:
                        new_r -= 1
                    elif event.key == pygame.K_DOWN and player_r < grid_h - 1:
                        new_r += 1
                    elif event.key == pygame.K_SPACE:
                        # Place bomb
                        if not any(b['r'] == player_r and b['c'] == player_c for b in bombs):
                            bombs.append({'r': player_r, 'c': player_c, 'timer': 120})

                    if grid[new_r][new_c] == 0 and not any(b['r'] == new_r and b['c'] == new_c for b in bombs):
                        player_r, player_c = new_r, new_c

        # Update Bombs
        for b in bombs[:]:
            b['timer'] -= 1
            if b['timer'] <= 0:
                bombs.remove(b)
                # Trigger Explosion
                explosions.append({'r': b['r'], 'c': b['c'], 'timer': 30})
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    er, ec = b['r'] + dr, b['c'] + dc
                    if 0 <= er < grid_h and 0 <= ec < grid_w:
                        if grid[er][ec] != 1:
                            explosions.append({'r': er, 'c': ec, 'timer': 30})
                            if grid[er][ec] == 2:
                                grid[er][ec] = 0
                                score += 50

        # Update Explosions
        for ex in explosions[:]:
            ex['timer'] -= 1
            if ex['r'] == player_r and ex['c'] == player_c:
                game_over = True
            if ex['timer'] <= 0:
                explosions.remove(ex)

        # Render
        screen.fill((30, 30, 30))

        # Draw Grid
        for r in range(grid_h):
            for c in range(grid_w):
                rect = pygame.Rect(offset_x + c * tile_size, offset_y + r * tile_size, tile_size, tile_size)
                if grid[r][c] == 1:
                    pygame.draw.rect(screen, (100, 100, 100), rect)  # Solid Wall
                elif grid[r][c] == 2:
                    pygame.draw.rect(screen, (180, 100, 40), rect)   # Brick
                else:
                    pygame.draw.rect(screen, (50, 50, 50), rect, 1)  # Empty ground tile border

        # Draw Bombs
        for b in bombs:
            center = (offset_x + b['c'] * tile_size + tile_size // 2, offset_y + b['r'] * tile_size + tile_size // 2)
            pygame.draw.circle(screen, (255, 50, 50), center, tile_size // 3)

        # Draw Explosions
        for ex in explosions:
            rect = pygame.Rect(offset_x + ex['c'] * tile_size, offset_y + ex['r'] * tile_size, tile_size, tile_size)
            pygame.draw.rect(screen, (255, 200, 0), rect)

        # Draw Player
        if not game_over:
            p_center = (offset_x + player_c * tile_size + tile_size // 2, offset_y + player_r * tile_size + tile_size // 2)
            pygame.draw.circle(screen, (0, 220, 255), p_center, tile_size // 3)

        # UI Text
        score_txt = font.render(f"Score: {score} | Arrows to Move, SPACE to Bomb, ESC to Exit", True, (255, 255, 255))
        screen.blit(score_txt, (15, 10))

        if game_over:
            over_txt = font.render("GAME OVER - Press ESC to Return to Menu", True, (255, 50, 50))
            screen.blit(over_txt, (sw // 2 - over_txt.get_width() // 2, sh - 40))

        pygame.display.flip()