import pygame
import math
import random

# World Settings
WORLD_WIDTH = 2600
WORLD_HEIGHT = 1800


class Food:
    def __init__(self):
        self.x = random.randint(0, WORLD_WIDTH)
        self.y = random.randint(0, WORLD_HEIGHT)
        self.radius = 9  # Large food
        self.color = (random.randint(60, 255), random.randint(60, 255), random.randint(60, 255))

    def draw(self, surface, camera_x, camera_y, zoom):
        screen_x = (self.x - camera_x) * zoom
        screen_y = (self.y - camera_y) * zoom
        r = max(2, int(self.radius * zoom))
        pygame.draw.circle(surface, self.color, (int(screen_x), int(screen_y)), r)


class AICell:
    def __init__(self):
        self.x = float(random.randint(100, WORLD_WIDTH - 100))
        self.y = float(random.randint(100, WORLD_HEIGHT - 100))
        self.radius = float(random.randint(22, 45))
        self.color = (random.randint(100, 255), random.randint(50, 200), random.randint(50, 200))
        self.vx = 0.0
        self.vy = 0.0

    def move(self, player_nodes, ai_cells, foods):
        speed = max(1.8, 6.0 - (self.radius / 25.0))
        target_dx, target_dy = 0.0, 0.0

        # Detection radius based on size
        perception = 450.0

        threat = None
        threat_dist = float('inf')
        prey = None
        prey_dist = float('inf')

        # 1. Scan Player Nodes
        for p in player_nodes:
            dist = math.hypot(p.x - self.x, p.y - self.y)
            if dist < perception:
                if p.radius > self.radius * 1.05 and dist < threat_dist:
                    threat = p
                    threat_dist = dist
                elif self.radius > p.radius * 1.05 and dist < prey_dist:
                    prey = p
                    prey_dist = dist

        # 2. Scan other AI cells
        for ai in ai_cells:
            if ai is self:
                continue
            dist = math.hypot(ai.x - self.x, ai.y - self.y)
            if dist < perception:
                if ai.radius > self.radius * 1.05 and dist < threat_dist:
                    threat = ai
                    threat_dist = dist
                elif self.radius > ai.radius * 1.05 and dist < prey_dist:
                    prey = ai
                    prey_dist = dist

        # 3. Decision Hierarchy: Flee > Hunt > Eat Food
        if threat:
            # Run directly away from the bigger target
            target_dx = self.x - threat.x
            target_dy = self.y - threat.y
        elif prey:
            # Actively chase the smaller target
            target_dx = prey.x - self.x
            target_dy = prey.y - self.y
        else:
            # Find nearest food dot
            closest_food = None
            closest_food_dist = float('inf')
            for food in foods:
                dist = math.hypot(food.x - self.x, food.y - self.y)
                if dist < closest_food_dist:
                    closest_food_dist = dist
                    closest_food = food

            if closest_food:
                target_dx = closest_food.x - self.x
                target_dy = closest_food.y - self.y

        # Apply calculated movement direction
        dist = math.hypot(target_dx, target_dy)
        if dist > 0:
            desired_vx = (target_dx / dist) * speed
            desired_vy = (target_dy / dist) * speed
            # Smooth steering transition
            self.vx += (desired_vx - self.vx) * 0.1
            self.vy += (desired_vy - self.vy) * 0.1

        self.x += self.vx
        self.y += self.vy

        # Border bounce safety
        if self.x - self.radius < 0:
            self.x = self.radius
            self.vx *= -1
        elif self.x + self.radius > WORLD_WIDTH:
            self.x = WORLD_WIDTH - self.radius
            self.vx *= -1

        if self.y - self.radius < 0:
            self.y = self.radius
            self.vy *= -1
        elif self.y + self.radius > WORLD_HEIGHT:
            self.y = WORLD_HEIGHT - self.radius
            self.vy *= -1

    def draw(self, surface, camera_x, camera_y, zoom):
        screen_x = (self.x - camera_x) * zoom
        screen_y = (self.y - camera_y) * zoom
        r = max(2, int(self.radius * zoom))
        pygame.draw.circle(surface, self.color, (int(screen_x), int(screen_y)), r)


