import pygame

def run_dangerous_dave(screen, clock):
    sw, sh = screen.get_size()
    px, py = 50, sh - 80
    has_key = False
    key_rect = pygame.Rect(sw // 2, sh - 150, 16, 16)
    door_rect = pygame.Rect(sw - 60, sh - 100, 30, 50)
    won = False
    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: return "MAIN_MENU"

        if not won:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] and px > 10: px -= 3.5
            if keys[pygame.K_RIGHT] and px < sw - 30: px += 3.5

            p_rect = pygame.Rect(px, py, 20, 30)
            if p_rect.colliderect(key_rect): has_key = True
            if p_rect.colliderect(door_rect) and has_key: won = True

        screen.fill((10, 10, 10))
        pygame.draw.rect(screen, (150, 0, 0), (0, sh - 50, sw, 50))
        if not has_key: pygame.draw.rect(screen, (255, 215, 0), key_rect)
        pygame.draw.rect(screen, (100, 100, 255), door_rect)
        pygame.draw.rect(screen, (255, 150, 50), (px, py, 20, 30))  # Dave

        status = "Find the Key and reach the Door!" if not has_key else "Key Collected! Head to Door!"
        if won: status = "LEVEL CLEARED! Press ESC for Menu"

        txt = font.render(f"{status} | ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 15))
        pygame.display.flip()