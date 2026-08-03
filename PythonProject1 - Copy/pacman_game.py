import pygame
import math
import random

# Grid and Screen Dimensions
TILE_SIZE = 24
ROWS = 21
COLS = 19
WIDTH = COLS * TILE_SIZE  # 456
HEIGHT = ROWS * TILE_SIZE + 50  # 554
FPS = 60

# Colors
BLACK = (0, 0, 0)
BLUE = (33, 33, 222)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
PINK = (252, 181, 255)
CYAN = (0, 255, 255)

# Maze Map
maze = [
    "###################",
    "#........#........#",
    "#.##.###.#.###.##.#",
    "#O##.###.#.###.##O#",
    "#.##.###.#.###.##.#",
    "#.................#",
    "#.##.#.#####.#.##.#",
    "#.##.#.#####.#.##.#",
    "#....#...#...#....#",
    "####.### # ###.####",
    "   #.#       #.#   ",
    "####.# ##-## #.####",
    "    .  #   #  .    ",
    "####.# ##### #.####",
    "   #.#       #.#   ",
    "####.# ##### #.####",
    "#........#........#",
    "#.##.###.#.###.##.#",
    "#O.#..... .....#.O#",
    "##.#.#.#####.#.#.##",
    "###################",
]


class Player:
    def __init__(self):
        # Spawns Pac-Man at Row 18, Column 9 (Open Corridor)
        self.start_col = 9
        self.start_row = 18
        self.x = self.start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = self.start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed = 2
        self.size = 20

        self.dx = 0
        self.dy = 0
        self.next_dx = 0
        self.next_dy = 0

        self.mouth_angle = 0
        self.mouth_speed = 4
        self.radius = 10

    def reset_position(self):
        self.x = self.start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = self.start_row * TILE_SIZE + TILE_SIZE // 2
        self.dx, self.dy = 0, 0
        self.next_dx, self.next_dy = 0, 0

    def get_grid_pos(self):
        return int(self.x) // TILE_SIZE, int(self.y) // TILE_SIZE

    def can_move(self, dx, dy):
        col, row = self.get_grid_pos()
        tc = col + dx
        tr = row + dy
        if tc < 0 or tc >= COLS: return True
        if 0 <= tr < ROWS and 0 <= tc < COLS:
            return maze[tr][tc] != "#"
        return False

    def move(self, walls=None):
        if self.x < 0:
            self.x = WIDTH
        elif self.x > WIDTH:
            self.x = 0

        col, row = self.get_grid_pos()
        center_x = col * TILE_SIZE + TILE_SIZE // 2
        center_y = row * TILE_SIZE + TILE_SIZE // 2

        at_center_x = abs(self.x - center_x) <= self.speed
        at_center_y = abs(self.y - center_y) <= self.speed

        if at_center_x and at_center_y:
            if self.next_dx != 0 or self.next_dy != 0:
                if self.can_move(self.next_dx, self.next_dy):
                    self.x = center_x
                    self.y = center_y
                    self.dx = self.next_dx
                    self.dy = self.next_dy

        if self.can_move(self.dx, self.dy):
            self.x += self.dx * self.speed
            self.y += self.dy * self.speed
        else:
            if at_center_x and at_center_y:
                self.x = center_x
                self.y = center_y
                self.dx = 0
                self.dy = 0

        if self.dx != 0 or self.dy != 0:
            self.mouth_angle += self.mouth_speed
            if self.mouth_angle >= 45 or self.mouth_angle <= 0:
                self.mouth_speed = -self.mouth_speed

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def draw(self, surface):
        facing = 0
        if self.dx > 0:
            facing = 0
        elif self.dx < 0:
            facing = 180
        elif self.dy < 0:
            facing = 90
        elif self.dy > 0:
            facing = 270

        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.radius)

        if self.mouth_angle > 0:
            start_rad = math.radians(facing + self.mouth_angle)
            end_rad = math.radians(facing + 360 - self.mouth_angle)
            p1 = (int(self.x), int(self.y))
            p2 = (int(self.x + self.radius * math.cos(start_rad)), int(self.y - self.radius * math.sin(start_rad)))
            p3 = (int(self.x + self.radius * math.cos(end_rad)), int(self.y - self.radius * math.sin(end_rad)))
            pygame.draw.polygon(surface, BLACK, [p1, p2, p3])


