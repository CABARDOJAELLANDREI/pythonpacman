import pygame


def run_chips_challenge(screen, clock):
    sw, sh = screen.get_size()

    # 0 = empty, 1 = wall, 2 = chip, 3 = exit door, 4 = exit portal
    level_map = [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 1, 2, 0, 1, 0, 0, 0, 2, 1, 0, 2, 1],
        [1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 1],
        [1, 2, 0, 0, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 3, 1, 1, 1, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 1, 4, 1, 0, 0, 0, 0, 0, 1, 0, 1],
        [1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1],
        [1, 2, 1, 0, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ]

    rows = len(level_map)
    cols = len(level_map[0])
    tile_size = min(sw // cols, (sh - 60) // rows)
    offset_x = (sw - cols * tile_size) // 2
    offset_y = 60 + (sh - 60 - rows * tile_size) // 2

    px, py = 1, 1
    chips_left = sum(row.count(2) for row in level_map)
    door_unlocked = False
    game_won = False

    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"

                if not game_won:
                    nx, ny = px, py
                    if event.key == pygame.K_LEFT:
                        nx -= 1
                    elif event.key == pygame.K_RIGHT:
                        nx += 1
                    elif event.key == pygame.K_UP:
                        ny -= 1
                    elif event.key == pygame.K_DOWN:
                        ny += 1

                    target = level_map[ny][nx]
                    if target == 0:
                        px, py = nx, ny
                    elif target == 2:  # Chip
                        chips_left -= 1
                        level_map[ny][nx] = 0
                        px, py = nx, ny
                        if chips_left == 0:
                            door_unlocked = True
                    elif target == 3 and door_unlocked:  # Unlocked Door
                        level_map[ny][nx] = 0
                        px, py = nx, ny
                    elif target == 4:  # Exit
                        px, py = nx, ny
                        game_won = True

        screen.fill((20, 20, 30))

        # Render Map
        for r in range(rows):
            for c in range(cols):
                rx = offset_x + c * tile_size
                ry = offset_y + r * tile_size
                val = level_map[r][c]

                rect = pygame.Rect(rx, ry, tile_size - 2, tile_size - 2)
                if val == 1:
                    pygame.draw.rect(screen, (80, 80, 100), rect, border_radius=4)  # Wall
                elif val == 2:
                    pygame.draw.rect(screen, (50, 220, 50), rect, border_radius=4)  # Chip
                elif val == 3:
                    color = (200, 200, 50) if door_unlocked else (180, 50, 50)
                    pygame.draw.rect(screen, color, rect, border_radius=4)  # Door
                elif val == 4:
                    pygame.draw.rect(screen, (0, 200, 255), rect, border_radius=4)  # Portal

        # Render Player
        p_rect = pygame.Rect(offset_x + px * tile_size + 4, offset_y + py * tile_size + 4, tile_size - 10,
                             tile_size - 10)
        pygame.draw.rect(screen, (255, 255, 255), p_rect, border_radius=6)

        # Info Header
        status = "Door Unlocked!" if door_unlocked else f"Chips Left: {chips_left}"
        txt = font.render(f"{status} | Arrow Keys to Move | ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 15))

        if game_won:
            win_txt = font.render("LEVEL COMPLETE! Press ESC to return to Menu", True, (0, 255, 150))
            screen.blit(win_txt, (sw // 2 - win_txt.get_width() // 2, sh - 40))

        pygame.display.flip()