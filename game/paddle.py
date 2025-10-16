import pygame

class Paddle:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = 7

    def move(self, dy, screen_height):
        self.y += dy
        self.y = max(0, min(self.y, screen_height - self.height))

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def auto_track(self, ball, screen_height):
        # Track the ball's vertical position using its rect
        if ball.rect.centery < self.y + self.height / 2:
            self.move(-self.speed, screen_height)
        elif ball.rect.centery > self.y + self.height / 2:
            self.move(self.speed, screen_height)