class Ghost:
    def __init__(self, x, y, color, speed=1):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.color = color
        self.speed = speed
        self.dx = 0
        self.dy = -1

    def reset_position(self):
        self.x = self.start_x
        self.y = self.start_y
        self.dx = 0
        self.dy = -1

    def move(self, walls=None):
        if self.x < 0:
            self.x = WIDTH
        elif self.x > WIDTH:
            self.x = 0

        col = int(self.x) // TILE_SIZE
        row = int(self.y) // TILE_SIZE
        center_x = col * TILE_SIZE + TILE_SIZE // 2
        center_y = row * TILE_SIZE + TILE_SIZE // 2

        at_center = abs(self.x - center_x) <= self.speed and abs(self.y - center_y) <= self.speed

        if at_center:
            self.x = center_x
            self.y = center_y

            valid_moves = []
            for m_dx, m_dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if m_dx == -self.dx and m_dy == -self.dy:
                    continue

                tc, tr = col + m_dx, row + m_dy
                if 0 <= tr < ROWS and 0 <= tc < COLS:
                    if maze[tr][tc] != "#":
                        valid_moves.append((m_dx, m_dy))

            if not valid_moves:
                valid_moves.append((-self.dx, -self.dy))

            if valid_moves:
                self.dx, self.dy = random.choice(valid_moves)

        self.x += self.dx * self.speed
        self.y += self.dy * self.speed

    def get_rect(self):
        return pygame.Rect(self.x - 10, self.y - 10, 20, 20)

    def draw(self, surface):
        gx, gy = int(self.x), int(self.y)
        pygame.draw.circle(surface, self.color, (gx, gy - 2), 10)
        pygame.draw.rect(surface, self.color, (gx - 10, gy - 2, 20, 10))
        pygame.draw.circle(surface, WHITE, (gx - 4, gy - 4), 3)
        pygame.draw.circle(surface, WHITE, (gx + 4, gy - 4), 3)
        pygame.draw.circle(surface, BLUE, (gx - 4 + int(self.dx), gy - 4 + int(self.dy)), 1.5)
        pygame.draw.circle(surface, BLUE, (gx + 4 + int(self.dx), gy - 4 + int(self.dy)), 1.5)


