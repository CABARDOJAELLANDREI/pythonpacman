import pygame
from settings import *

class Player:

    def __init__(self):

        self.x = TILE_SIZE + 6
        self.y = TILE_SIZE + 6

        self.size = TILE_SIZE - 12

        self.speed = 3

        self.dx = 0
        self.dy = 0

    def move(self, walls):

        next_rect = pygame.Rect(
            self.x + self.dx,
            self.y + self.dy,
            self.size,
            self.size
        )

        for wall in walls:
            if next_rect.colliderect(wall):
                return

        self.x += self.dx
        self.y += self.dy

    def draw(self, screen):

        pygame.draw.circle(
            screen,
            YELLOW,
            (
                self.x + self.size // 2,
                self.y + self.size // 2
            ),
            self.size // 2
        )