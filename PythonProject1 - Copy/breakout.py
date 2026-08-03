import pygame

def run_breakout(screen, clock):
    sw, sh = screen.get_size()

    paddle_w, paddle_h = 100, 15
    paddle_x = (sw - paddle_w) // 2
    paddle_y = sh - 40
    paddle_speed = 8

    ball_r = 8
    ball_x, ball_y = sw // 2, sh // 2
    ball_dx, ball_dy = 5, -5

    # Bricks grid
    cols, rows = 10, 5
    brick_w = (sw - 60) // cols
    brick_h = 22
    bricks = []
    colors = [(255, 50, 50), (255, 150, 0), (255, 220, 0), (50, 220, 50), (50, 150, 255)]

    for r in range(rows):
        for c in range(cols):
            rect = pygame.Rect(30 + c * brick_w, 60 + r * (brick_h + 4), brick_w - 4, brick_h)
            bricks.append({'rect': rect, 'color': colors[r % len(colors)]})

    score = 0
    font = pygame.font.SysFont("Impact", 22)
    game_over = False

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "QUIT"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "MAIN_MENU"

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and paddle_x > 0:
            paddle_x -= paddle_speed
        if keys[pygame.K_RIGHT] and paddle_x < sw - paddle_w:
            paddle_x += paddle_speed

        if not game_over:
            ball_x += ball_dx
            ball_y += ball_dy

            # Wall Collisions
            if ball_x - ball_r <= 0 or ball_x + ball_r >= sw:
                ball_dx *= -1
            if ball_y - ball_r <= 0:
                ball_dy *= -1

            # Bottom Loss
            if ball_y + ball_r >= sh:
                game_over = True

            # Paddle Collision
            paddle_rect = pygame.Rect(paddle_x, paddle_y, paddle_w, paddle_h)
            ball_rect = pygame.Rect(ball_x - ball_r, ball_y - ball_r, ball_r * 2, ball_r * 2)

            if ball_rect.colliderect(paddle_rect) and ball_dy > 0:
                ball_dy *= -1

            # Brick Collisions
            for b in bricks[:]:
                if ball_rect.colliderect(b['rect']):
                    bricks.remove(b)
                    ball_dy *= -1
                    score += 10
                    break

        screen.fill((20, 20, 30))

        # Render Bricks
        for b in bricks:
            pygame.draw.rect(screen, b['color'], b['rect'], border_radius=3)

        # Render Paddle & Ball
        pygame.draw.rect(screen, (200, 200, 200), (paddle_x, paddle_y, paddle_w, paddle_h), border_radius=4)
        pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(ball_y)), ball_r)

        # Render Score
        txt = font.render(f"Score: {score} | Left/Right Arrows to Move, ESC for Menu", True, (255, 255, 255))
        screen.blit(txt, (15, 10))

        if game_over or len(bricks) == 0:
            msg = "YOU WIN!" if len(bricks) == 0 else "GAME OVER"
            over_txt = font.render(f"{msg} - Press ESC to Return to Menu", True, (255, 255, 255))
            screen.blit(over_txt, (sw // 2 - over_txt.get_width() // 2, sh // 2))

        pygame.display.flip()