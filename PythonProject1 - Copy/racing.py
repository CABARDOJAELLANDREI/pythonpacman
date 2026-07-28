import pygame
import random
import math
from settings import *


# ---------------- CAR CLASS ----------------
class Car:
    def __init__(self, x, y, color, is_player=False, name="AI"):
        self.x = x
        self.y = y
        self.width = 26
        self.height = 44
        self.color = color
        self.is_player = is_player
        self.name = name

        self.speed = 0.0
        self.max_speed = 7.0 if is_player else random.uniform(5.5, 6.8)
        self.accel = 0.15
        self.friction = 0.05

        self.spinout_timer = 0
        self.distance_traveled = 0.0
        self.lap = 1
        self.finished = False

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, screen):
        rect = self.get_rect()

        # Spinout animation effect
        if self.spinout_timer > 0:
            pygame.draw.ellipse(screen, (200, 200, 50), rect.inflate(10, 10), 2)

        # Wheels
        pygame.draw.rect(screen, (20, 20, 20), (self.x - 3, self.y + 6, 4, 10))
        pygame.draw.rect(screen, (20, 20, 20), (self.x + self.width - 1, self.y + 6, 4, 10))
        pygame.draw.rect(screen, (20, 20, 20), (self.x - 3, self.y + self.height - 16, 4, 10))
        pygame.draw.rect(screen, (20, 20, 20), (self.x + self.width - 1, self.y + self.height - 16, 4, 10))

        # Body
        pygame.draw.rect(screen, self.color, rect, border_radius=6)

        # Roof / Windshield
        pygame.draw.rect(screen, (40, 40, 40), (self.x + 4, self.y + 12, self.width - 8, 14), border_radius=2)


