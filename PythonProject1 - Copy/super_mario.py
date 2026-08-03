import pygame

def run_super_mario(screen, clock):
    sw, sh = screen.get_size()
    px, py = 50, sh - 100
    vx, vy = 0, 0
    on_ground = False
    score = 0
    coins = [pygame.Rect(200, sh - 140, 16, 16), pygame.Rect(350, sh - 200, 16, 16), pygame.Rect(500, sh - 140, 16, 16)]
    platforms = [
        pygame.Rect(0, sh - 40, sw, 40),
        pygame.Rect(180, sh - 100, 100, 20),
        pygame.Rect(320, sh - 160, 100, 20),
        pygame.Rect(480, sh - 100, 100, 20)
    ]
    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: return "MAIN_MENU"

        keys = pygame.key.get_pressed()
        vx = 0
        if keys[pygame.K_LEFT]: vx = -4
        if keys[pygame.K_RIGHT]: vx = 4
        if keys[pygame.K_SPACE] and on_ground:
            vy = -12
            on_ground = False

        vy += 0.6  # Gravity
        px += vx
        py += vy

        p_rect = pygame.Rect(px, py, 24, 32)
        on_ground = False
        for plat in platforms:
            if p_rect.colliderect(plat) and vy > 0 and (py + 32 - vy) <= plat.top + 10:
                py = plat.top - 32
                vy = 0
                on_ground = True
                p_rect.y = py

        for coin in coins[:]:
            if p_rect.colliderect(coin):
                coins.remove(coin)
                score += 100

        screen.fill((100, 140, 255))
        for plat in platforms: pygame.draw.rect(screen, (139, 69, 19), plat)
        for coin in coins: pygame.draw.circle(screen, (255, 215, 0), coin.center, 8)
        pygame.draw.rect(screen, (255, 0, 0), p_rect, border_radius=4)  # Mario

        txt = font.render(f"Score: {score} | Arrows to Move | SPACE to Jump | ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 15))
        pygame.display.flip()