import pygame

def run_jazz_jackrabbit(screen, clock):
    sw, sh = screen.get_size()
    px, py = 50, sh - 80
    shots = []
    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: return "MAIN_MENU"
                if event.key == pygame.K_f: shots.append(pygame.Rect(px + 20, py + 10, 12, 6))

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and px > 10: px -= 6
        if keys[pygame.K_RIGHT] and px < sw - 30: px += 6

        for s in shots[:]:
            s.x += 12
            if s.x > sw: shots.remove(s)

        screen.fill((20, 50, 20))
        pygame.draw.rect(screen, (70, 40, 20), (0, sh - 50, sw, 50))
        for s in shots: pygame.draw.rect(screen, (255, 200, 0), s)
        pygame.draw.rect(screen, (50, 220, 50), (px, py, 24, 30))  # Jazz

        txt = font.render("Fast-Paced Action! Arrows to Run | F to Shoot | ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 15))
        pygame.display.flip()