import pygame
import random
from settings import *

class Ghost:

    def __init__(self, x, y, color, speed=2):

        self.x = x
        self.y = y

        self.size = TILE_SIZE - 12
        self.speed = speed

        self.color = color

        self.dx = self.speed
        self.dy = 0

    def change_direction(self):

        directions = [
            (-self.speed, 0),   # Left
            (self.speed, 0),    # Right
            (0, -self.speed),   # Up
            (0, self.speed)     # Down
        ]

        random.shuffle(directions)

        self.dx = directions[0][0]
        self.dy = directions[0][1]

    def move(self, walls):

        next_rect = pygame.Rect(
            self.x + self.dx,
            self.y + self.dy,
            self.size,
            self.size
        )

        collision = False

        for wall in walls:
            if next_rect.colliderect(wall):
                collision = True
                break

        if collision:

            # Try different directions until one works
            directions = [
                (-self.speed, 0),
                (self.speed, 0),
                (0, -self.speed),
                (0, self.speed)
            ]

            random.shuffle(directions)

            for dx, dy in directions:

                test_rect = pygame.Rect(
                    self.x + dx,
                    self.y + dy,
                    self.size,
                    self.size
                )

                blocked = False

                for wall in walls:
                    if test_rect.colliderect(wall):
                        blocked = True
                        break

                if not blocked:
                    self.dx = dx
                    self.dy = dy
                    break

        else:

            self.x += self.dx
            self.y += self.dy

            # Occasionally change direction
            if random.randint(1, 120) == 1:
                self.change_direction()

    def draw(self, screen):

        pygame.draw.circle(
            screen,
            self.color,
            (
                self.x + self.size // 2,
                self.y + self.size // 2
            ),
            self.size // 2
        )

        # Eyes
        eye_radius = 2

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (self.x + self.size // 3, self.y + self.size // 3),
            eye_radius
        )

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (self.x + self.size * 2 // 3, self.y + self.size // 3),
            eye_radius
        )

    def get_rect(self):

        return pygame.Rect(
            self.x,
            self.y,
            self.size,
            self.size
        )