# ---------------- MAIN RACING ENGINE ----------------
def run_racing_game(screen, clock):
    # Track Layout Dimensions
    road_width = 280
    road_left = (WIDTH - road_width) // 2
    road_right = road_left + road_width
    lanes = [road_left + 25, road_left + 95, road_left + 165, road_left + 235]

    total_laps = 3
    track_length = 2200.0  # Distance for 1 complete lap

    # Initialize Racers
    player = Car(lanes[1], HEIGHT - 120, (220, 30, 30), is_player=True, name="Player")
    ai1 = Car(lanes[0], HEIGHT - 120, (30, 140, 230), name="AI Blue")
    ai2 = Car(lanes[2], HEIGHT - 180, (230, 200, 30), name="AI Yellow")
    ai3 = Car(lanes[3], HEIGHT - 180, (180, 50, 220), name="AI Purple")

    racers = [player, ai1, ai2, ai3]

    # Spawn Hazards (Oil Slicks & Cones)
    hazards = []
    for _ in range(6):
        hx = random.randint(road_left + 20, road_right - 40)
        hy = random.uniform(-track_length * total_laps, -200)
        h_type = random.choice(["oil", "cone"])
        hazards.append({"rect": pygame.Rect(hx, hy, 24, 24), "type": h_type})

    font = pygame.font.SysFont("Arial", 20, bold=True)
    big_font = pygame.font.SysFont("Arial", 40, bold=True)

    camera_y = 0.0
    game_over = False

    while True:
        clock.tick(FPS)

        # ---------------- INPUT HANDLING ----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MENU"
                if event.key == pygame.K_r and game_over:
                    return run_racing_game(screen, clock)

        keys = pygame.key.get_pressed()

        # ---------------- PLAYER LOGIC ----------------
        if not player.finished:
            if player.spinout_timer > 0:
                player.spinout_timer -= 1
                player.speed = max(0, player.speed - 0.2)
            else:
                # Accelerate / Brake
                if keys[pygame.K_UP]:
                    player.speed = min(player.max_speed, player.speed + player.accel)
                elif keys[pygame.K_DOWN]:
                    player.speed = max(0, player.speed - player.accel * 2)
                else:
                    player.speed = max(0, player.speed - player.friction)

                # Steering
                if keys[pygame.K_LEFT] and player.x > road_left + 8:
                    player.x -= 4.5
                if keys[pygame.K_RIGHT] and player.x < road_right - player.width - 8:
                    player.x += 4.5

        # ---------------- AI LOGIC ----------------
        for car in racers:
            if car.is_player or car.finished:
                continue

            if car.spinout_timer > 0:
                car.spinout_timer -= 1
                car.speed = max(0, car.speed - 0.2)
            else:
                # Maintain Cruising Speed
                car.speed = min(car.max_speed, car.speed + car.accel)

                # AI Hazards Avoidance & Lane Shift
                near_hazard = False
                for h in hazards:
                    rel_y = h["rect"].y - (camera_y - car.y)
                    if 0 < rel_y < 180 and abs(h["rect"].x - car.x) < 35:
                        near_hazard = True
                        if car.x > road_left + 80:
                            car.x -= 3
                        else:
                            car.x += 3
                        break

                if not near_hazard and random.randint(1, 90) == 1:
                    target_lane = random.choice(lanes)
                    if abs(car.x - target_lane) > 5:
                        car.x += 2 if car.x < target_lane else -2

        # ---------------- MOVEMENT & TRACK PROGRESS ----------------
        for car in racers:
            if car.finished:
                continue

            car.distance_traveled += car.speed
            car.lap = int(car.distance_traveled // track_length) + 1

            if car.lap > total_laps:
                car.lap = total_laps
                car.finished = True
                car.speed = 0

        # Sync Camera Position to Player
        camera_y = player.distance_traveled

        # ---------------- COLLISIONS ----------------
        for i in range(len(racers)):
            for j in range(i + 1, len(racers)):
                c1, c2 = racers[i], racers[j]

                # Check bounding overlap relative to camera
                c1_rel_y = player.y - (c1.distance_traveled - player.distance_traveled)
                c2_rel_y = player.y - (c2.distance_traveled - player.distance_traveled)

                r1 = pygame.Rect(c1.x, c1_rel_y, c1.width, c1.height)
                r2 = pygame.Rect(c2.x, c2_rel_y, c2.width, c2.height)

                if r1.colliderect(r2):
                    c1.speed *= 0.6
                    c2.speed *= 0.6
                    if c1.x < c2.x:
                        c1.x -= 5
                        c2.x += 5
                    else:
                        c1.x += 5
                        c2.x -= 5

        # Check Hazard Collisions
        for h in hazards:
            rel_h_y = h["rect"].y + (camera_y % track_length)
            h_screen_rect = pygame.Rect(h["rect"].x, rel_h_y, h["rect"].width, h["rect"].height)

            for car in racers:
                car_rel_y = player.y - (car.distance_traveled - player.distance_traveled)
                car_rect = pygame.Rect(car.x, car_rel_y, car.width, car.height)

                if car_rect.colliderect(h_screen_rect):
                    if h["type"] == "oil":
                        car.spinout_timer = 30
                    elif h["type"] == "cone":
                        car.speed *= 0.4

        # ---------------- LEADERBOARD POSITIONS ----------------
        racers.sort(key=lambda c: c.distance_traveled, reverse=True)
        player_rank = racers.index(player) + 1

        if player.finished or all(c.finished for c in racers):
            game_over = True

        # ---------------- RENDERING ----------------
        screen.fill((35, 130, 35))  # Grass Background

        # Draw Asphalt Road
        pygame.draw.rect(screen, (50, 50, 55), (road_left, 0, road_width, HEIGHT))
        pygame.draw.line(screen, WHITE, (road_left, 0), (road_left, HEIGHT), 6)
        pygame.draw.line(screen, WHITE, (road_right, 0), (road_right, HEIGHT), 6)

        # Draw Dynamic Lane Markings
        lane_offset = int(camera_y) % 60
        for y in range(-60, HEIGHT + 60, 60):
            draw_y = y + lane_offset
            for lx in [road_left + 70, road_left + 140, road_left + 210]:
                pygame.draw.line(screen, (200, 200, 200), (lx, draw_y), (lx, draw_y + 25), 2)

        # Start/Finish Line
        finish_rel_y = player.y - ((track_length * total_laps) - camera_y)
        if -50 < finish_rel_y < HEIGHT:
            for bx in range(road_left, road_right, 20):
                color = WHITE if (bx // 20) % 2 == 0 else BLACK
                pygame.draw.rect(screen, color, (bx, finish_rel_y, 20, 15))

        # Draw Hazards
        for h in hazards:
            rel_h_y = h["rect"].y + (camera_y % track_length)
            if -40 < rel_h_y < HEIGHT + 40:
                if h["type"] == "oil":
                    pygame.draw.ellipse(screen, (10, 10, 10), (h["rect"].x, rel_h_y, 26, 18))
                elif h["type"] == "cone":
                    pygame.draw.polygon(screen, (255, 110, 0), [
                        (h["rect"].x + 10, rel_h_y),
                        (h["rect"].x, rel_h_y + 20),
                        (h["rect"].x + 20, rel_h_y + 20)
                    ])

        # Draw Cars
        for car in racers:
            rel_car_y = player.y - (car.distance_traveled - player.distance_traveled)
            if -60 < rel_car_y < HEIGHT + 60:
                # Temporarily offset position to render
                orig_y = car.y
                car.y = rel_car_y
                car.draw(screen)
                car.y = orig_y

        # HUD Display
        pygame.draw.rect(screen, (20, 20, 20), (0, 0, WIDTH, 50))

        pos_text = font.render(f"POS: {player_rank} / 4", True, YELLOW)
        lap_text = font.render(f"LAP: {player.lap} / {total_laps}", True, WHITE)
        speed_text = font.render(f"SPEED: {int(player.speed * 20)} MPH", True, WHITE)
        esc_text = font.render("ESC: Menu", True, (180, 180, 180))

        screen.blit(pos_text, (20, 14))
        screen.blit(lap_text, (150, 14))
        screen.blit(speed_text, (280, 14))
        screen.blit(esc_text, (WIDTH - 110, 14))

        # Game Over Banner
        if game_over:
            rank_suffix = {1: "ST", 2: "ND", 3: "RD", 4: "TH"}[player_rank]
            res_color = (50, 255, 50) if player_rank == 1 else (255, 215, 0)

            end_text = big_font.render(f"FINISHED {player_rank}{rank_suffix} PLACE!", True, res_color)
            restart_text = font.render("Press R to Re-race | ESC for Main Menu", True, WHITE)

            screen.blit(end_text, (WIDTH // 2 - end_text.get_width() // 2, HEIGHT // 2 - 40))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))

        pygame.display.flip()