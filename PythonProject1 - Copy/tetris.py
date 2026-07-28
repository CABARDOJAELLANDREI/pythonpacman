import pygame
import random
from settings import *

# Tetromino shapes defined in 4x4 matrix representations
SHAPES = [
    [[1, 1, 1, 1]],                              # I
    [[1, 1], [1, 1]],                            # O
    [[0, 1, 0], [1, 1, 1]],                      # T
    [[1, 0, 0], [1, 1, 1]],                      # L
    [[0, 0, 1], [1, 1, 1]],                      # J
    [[0, 1, 1], [1, 1, 0]],                      # S
    [[1, 1, 0], [0, 1, 1]]                       # Z
]

COLORS = [
    (0, 240, 240), (240, 240, 0), (160, 0, 240),
    (240, 160, 0), (0, 0, 240), (0, 240, 0), (240, 0, 0)
]

class Piece:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.shape_idx = random.randint(0, len(SHAPES) - 1)
        self.shape = SHAPES[self.shape_idx]
        self.color = COLORS[self.shape_idx]

    def rotate(self):
        # Rotate matrix 90 degrees clockwise
        self.shape = [list(row) for row in zip(*self.shape[::-1])]

def valid_space(piece, grid, grid_cols, grid_rows):
    for r, row in enumerate(piece.shape):
        for c, val in enumerate(row):
            if val:
                gx = piece.x + c
                gy = piece.y + r
                if gx < 0 or gx >= grid_cols or gy >= grid_rows:
                    return False
                if gy >= 0 and grid[gy][gx] != BLACK:
                    return False
    return True

def run_tetris(screen, clock):
    grid_cols, grid_rows = 10, 18
    block_size = 24
    offset_x = (WIDTH - grid_cols * block_size) // 2
    offset_y = (HEIGHT - grid_rows * block_size) // 2 - 10

    grid = [[BLACK for _ in range(grid_cols)] for _ in range(grid_rows)]

    current_piece = Piece(3, 0)
    score = 0
    game_over = False

    fall_time = 0
    fall_speed = 400  # Milliseconds per drop step

    font = pygame.font.SysFont("Arial", 20, bold=True)
    big_font = pygame.font.SysFont("Arial", 36, bold=True)

    while True:
        delta_time = clock.tick(FPS)
        fall_time += delta_time

        # ---------------- INPUT HANDLING ----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MENU"
                if event.key == pygame.K_r and game_over:
                    return run_tetris(screen, clock)

                if not game_over:
                    if event.key == pygame.K_LEFT:
                        current_piece.x -= 1
                        if not valid_space(current_piece, grid, grid_cols, grid_rows):
                            current_piece.x += 1

                    elif event.key == pygame.K_RIGHT:
                        current_piece.x += 1
                        if not valid_space(current_piece, grid, grid_cols, grid_rows):
                            current_piece.x -= 1

                    elif event.key == pygame.K_UP:
                        old_shape = current_piece.shape
                        current_piece.rotate()
                        if not valid_space(current_piece, grid, grid_cols, grid_rows):
                            current_piece.shape = old_shape

                    elif event.key == pygame.K_DOWN:
                        current_piece.y += 1
                        if not valid_space(current_piece, grid, grid_cols, grid_rows):
                            current_piece.y -= 1

        # ---------------- AUTOMATIC GRAVITY DROP ----------------
        if not game_over and fall_time > fall_speed:
            fall_time = 0
            current_piece.y += 1

            if not valid_space(current_piece, grid, grid_cols, grid_rows):
                current_piece.y -= 1
                # Lock piece into grid
                for r, row in enumerate(current_piece.shape):
                    for c, val in enumerate(row):
                        if val:
                            gy = current_piece.y + r
                            gx = current_piece.x + c
                            if gy >= 0:
                                grid[gy][gx] = current_piece.color

                # Check and clear full rows
                cleared_rows = 0
                for r in range(grid_rows - 1, -1, -1):
                    if BLACK not in grid[r]:
                        cleared_rows += 1
                        del grid[r]
                        grid.insert(0, [BLACK for _ in range(grid_cols)])

                if cleared_rows > 0:
                    score += cleared_rows * 100

                # Spawn new piece
                current_piece = Piece(3, 0)
                if not valid_space(current_piece, grid, grid_cols, grid_rows):
                    game_over = True

        # ---------------- DRAWING ----------------
        screen.fill((15, 15, 25))

        # Draw Grid Board Outline
        pygame.draw.rect(
            screen, (100, 100, 150),
            (offset_x - 3, offset_y - 3, grid_cols * block_size + 6, grid_rows * block_size + 6), 3
        )

        # Draw Placed Grid Blocks
        for r in range(grid_rows):
            for c in range(grid_cols):
                px = offset_x + c * block_size
                py = offset_y + r * block_size
                pygame.draw.rect(screen, grid[r][c], (px, py, block_size - 1, block_size - 1))

        # Draw Active Piece
        if not game_over:
            for r, row in enumerate(current_piece.shape):
                for c, val in enumerate(row):
                    if val:
                        px = offset_x + (current_piece.x + c) * block_size
                        py = offset_y + (current_piece.y + r) * block_size
                        if py >= offset_y:
                            pygame.draw.rect(screen, current_piece.color, (px, py, block_size - 1, block_size - 1))

        # HUD
        score_text = font.render(f"SCORE: {score}", True, WHITE)
        esc_text = font.render("ESC: Menu | UP: Rotate", True, (180, 180, 180))

        screen.blit(score_text, (20, 20))
        screen.blit(esc_text, (WIDTH - 220, 20))

        if game_over:
            over_text = big_font.render("GAME OVER", True, (255, 50, 50))
            restart_text = font.render("Press R to Restart | ESC for Menu", True, WHITE)
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 30))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))

        pygame.display.flip()