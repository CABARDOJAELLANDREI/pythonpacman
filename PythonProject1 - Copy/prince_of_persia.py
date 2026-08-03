import pygame

def run_prince_of_persia(screen, clock):
    sw, sh = screen.get_size()
    px, py = 40, sh - 70
    vx, vy = 0, 0
    on_ground = False
    spikes = [pygame.Rect(220, sh - 48, 60, 8), pygame.Rect(420, sh - 48, 60, 8)]
    door = pygame.Rect(sw - 60, sh - 100, 30, 60)
    won, dead = False, False
    font = pygame.font.SysFont("Impact", 22)

    while True:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: return "MAIN_MENU"

        if not won and not dead:
            keys = pygame.key.get_pressed()
            vx = 0
            if keys[pygame.K_LEFT]: vx = -2.5
            if keys[pygame.K_RIGHT]: vx = 2.5
            if keys[pygame.K_SPACE] and on_ground:
                vy = -10
                on_ground = False

            vy += 0.5
            px += vx
            py += vy

            p_rect = pygame.Rect(px, py, 18, 32)
            if py >= sh - 72:
                py = sh - 72
                vy = 0
                on_ground = True

            for s in spikes:
                if p_rect.colliderect(s): dead = True
            if p_rect.colliderect(door): won = True

        screen.fill((30, 20, 25))
        pygame.draw.rect(screen, (80, 70, 60), (0, sh - 40, sw, 40))  # Ground
        for s in spikes: pygame.draw.rect(screen, (200, 50, 50), s)  # Spikes
        pygame.draw.rect(screen, (210, 180, 140), door)             # Door
        if not dead: pygame.draw.rect(screen, (240, 240, 240), (px, py, 18, 32))  # Prince

        msg = "Precision Jump across Spikes to reach the Exit!"
        if dead: msg = "DEADLY TRAP! Press ESC to return"
        if won: msg = "ESCAPE SUCCESSFUL! Press ESC to return"

        txt = font.render(f"{msg} | ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 15))
        pygame.display.flip()