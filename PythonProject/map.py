import pygame
import os
from constants import WHITE, BORDER_THICKNESS
from collision_mask import CollisionMask

class Map:
    def __init__(self, width, height):
        self.update_size(width, height)
        map_path = os.path.join("assets", "images", "ERAM_Map_V2.png")
        self.collision_mask = CollisionMask(map_path)
        self.background = pygame.image.load(map_path).convert()

    def update_size(self, window_width, window_height):
        self.width = window_width
        self.height = window_height
        self.frame_width = 10000  # Breite deiner Map
        self.frame_height = 2760  # Höhe deiner Map
        self.frame_left = 0  # Map beginnt bei (0,0) im Bild!
        self.frame_top = 0

    def draw(self, screen, camera=None):
        # Map-Grafik zuerst zeichnen
        if camera is not None:
            screen.blit(self.background, (-camera.x, -camera.y))
        else:
            screen.blit(self.background, (self.frame_left, self.frame_top))
        # Kein weißer Rahmen mehr!

    def is_walkable(self, rect):
        mx = rect.centerx - self.frame_left
        my = rect.centery - self.frame_top
        walkable, slow_tile = self.collision_mask.is_walkable(mx, my)
        return (walkable, slow_tile)

    def is_within_bounds(self, x, y):
        return (self.frame_left <= x < self.frame_left + self.frame_width and
                self.frame_top <= y < self.frame_top + self.frame_height)