def create_pellets():
    pellet_list = []
    for row in range(ROWS):
        for col in range(COLS):
            if maze[row][col] == ".":
                pellet_list.append(
                    pygame.Rect(col * TILE_SIZE + TILE_SIZE // 2 - 3, row * TILE_SIZE + TILE_SIZE // 2 - 3, 6, 6))
    return pellet_list


def create_walls():
    wall_list = []
    for row in range(ROWS):
        for col in range(COLS):
            if maze[row][col] == "#":
                wall_list.append(pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    return wall_list


def reset_pacman(level):
    player = Player()
    ghosts = []

    c_offset = TILE_SIZE // 2

    if level == 1:
        # Red Ghost on open top path (Row 5, Col 9), Pink Ghost inside Ghost House (Row 10, Col 9)
        ghosts.append(Ghost(TILE_SIZE * 9 + c_offset, TILE_SIZE * 5 + c_offset, RED, speed=1.5))
        ghosts.append(Ghost(TILE_SIZE * 9 + c_offset, TILE_SIZE * 10 + c_offset, PINK, speed=1.5))
    elif level == 2:
        ghosts.append(Ghost(TILE_SIZE * 9 + c_offset, TILE_SIZE * 5 + c_offset, RED, speed=1.8))
        ghosts.append(Ghost(TILE_SIZE * 8 + c_offset, TILE_SIZE * 10 + c_offset, PINK, speed=1.8))
        ghosts.append(Ghost(TILE_SIZE * 10 + c_offset, TILE_SIZE * 10 + c_offset, CYAN, speed=1.8))
    elif level == 3:
        ghosts.append(Ghost(TILE_SIZE * 9 + c_offset, TILE_SIZE * 5 + c_offset, RED, speed=2.0))
        ghosts.append(Ghost(TILE_SIZE * 8 + c_offset, TILE_SIZE * 10 + c_offset, PINK, speed=2.0))
        ghosts.append(Ghost(TILE_SIZE * 10 + c_offset, TILE_SIZE * 10 + c_offset, CYAN, speed=2.0))

    return player, ghosts, create_pellets()


def run_pacman_game(level):
    import main

    main.stop_menu_music()
    if main.start_sound: main.start_sound.play()

    walls = create_walls()
    player, ghosts, pellets = reset_pacman(level)

    score = 0
    lives = 3
    winner = False
    game_over = False

    while True:
        main.clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: return "PACMAN_MENU"
                if event.key == pygame.K_r and (winner or game_over):
                    player, ghosts, pellets = reset_pacman(level)
                    score, lives = 0, 3
                    winner, game_over = False, False

                if not winner and not game_over:
                    if event.key == pygame.K_LEFT:
                        player.next_dx, player.next_dy = -1, 0
                    elif event.key == pygame.K_RIGHT:
                        player.next_dx, player.next_dy = 1, 0
                    elif event.key == pygame.K_UP:
                        player.next_dx, player.next_dy = 0, -1
                    elif event.key == pygame.K_DOWN:
                        player.next_dx, player.next_dy = 0, 1

        if not winner and not game_over:
            player.move(walls)
            for ghost in ghosts: ghost.move(walls)
            player_rect = player.get_rect()

            for pellet in pellets[:]:
                if player_rect.colliderect(pellet):
                    pellets.remove(pellet)
                    score += 10
                    if main.coin_sound: main.coin_sound.play()

            if len(pellets) == 0:
                winner = True
                if main.victory_sound: main.victory_sound.play()

            hit_ghost = any(player_rect.colliderect(g.get_rect()) for g in ghosts)
            if hit_ghost:
                lives -= 1
                if lives <= 0:
                    game_over = True
                    if main.game_over_sound: main.game_over_sound.play()
                else:
                    player, ghosts, _ = reset_pacman(level)

        main.screen.fill(BLACK)
        for wall in walls: pygame.draw.rect(main.screen, BLUE, wall, border_radius=3)
        for pellet in pellets: pygame.draw.circle(main.screen, WHITE, pellet.center, 3)

        player.draw(main.screen)
        for ghost in ghosts: ghost.draw(main.screen)

        pygame.draw.rect(main.screen, (40, 40, 40), (0, HEIGHT - 50, WIDTH, 50))
        main.screen.blit(main.font.render(f"Score: {score}", True, WHITE), (10, HEIGHT - 35))
        main.screen.blit(main.font.render(f"Lvl: {level}", True, YELLOW), (WIDTH // 2 - 25, HEIGHT - 35))
        main.screen.blit(main.font.render(f"Lives: {lives}", True, WHITE), (WIDTH - 100, HEIGHT - 35))

        if winner:
            wt = main.big_font.render("WINNER!", True, YELLOW)
            main.screen.blit(wt, (WIDTH // 2 - wt.get_width() // 2, HEIGHT // 2 - 40))
        if game_over:
            got = main.big_font.render("GAME OVER", True, RED)
            main.screen.blit(got, (WIDTH // 2 - got.get_width() // 2, HEIGHT // 2 - 40))

        pygame.display.flip()


def pacman_menu():
    import main

    selected_level = 0
    options = [
        ("LEVEL 1 (2 GHOSTS)", (255, 220, 80)),
        ("LEVEL 2 (3 GHOSTS)", (70, 220, 245)),
        ("LEVEL 3 (3 FAST GHOSTS)", (255, 80, 80)),
        ("BACK TO MAIN MENU", (130, 130, 130))
    ]
    btn_w, btn_h = 360, 48
    start_y = 120

    while True:
        main.clock.tick(FPS)
        main.play_menu_music()
        mouse_pos = pygame.mouse.get_pos()

        for idx in range(len(options)):
            rect = pygame.Rect(WIDTH // 2 - btn_w // 2, start_y + idx * 60, btn_w, btn_h)
            if rect.collidepoint(mouse_pos): selected_level = idx

        for event in pygame.event.get():
            if event.type == pygame.QUIT: return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected_level = (selected_level - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected_level = (selected_level + 1) % len(options)
                elif event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"
                elif event.key == pygame.K_RETURN:
                    if selected_level == 3: return "MAIN_MENU"
                    res = run_pacman_game(selected_level + 1)
                    if res == "QUIT": return "QUIT"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if selected_level == 3: return "MAIN_MENU"
                res = run_pacman_game(selected_level + 1)
                if res == "QUIT": return "QUIT"

        main.screen.fill((30, 30, 30))
        main.menu_anim.update_and_draw(main.screen)

        title_text = main.big_font.render("PACMAN LEVEL SELECT", True, (70, 220, 245))
        main.screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 40))

        for idx, (text, color) in enumerate(options):
            rect = pygame.Rect(WIDTH // 2 - btn_w // 2, start_y + idx * 60, btn_w, btn_h)
            pygame.draw.rect(main.screen, color, rect, border_radius=8)
            if idx == selected_level: pygame.draw.rect(main.screen, WHITE, rect, width=4, border_radius=8)
            txt_surf = main.font.render(text, True, (0, 0, 0))
            main.screen.blit(txt_surf,
                             (rect.centerx - txt_surf.get_width() // 2, rect.centery - txt_surf.get_height() // 2))

        pygame.display.flip()