class PlayerCellNode:
    def __init__(self, x, y, radius):
        self.x = float(x)
        self.y = float(y)
        self.radius = float(radius)
        self.vx = 0.0
        self.vy = 0.0
        self.slide_vx = 0.0
        self.slide_vy = 0.0
        self.merge_timer = 180  # ~3 seconds before pulling back together

        # Squish deformation parameters
        self.scale_x = 1.0
        self.scale_y = 1.0

    def split(self, mouse_world_x, mouse_world_y):
        if self.radius < 22:
            return None

        # Half mass
        self.radius /= 1.414

        # Trajectory towards mouse
        dx = mouse_world_x - self.x
        dy = mouse_world_y - self.y
        dist = math.hypot(dx, dy)
        if dist == 0:
            dx, dy, dist = 1, 0, 1

        nx, ny = dx / dist, dy / dist

        # Create child node
        new_node = PlayerCellNode(self.x + nx * (self.radius + 6), self.y + ny * (self.radius + 6), self.radius)

        # High launch power for a long, smooth slide
        slide_force = 19.0
        new_node.slide_vx = nx * slide_force
        new_node.slide_vy = ny * slide_force

        # Recoil parent slightly
        self.slide_vx -= nx * (slide_force * 0.25)
        self.slide_vy -= ny * (slide_force * 0.25)

        self.merge_timer = 180
        return new_node

    def update(self, mouse_world_x, mouse_world_y):
        if self.merge_timer > 0:
            self.merge_timer -= 1

        # Smooth slide impulse decay
        self.x += self.slide_vx
        self.y += self.slide_vy
        self.slide_vx *= 0.925
        self.slide_vy *= 0.925

        # Steering movement towards mouse target
        dx = mouse_world_x - self.x
        dy = mouse_world_y - self.y
        dist = math.hypot(dx, dy)

        if dist > 3:
            max_speed = max(2.0, 7.5 - (self.radius / 20.0))
            target_vx = (dx / dist) * max_speed
            target_vy = (dy / dist) * max_speed

            self.vx += (target_vx - self.vx) * 0.08
            self.vy += (target_vy - self.vy) * 0.08
        else:
            self.vx *= 0.88
            self.vy *= 0.88

        self.x += self.vx
        self.y += self.vy

        # --- BORDER COLLISION & SQUISH PHYSICS ---
        target_scale_x = 1.0
        target_scale_y = 1.0

        # Horizontal Wall Collision (Left / Right)
        if self.x - self.radius < 0:
            penetration = (0 - (self.x - self.radius))
            self.x = self.radius
            self.vx = 0
            self.slide_vx = 0
            squish = max(0.4, 1.0 - (penetration + abs(self.vx) + abs(self.slide_vx)) / (self.radius * 0.8))
            target_scale_x = squish
            target_scale_y = 1.0 / math.sqrt(squish)  # Preserve area volume
        elif self.x + self.radius > WORLD_WIDTH:
            penetration = ((self.x + self.radius) - WORLD_WIDTH)
            self.x = WORLD_WIDTH - self.radius
            self.vx = 0
            self.slide_vx = 0
            squish = max(0.4, 1.0 - (penetration + abs(self.vx) + abs(self.slide_vx)) / (self.radius * 0.8))
            target_scale_x = squish
            target_scale_y = 1.0 / math.sqrt(squish)

        # Vertical Wall Collision (Top / Bottom)
        if self.y - self.radius < 0:
            penetration = (0 - (self.y - self.radius))
            self.y = self.radius
            self.vy = 0
            self.slide_vy = 0
            squish = max(0.4, 1.0 - (penetration + abs(self.vy) + abs(self.slide_vy)) / (self.radius * 0.8))
            target_scale_y = squish
            target_scale_x = 1.0 / math.sqrt(squish)
        elif self.y + self.radius > WORLD_HEIGHT:
            penetration = ((self.y + self.radius) - WORLD_HEIGHT)
            self.y = WORLD_HEIGHT - self.radius
            self.vy = 0
            self.slide_vy = 0
            squish = max(0.4, 1.0 - (penetration + abs(self.vy) + abs(self.slide_vy)) / (self.radius * 0.8))
            target_scale_y = squish
            target_scale_x = 1.0 / math.sqrt(squish)

        # Smooth spring-back elasticity
        self.scale_x += (target_scale_x - self.scale_x) * 0.15
        self.scale_y += (target_scale_y - self.scale_y) * 0.15

    def draw(self, surface, camera_x, camera_y, zoom, color):
        screen_x = (self.x - camera_x) * zoom
        screen_y = (self.y - camera_y) * zoom

        rx = max(2, int(self.radius * self.scale_x * zoom))
        ry = max(2, int(self.radius * self.scale_y * zoom))

        # Render squished ellipse bounding box
        ellipse_rect = pygame.Rect(
            int(screen_x - rx),
            int(screen_y - ry),
            int(rx * 2),
            int(ry * 2)
        )
        pygame.draw.ellipse(surface, color, ellipse_rect)


