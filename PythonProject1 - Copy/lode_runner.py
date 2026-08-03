import pygame

def run_lode_runner(screen, clock):
    sw, sh = screen.get_size()
    px, py = 50, sh - 70
    gold_list = [pygame.Rect(200, sh - 170, 12, 12), pygame.Rect(400, sh - 270, 12, 12)]
    platforms = [pygame.Rect(0, sh - 40, sw, 40), pygame.Rect(150, sh - 140, 200, 15), pygame.Rect(350, sh - 240, 200, 15)]
    ladders = [pygame.Rect(220, sh - 140, 20, 100), pygame.Rect(420, sh - 240, 20, 100)]
    score = 0
    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: return "MAIN_MENU"

        keys = pygame.key.get_pressed()
        p_rect = pygame.Rect(px, py, 20, 28)
        on_ladder = any(p_rect.colliderect(l) for l in ladders)

        dx, dy = 0, 0
        if keys[pygame.K_LEFT]: dx = -3
        if keys[pygame.K_RIGHT]: dx = 3
        if keys[pygame.K_UP] and on_ladder: dy = -3
        if keys[pygame.K_DOWN] and on_ladder: dy = 3

        if not on_ladder: dy += 4  # Gravity
        px += dx
        py += dy

        p_rect = pygame.Rect(px, py, 20, 28)
        for plat in platforms:
            if p_rect.colliderect(plat) and dy >= 0:
                py = plat.top - 28
                p_rect.y = py

        for g in gold_list[:]:
            if p_rect.colliderect(g):
                gold_list.remove(g)
                score += 250

        screen.fill((20, 20, 20))
        for plat in platforms: pygame.draw.rect(screen, (180, 100, 50), plat)
        for lad in ladders: pygame.draw.rect(screen, (200, 200, 200), lad)
        for g in gold_list: pygame.draw.rect(screen, (255, 215, 0), g)
        pygame.draw.rect(screen, (0, 255, 255), p_rect)  # Player

        txt = font.render(f"Gold Score: {score} | Arrows to Move/Climb | ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 15))
        pygame.display.flip()