import pygame

def run_commander_keen(screen, clock):
    sw, sh = screen.get_size()
    px, py = 50, sh - 80
    vx, vy = 0, 0
    items = [pygame.Rect(200, sh - 120, 16, 16), pygame.Rect(380, sh - 180, 16, 16)]
    score = 0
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
        if keys[pygame.K_SPACE] and py >= sh - 80: vy = -13  # Pogo Jump!

        vy += 0.6
        px += vx
        py += vy

        if py > sh - 80:
            py = sh - 80
            vy = 0

        p_rect = pygame.Rect(px, py, 22, 30)
        for item in items[:]:
            if p_rect.colliderect(item):
                items.remove(item)
                score += 500

        screen.fill((10, 10, 50))
        pygame.draw.rect(screen, (0, 180, 80), (0, sh - 50, sw, 50))
        for item in items: pygame.draw.circle(screen, (255, 50, 255), item.center, 8)
        pygame.draw.rect(screen, (255, 255, 0), p_rect)  # Keen Helmet

        txt = font.render(f"Keen Score: {score} | Arrows to Move | SPACE to Pogo Jump", True, (255, 255, 255))
        screen.blit(txt, (15, 15))
        pygame.display.flip()