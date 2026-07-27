import pygame
import random
from settings import *

def run_donkey_kong(screen, clock):
    # Player Physics Setup
    p_w, p_h = 20, 26
    px, py = 40, HEIGHT - 70
    vx, vy = 0, 0
    speed = 3.5
    jump_power = -9
    gravity = 0.45
    is_grounded = False
    on_ladder = False

    # Platforms
    platforms = [
        pygame.Rect(0, HEIGHT - 40, WIDTH, 20),         # Ground Floor
        pygame.Rect(80, HEIGHT - 120, WIDTH - 80, 15),   # Level 1
        pygame.Rect(0, HEIGHT - 200, WIDTH - 80, 15),    # Level 2
        pygame.Rect(80, HEIGHT - 280, WIDTH - 80, 15),   # Level 3
        pygame.Rect(180, 80, 140, 15)                    # Win Platform (Top)
    ]

    # Ladders
    ladders = [
        pygame.Rect(WIDTH - 120, HEIGHT - 120, 20, 80),
        pygame.Rect(100, HEIGHT - 200, 20, 80),
        pygame.Rect(WIDTH - 140, HEIGHT - 280, 20, 80),
        pygame.Rect(230, 80, 20, 200)
    ]

    # Barrels Setup
    barrels = []
    barrel_timer = 0

    score = 0
    lives = 3
    game_over = False
    winner = False

    font = pygame.font.SysFont("Arial", 20, bold=True)
    big_font = pygame.font.SysFont("Arial", 36, bold=True)

    while True:
        clock.tick(FPS)

        # ---------------- INPUT HANDLING ----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MENU"
                if event.key == pygame.K_r and (game_over or winner):
                    return run_donkey_kong(screen, clock)

                if not game_over and not winner:
                    if event.key == pygame.K_SPACE and is_grounded:
                        vy = jump_power
                        is_grounded = False

        keys = pygame.key.get_pressed()

        if not game_over and not winner:
            # Horizontal Movement
            vx = 0
            if keys[pygame.K_LEFT]:
                vx = -speed
            if keys[pygame.K_RIGHT]:
                vx = speed

            player_rect = pygame.Rect(px, py, p_w, p_h)

            # Check Ladder Touch
            touching_ladder = False
            for lad in ladders:
                if player_rect.colliderect(lad):
                    touching_ladder = True
                    break

            # Vertical Movement (Ladder Climbing vs Gravity)
            if touching_ladder and (keys[pygame.K_UP] or keys[pygame.K_DOWN]):
                on_ladder = True
                vy = -2.5 if keys[pygame.K_UP] else 2.5
            elif not touching_ladder:
                on_ladder = False

            if not on_ladder:
                vy += gravity

            # Apply Horizontal Physics
            px += vx
            px = max(0, min(px, WIDTH - p_w))

            # Apply Vertical Physics
            py += vy
            player_rect = pygame.Rect(px, py, p_w, p_h)

            # Platform Collisions
            is_grounded = False
            if not on_ladder:
                for plat in platforms:
                    if player_rect.colliderect(plat) and vy >= 0 and (py + p_h - vy) <= plat.top + 5:
                        py = plat.top - p_h
                        vy = 0
                        is_grounded = True
                        break

            # Spawn Rolling Barrels
            barrel_timer += 1
            if barrel_timer > 130:
                barrel_timer = 0
                barrels.append({"rect": pygame.Rect(100, 100, 16, 16), "dir": 1})

            # Move Barrels
            for b in barrels[:]:
                b["rect"].x += b["dir"] * 3
                b["rect"].y += 2  # Gravity on barrel

                # Barrel platform collision
                for plat in platforms:
                    if b["rect"].colliderect(plat) and b["rect"].bottom <= plat.top + 10:
                        b["rect"].bottom = plat.top

                # Reverse direction at boundaries
                if b["rect"].right >= WIDTH - 10:
                    b["dir"] = -1
                elif b["rect"].left <= 10:
                    b["dir"] = 1

                # Remove barrels off bottom floor
                if b["rect"].y > HEIGHT:
                    barrels.remove(b)
                    score += 20

                # Player vs Barrel Collision
                if player_rect.colliderect(b["rect"]):
                    barrels.remove(b)
                    lives -= 1
                    px, py = 40, HEIGHT - 70
                    vy = 0
                    if lives <= 0:
                        game_over = True

            # Victory Check (Reaching Top Platform Goal)
            if player_rect.colliderect(platforms[4]):
                winner = True

        # ---------------- DRAWING ----------------
        screen.fill((10, 10, 20))

        # Draw Platforms
        for plat in platforms:
            pygame.draw.rect(screen, (220, 50, 50), plat)

        # Draw Ladders
        for lad in ladders:
            pygame.draw.rect(screen, (100, 200, 255), lad, 2)
            for step in range(lad.top, lad.bottom, 12):
                pygame.draw.line(screen, (100, 200, 255), (lad.left, step), (lad.right, step), 2)

        # Draw Barrels
        for b in barrels:
            pygame.draw.ellipse(screen, (240, 160, 40), b["rect"])

        # Draw Player
        pygame.draw.rect(screen, (50, 255, 100), (px, py, p_w, p_h), border_radius=4)

        # Draw Donkey Kong / Goal Marker at top
        pygame.draw.rect(screen, (160, 80, 40), (220, 30, 45, 50), border_radius=6)

        # HUD
        score_text = font.render(f"SCORE: {score}", True, WHITE)
        lives_text = font.render(f"LIVES: {lives}", True, WHITE)
        esc_text = font.render("ESC: Menu | ARROWS: Move | SPACE: Jump", True, (180, 180, 180))

        screen.blit(score_text, (20, 10))
        screen.blit(lives_text, (160, 10))
        screen.blit(esc_text, (WIDTH - 360, 10))

        if game_over:
            over_text = big_font.render("GAME OVER", True, (255, 50, 50))
            restart_text = font.render("Press R to Restart | ESC for Menu", True, WHITE)
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 30))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))

        if winner:
            win_text = big_font.render("YOU SAVED THE GOAL!", True, YELLOW)
            restart_text = font.render("Press R to Play Again | ESC for Menu", True, WHITE)
            screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 30))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))

        pygame.display.flip()