def run_agario(screen, clock):
    sw, sh = screen.get_size()
    font = pygame.font.SysFont("Impact", 22)

    player_nodes = [PlayerCellNode(WORLD_WIDTH // 2, WORLD_HEIGHT // 2, 22)]
    player_color = (0, 200, 255)

    foods = [Food() for _ in range(320)]
    ai_cells = [AICell() for _ in range(16)]

    # Smooth Camera Variables
    cam_x = float(WORLD_WIDTH // 2 - sw // 2)
    cam_y = float(WORLD_HEIGHT // 2 - sh // 2)
    curr_zoom = 1.0

    game_over = False

    while True:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()

        # Dynamic Camera Center & Smooth POV Zoom
        if len(player_nodes) > 0:
            avg_x = sum(node.x for node in player_nodes) / len(player_nodes)
            avg_y = sum(node.y for node in player_nodes) / len(player_nodes)
            max_r = max(node.radius for node in player_nodes)

            target_zoom = max(0.28, min(1.0, 38.0 / (max_r + 15)))
        else:
            avg_x, avg_y, target_zoom = WORLD_WIDTH // 2, WORLD_HEIGHT // 2, 1.0

        curr_zoom += (target_zoom - curr_zoom) * 0.05
        target_cam_x = avg_x - (sw / (2 * curr_zoom))
        target_cam_y = avg_y - (sh / (2 * curr_zoom))

        cam_x += (target_cam_x - cam_x) * 0.1
        cam_y += (target_cam_y - cam_y) * 0.1

        mouse_world_x = cam_x + (mouse_pos[0] / curr_zoom)
        mouse_world_y = cam_y + (mouse_pos[1] / curr_zoom)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"
                if event.key == pygame.K_r and game_over:
                    return run_agario(screen, clock)

                # SPACEBAR SPLIT ACTION
                if event.key == pygame.K_SPACE and not game_over and len(player_nodes) < 8:
                    new_nodes = []
                    for node in player_nodes:
                        child = node.split(mouse_world_x, mouse_world_y)
                        if child:
                            new_nodes.append(child)
                    player_nodes.extend(new_nodes)

        if not game_over:
            # Update all player nodes
            for node in player_nodes:
                node.update(mouse_world_x, mouse_world_y)

            # Cell collisions and magnetic pull back (merging)
            for i in range(len(player_nodes)):
                for j in range(i + 1, len(player_nodes)):
                    n1 = player_nodes[i]
                    n2 = player_nodes[j]
                    dist = math.hypot(n1.x - n2.x, n1.y - n2.y)
                    min_dist = n1.radius + n2.radius

                    # 1. Comeback / Merge behavior (Timer expired)
                    if n1.merge_timer == 0 and n2.merge_timer == 0:
                        if dist > 0:
                            pull_speed = 1.2
                            pull_x = ((n2.x - n1.x) / dist) * pull_speed
                            pull_y = ((n2.y - n1.y) / dist) * pull_speed
                            n1.x += pull_x
                            n1.y += pull_y
                            n2.x -= pull_x
                            n2.y -= pull_y

                        if dist < min_dist * 0.5:
                            n1.radius = math.sqrt(n1.radius**2 + n2.radius**2)
                            player_nodes.remove(n2)
                            break

                    # 2. Separation collision while split
                    else:
                        if dist < min_dist and dist > 0:
                            overlap = min_dist - dist
                            push_x = ((n1.x - n2.x) / dist) * overlap * 0.25
                            push_y = ((n1.y - n2.y) / dist) * overlap * 0.25
                            n1.x += push_x
                            n1.y += push_y
                            n2.x -= push_x
                            n2.y -= push_y

            # Update Smart AI cells
            for ai in ai_cells:
                ai.move(player_nodes, ai_cells, foods)

            # AI vs AI collisions (larger AI eats smaller AI)
            for i in range(len(ai_cells)):
                for j in range(len(ai_cells) - 1, i, -1):
                    ai1 = ai_cells[i]
                    ai2 = ai_cells[j]
                    dist = math.hypot(ai1.x - ai2.x, ai1.y - ai2.y)
                    if dist < ai1.radius and ai1.radius > ai2.radius * 1.1:
                        ai1.radius = math.sqrt(ai1.radius**2 + ai2.radius**2)
                        ai_cells.remove(ai2)
                        ai_cells.append(AICell())
                    elif dist < ai2.radius and ai2.radius > ai1.radius * 1.1:
                        ai2.radius = math.sqrt(ai1.radius**2 + ai2.radius**2)
                        ai_cells.remove(ai1)
                        ai_cells.append(AICell())
                        break

            # Eat Food
            for node in player_nodes:
                for food in foods[:]:
                    dist = math.hypot(node.x - food.x, node.y - food.y)
                    if dist < node.radius + food.radius * 0.5:
                        foods.remove(food)
                        node.radius += 0.3
                        foods.append(Food())

            # AI eat food
            for ai in ai_cells:
                for food in foods[:]:
                    dist = math.hypot(ai.x - food.x, ai.y - food.y)
                    if dist < ai.radius:
                        foods.remove(food)
                        ai.radius += 0.25
                        foods.append(Food())

            # Player nodes vs AI collisions
            for node in player_nodes[:]:
                for ai in ai_cells[:]:
                    dist = math.hypot(node.x - ai.x, node.y - ai.y)
                    if dist < node.radius and node.radius > ai.radius * 1.1:
                        node.radius = math.sqrt(node.radius**2 + ai.radius**2)
                        ai_cells.remove(ai)
                        ai_cells.append(AICell())
                    elif dist < ai.radius and ai.radius > node.radius * 1.1:
                        if node in player_nodes:
                            player_nodes.remove(node)
                        if len(player_nodes) == 0:
                            game_over = True

        # Render View
        screen.fill((245, 245, 245))

        # 1. Grid Background
        grid_size = int(50 * curr_zoom)
        if grid_size > 5:
            start_x = int((-cam_x * curr_zoom) % grid_size)
            start_y = int((-cam_y * curr_zoom) % grid_size)
            for x in range(start_x, sw, grid_size):
                pygame.draw.line(screen, (225, 225, 225), (x, 0), (x, sh))
            for y in range(start_y, sh, grid_size):
                pygame.draw.line(screen, (225, 225, 225), (0, y), (sw, y))

        # 2. Red Map Outer Boundary Box
        map_rect = pygame.Rect(
            int((0 - cam_x) * curr_zoom),
            int((0 - cam_y) * curr_zoom),
            int(WORLD_WIDTH * curr_zoom),
            int(WORLD_HEIGHT * curr_zoom)
        )
        pygame.draw.rect(screen, (230, 60, 60), map_rect, width=max(3, int(6 * curr_zoom)))

        # 3. Draw Foods
        for food in foods:
            food.draw(screen, cam_x, cam_y, curr_zoom)

        # 4. Draw AI Cells
        for ai in ai_cells:
            ai.draw(screen, cam_x, cam_y, curr_zoom)

        # 5. Draw Player Nodes
        if not game_over:
            for node in player_nodes:
                node.draw(screen, cam_x, cam_y, curr_zoom, player_color)

        # UI Overlay
        total_score = int(sum(n.radius for n in player_nodes) * 10)
        score_txt = font.render(f"Score: {total_score} | Cells: {len(player_nodes)} | Press SPACE to Split", True, (40, 40, 40))
        screen.blit(score_txt, (15, 15))

        if game_over:
            over_txt = font.render("EATEN! Press R to Restart | ESC for Menu", True, (220, 40, 40))
            screen.blit(over_txt, (sw // 2 - over_txt.get_width() // 2, sh // 2))

        pygame.display.flip()