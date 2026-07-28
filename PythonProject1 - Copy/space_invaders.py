import pygame
import random
from settings import *

def run_space_invaders(screen, clock):
    # Player Spaceship Properties
    player_width, player_height = 36, 24
    player_x = WIDTH // 2 - player_width // 2
    player_y = HEIGHT - 70
    player_speed = 5

    # Player Lasers / Shooting
    lasers = []
    laser_speed = 9
    shoot_cooldown = 0  # Frame timer between continuous shots

    # Invader Lasers
    enemy_lasers = []
    enemy_laser_speed = 4

    # Invaders Grid
    invaders = []
    invader_rows = 4
    invader_cols = 8
    invader_width, invader_height = 28, 20
    invader_dir = 1
    invader_speed = 1.6

    for row in range(invader_rows):
        for col in range(invader_cols):
            x = 60 + col * 55
            y = 60 + row * 38
            invaders.append(pygame.Rect(x, y, invader_width, invader_height))

    # Bunkers / Shields
    bunkers = []
    bunker_width, bunker_height = 54, 26
    for i in range(3):
        bx = 75 + i * 180
        by = HEIGHT - 140
        bunkers.append({"rect": pygame.Rect(bx, by, bunker_width, bunker_height), "hp": 10})

    score = 0
    lives = 3
    game_over = False
    winner = False

    font = pygame.font.SysFont("Arial", 20, bold=True)
    big_font = pygame.font.SysFont("Arial", 38, bold=True)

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
                    return run_space_invaders(screen, clock)

        keys = pygame.key.get_pressed()

        if not game_over and not winner:
            # Player Steering
            if keys[pygame.K_LEFT] and player_x > 20:
                player_x -= player_speed
            if keys[pygame.K_RIGHT] and player_x < WIDTH - player_width - 20:
                player_x += player_speed

            # Player Shooting System
            if shoot_cooldown > 0:
                shoot_cooldown -= 1

            if keys[pygame.K_SPACE] and shoot_cooldown == 0:
                # Spawn a new laser beam coming directly out of the ship's cannon
                laser_rect = pygame.Rect(player_x + player_width // 2 - 2, player_y - 10, 4, 14)
                lasers.append(laser_rect)
                shoot_cooldown = 12  # Delay before firing next shot

            # Move Player Lasers Upward
            for laser in lasers[:]:
                laser.y -= laser_speed
                if laser.y < -20:
                    lasers.remove(laser)

            # Move Invaders
            move_down = False
            for inv in invaders:
                inv.x += invader_dir * invader_speed
                if inv.right >= WIDTH - 15 or inv.left <= 15:
                    move_down = True

            if move_down:
                invader_dir *= -1
                for inv in invaders:
                    inv.y += 14
                    if inv.bottom >= player_y:
                        game_over = True

            # Enemy Attacks
            if invaders and random.randint(1, 40) == 1:
                shooter = random.choice(invaders)
                enemy_lasers.append(pygame.Rect(shooter.centerx - 2, shooter.bottom, 4, 10))

            # Move Enemy Lasers Downward
            for el in enemy_lasers[:]:
                el.y += enemy_laser_speed
                if el.y > HEIGHT:
                    enemy_lasers.remove(el)

            # ---------------- COLLISIONS ----------------

            # Player Lasers vs Invaders
            for laser in lasers[:]:
                for inv in invaders[:]:
                    if laser.colliderect(inv):
                        if laser in lasers:
                            lasers.remove(laser)
                        invaders.remove(inv)
                        score += 20
                        break

            # Player Lasers vs Bunkers
            for laser in lasers[:]:
                for bunker in bunkers[:]:
                    if laser.colliderect(bunker["rect"]):
                        if laser in lasers:
                            lasers.remove(laser)
                        bunker["hp"] -= 1
                        if bunker["hp"] <= 0:
                            bunkers.remove(bunker)
                        break

            # Enemy Lasers vs Bunkers
            for el in enemy_lasers[:]:
                for bunker in bunkers[:]:
                    if el.colliderect(bunker["rect"]):
                        if el in enemy_lasers:
                            enemy_lasers.remove(el)
                        bunker["hp"] -= 1
                        if bunker["hp"] <= 0:
                            bunkers.remove(bunker)
                        break

            # Enemy Lasers vs Player Spaceship
            player_rect = pygame.Rect(player_x, player_y, player_width, player_height)
            for el in enemy_lasers[:]:
                if el.colliderect(player_rect):
                    enemy_lasers.remove(el)
                    lives -= 1
                    if lives <= 0:
                        game_over = True

            # Check Win Condition
            if len(invaders) == 0:
                winner = True

        # ---------------- DRAWING ----------------
        screen.fill((10, 10, 25))  # Dark Deep Space

        # Background Stars
        for star in range(25):
            sx = (star * 67 + 12) % WIDTH
            sy = (star * 91 + 40) % HEIGHT
            pygame.draw.circle(screen, (180, 180, 220), (sx, sy), 1)

        # Draw Player Spaceship
        # Wings & Body
        pygame.draw.polygon(screen, (0, 230, 255), [
            (player_x + player_width // 2, player_y - 6),      # Nose
            (player_x, player_y + player_height),              # Left Wing
            (player_x + player_width // 2, player_y + 14),     # Engine Core
            (player_x + player_width, player_y + player_height)# Right Wing
        ])
        # Cockpit
        pygame.draw.circle(screen, (255, 255, 255), (player_x + player_width // 2, player_y + 8), 3)

        # Muzzle Flash Effect when firing
        if shoot_cooldown > 8:
            pygame.draw.circle(screen, (255, 255, 0), (player_x + player_width // 2, player_y - 8), 5)

        # Draw Invaders
        for inv in invaders:
            pygame.draw.rect(screen, (255, 40, 80), inv, border_radius=4)
            pygame.draw.circle(screen, (255, 255, 255), (inv.x + 7, inv.y + 7), 2)
            pygame.draw.circle(screen, (255, 255, 255), (inv.x + 21, inv.y + 7), 2)

        # Draw Bunkers
        for bunker in bunkers:
            b_color = (0, 150 + bunker["hp"] * 10, 255)
            pygame.draw.rect(screen, b_color, bunker["rect"], border_radius=3)

        # Draw Player Laser Beams (Bright Cyan Glow)
        for laser in lasers:
            pygame.draw.rect(screen, (0, 255, 255), laser)
            pygame.draw.rect(screen, (255, 255, 255), laser.inflate(-2, -2))

        # Draw Enemy Lasers (Red)
        for el in enemy_lasers:
            pygame.draw.rect(screen, (255, 60, 60), el)

        # HUD Top Bar
        score_text = font.render(f"SCORE: {score}", True, WHITE)
        lives_text = font.render(f"LIVES: {lives}", True, WHITE)
        esc_text = font.render("ESC: Menu", True, (180, 180, 180))

        screen.blit(score_text, (20, 15))
        screen.blit(lives_text, (160, 15))
        screen.blit(esc_text, (WIDTH - 110, 15))

        # Banners
        if game_over:
            over_text = big_font.render("GAME OVER", True, (255, 50, 50))
            restart_text = font.render("Press R to Restart | ESC for Menu", True, WHITE)
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 15))

        if winner:
            win_text = big_font.render("VICTORY!", True, YELLOW)
            restart_text = font.render("Press R to Play Again | ESC for Menu", True, WHITE)
            screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 15))

        pygame.display.flip()