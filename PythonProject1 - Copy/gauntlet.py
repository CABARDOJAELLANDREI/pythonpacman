import pygame
import random


def run_gauntlet(screen, clock):
    sw, sh = screen.get_size()

    px, py = 100, 100
    p_speed = 3
    health = 100
    score = 0
    game_over = False

    # Projectiles
    shots = []  # dicts: {x, y, dx, dy}

    # Enemies
    enemies = []
    for _ in range(8):
        enemies.append({'x': random.randint(200, sw - 50), 'y': random.randint(100, sh - 100), 'hp': 2})

    # Treasure
    treasures = []
    for _ in range(5):
        treasures.append(pygame.Rect(random.randint(100, sw - 100), random.randint(100, sh - 100), 16, 16))

    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"

        keys = pygame.key.get_pressed()
        if not game_over:
            # Movement
            dx, dy = 0, 0
            if keys[pygame.K_LEFT] and px > 20: dx = -p_speed
            if keys[pygame.K_RIGHT] and px < sw - 20: dx = p_speed
            if keys[pygame.K_UP] and py > 80: dy = -p_speed
            if keys[pygame.K_DOWN] and py < sh - 20: dy = p_speed
            px += dx
            py += dy

            # Shooting
            if keys[pygame.K_SPACE] and len(shots) < 5:
                # Shoot in direction of movement, default right
                sdx = 8 if dx >= 0 else -8
                sdy = 8 if dy > 0 else (-8 if dy < 0 else 0)
                shots.append({'x': px, 'y': py, 'dx': sdx, 'dy': sdy})

            # Update Shots
            for s in shots[:]:
                s['x'] += s['dx']
                s['y'] += s['dy']
                if s['x'] < 0 or s['x'] > sw or s['y'] < 60 or s['y'] > sh:
                    shots.remove(s)
                    continue

                s_rect = pygame.Rect(s['x'] - 4, s['y'] - 4, 8, 8)
                for e in enemies[:]:
                    e_rect = pygame.Rect(e['x'] - 12, e['y'] - 12, 24, 24)
                    if s_rect.colliderect(e_rect):
                        e['hp'] -= 1
                        if s in shots: shots.remove(s)
                        if e['hp'] <= 0:
                            enemies.remove(e)
                            score += 50
                        break

            # Update Enemies & Health Drain
            p_rect = pygame.Rect(px - 10, py - 10, 20, 20)
            for e in enemies:
                if e['x'] < px:
                    e['x'] += 1
                elif e['x'] > px:
                    e['x'] -= 1
                if e['y'] < py:
                    e['y'] += 1
                elif e['y'] > py:
                    e['y'] -= 1

                e_rect = pygame.Rect(e['x'] - 12, e['y'] - 12, 24, 24)
                if p_rect.colliderect(e_rect):
                    health -= 0.2

            # Treasure Collection
            for t in treasures[:]:
                if p_rect.colliderect(t):
                    treasures.remove(t)
                    score += 100
                    health = min(100, health + 15)

            if health <= 0:
                health = 0
                game_over = True

        screen.fill((15, 15, 20))

        # Render Treasures
        for t in treasures:
            pygame.draw.rect(screen, (255, 215, 0), t, border_radius=3)

        # Render Shots
        for s in shots:
            pygame.draw.circle(screen, (255, 255, 0), (int(s['x']), int(s['y'])), 4)

        # Render Enemies
        for e in enemies:
            pygame.draw.circle(screen, (200, 40, 40), (int(e['x']), int(e['y'])), 12)

        # Render Player
        if not game_over:
            pygame.draw.circle(screen, (0, 180, 255), (int(px), int(py)), 10)

        # UI Bar
        pygame.draw.rect(screen, (30, 30, 40), (0, 0, sw, 60))
        txt = font.render(f"Health: {int(health)} | Score: {score} | Arrows to Move, SPACE to Shoot", True,
                          (255, 255, 255))
        screen.blit(txt, (15, 18))

        if game_over:
            over_txt = font.render("HERO HAS DIED! Press ESC for Menu", True, (255, 50, 50))
            screen.blit(over_txt, (sw // 2 - over_txt.get_width() // 2, sh // 2))

        pygame.display.flip()