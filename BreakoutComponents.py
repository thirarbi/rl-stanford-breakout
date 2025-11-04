import gymnasium as gym
from gymnasium import spaces
import pygame
import math
import random
import numpy as np

import BreakoutParams as bp

class Block(pygame.sprite.Sprite):
    """
    This class represents the brick.
    It derives from the "Sprite" class in Pygame.
    """
    def __init__(self, color, x, y):
        super().__init__()
        self.image = pygame.Surface([bp.BLOCK_WIDTH, bp.BLOCK_HEIGHT])
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y


class Player(pygame.sprite.Sprite):
    """
    This class represents the Player's paddle.
    """
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([bp.PADDLE_WIDTH, bp.PADDLE_HEIGHT])
        self.image.fill(bp.WHITE)
        self.rect = self.image.get_rect()
        
        # Set initial position
        self.rect.x = (bp.SCREEN_WIDTH // 2) - (bp.PADDLE_WIDTH // 2)
        self.rect.y = bp.SCREEN_HEIGHT - (bp.PADDLE_HEIGHT * 2)

    def move_left(self, pixels):
        self.rect.x -= pixels
        if self.rect.x < 0:
            self.rect.x = 0
            
    def move_right(self, pixels):
        self.rect.x += pixels
        if self.rect.x > bp.SCREEN_WIDTH - bp.PADDLE_WIDTH:
            self.rect.x = bp.SCREEN_WIDTH - bp.PADDLE_WIDTH

class Ball(pygame.sprite.Sprite):
    """
    This class represents the Ball.
    """
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([bp.BALL_RADIUS * 2, bp.BALL_RADIUS * 2])
        self.image.fill(bp.BLACK)
        self.image.set_colorkey(bp.BLACK)
        pygame.draw.circle(self.image, bp.WHITE, (bp.BALL_RADIUS, bp.BALL_RADIUS), bp.BALL_RADIUS)
        
        self.rect = self.image.get_rect()
        
        # Set initial velocity (placeholder, will be set in env.reset)
        self.velocity = [0, 0]

    def update(self):
        """ Called each frame to update the ball's position """
        self.rect.x += self.velocity[0]
        self.rect.y += self.velocity[1]
        
    def bounce_wall(self):
        """ Handle bouncing off left/right/top walls """
        # Left wall
        if self.rect.x <= 0:
            self.rect.x = 0
            self.velocity[0] *= -1
        # Right wall
        if self.rect.x >= bp.SCREEN_WIDTH - (bp.BALL_RADIUS * 2):
            self.rect.x = bp.SCREEN_WIDTH - (bp.BALL_RADIUS * 2)
            self.velocity[0] *= -1
        # Top wall
        if self.rect.y <= 0:
            self.rect.y = 0
            self.velocity[1] *= -1
