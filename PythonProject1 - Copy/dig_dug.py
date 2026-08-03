import pygame

def run_dig_dug(screen, clock):
    sw, sh = screen.get_size()
    grid_w, grid_h = 16, 12
    tile_w = sw // grid_w
    tile_h = (sh - 60) // grid_h

    # Dirt Grid (True = Dirt exists)
    dirt = [[True for _ in range(grid_w)] for _ in range(grid_h)]
    for r in range(2):  # Sky area
        for c in range(grid_w):
            dirt[r][c] = False

    px, py = grid_w // 2, 2
    dirt[py][px] = False

    enemies = [
        {'x': 3, 'y': 5, 'alive': True},
        {'x': 12, 'y': 8, 'alive': True}
    ]

    score = 0
    font = pygame.font.SysFont("Impact", 22)
    game_over = False

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"
                if not game_over:
                    nx, ny = px, py
                    if event.key == pygame.K_LEFT and px > 0:
                        nx -= 1
                    elif event.key == pygame.K_RIGHT and px < grid_w - 1:
                        nx += 1
                    elif event.key == pygame.K_UP and py > 0:
                        ny -= 1
                    elif event.key == pygame.K_DOWN and py < grid_h - 1:
                        ny += 1

                    px, py = nx, ny
                    if dirt[py][px]:
                        dirt[py][px] = False
                        score += 10

        # Check Enemy Defeat
        for e in enemies:
            if e['alive']:
                if e['x'] == px and e['y'] == py:
                    e['alive'] = False
                    score += 100

        screen.fill((30, 20, 10))

        # Render Dirt
        for r in range(grid_h):
            for c in range(grid_w):
                if dirt[r][c]:
                    rect = pygame.Rect(c * tile_w, 60 + r * tile_h, tile_w - 1, tile_h - 1)
                    pygame.draw.rect(screen, (160, 90, 40), rect)

        # Render Enemies
        for e in enemies:
            if e['alive']:
                center = (e['x'] * tile_w + tile_w // 2, 60 + e['y'] * tile_h + tile_h // 2)
                pygame.draw.circle(screen, (255, 50, 50), center, tile_w // 3)

        # Render Player
        p_center = (px * tile_w + tile_w // 2, 60 + py * tile_h + tile_h // 2)
        pygame.draw.circle(screen, (0, 220, 255), p_center, tile_w // 3)

        # Render Score
        txt = font.render(f"Score: {score} | Arrow Keys to Dig & Attack Enemies | ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 15))

        pygame.display.flip()