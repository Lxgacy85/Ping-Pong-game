# game/ball.py
import pygame
import math

class Ball:
    def __init__(self, x, y, w=12, h=12, speed=7):
        self.width = w
        self.height = h
        self.rect = pygame.Rect(x, y, w, h)
        # velocity signs: move right initially
        self.velocity_x = speed
        self.velocity_y = speed // 2
        self.speed = speed

    def reset(self, x, y, speed=None):
        if speed:
            self.speed = speed
        self.rect.x = x
        self.rect.y = y
        self.velocity_x = self.speed if (pygame.time.get_ticks() % 2 == 0) else -self.speed
        self.velocity_y = self.speed // 2

    def update(self, paddles, screen_rect, on_paddle_hit=None, on_wall_hit=None):
        """
        paddles: iterable of paddle objects (each must have .rect)
        screen_rect: pygame.Rect representing screen bounds
        callbacks: on_paddle_hit(), on_wall_hit() optional callbacks for sounds/events
        """

        # compute next rect
        next_rect = self.rect.move(self.velocity_x, self.velocity_y)

        # --- wall collision (top/bottom) ---
        if next_rect.top < screen_rect.top:
            # bounce from top
            self.velocity_y = abs(self.velocity_y)
            if on_wall_hit: on_wall_hit()
            # clamp
            next_rect.top = screen_rect.top
        elif next_rect.bottom > screen_rect.bottom:
            # bounce from bottom
            self.velocity_y = -abs(self.velocity_y)
            if on_wall_hit: on_wall_hit()
            next_rect.bottom = screen_rect.bottom

        # --- paddle collision (swept test) ---
        for paddle in paddles:
            if next_rect.colliderect(paddle.rect):
                # determine side: if moving right and collided with left side of paddle:
                if self.velocity_x > 0:
                    # attach ball just left of paddle
                    next_rect.right = paddle.rect.left - 1
                else:
                    # attach ball just right of paddle
                    next_rect.left = paddle.rect.right + 1

                # reverse x-velocity
                self.velocity_x = -self.velocity_x

                # optional: tweak y-velocity based on where we hit the paddle (makes play interesting)
                # normalized hit position (-1..1)
                paddle_center = paddle.rect.centery
                offset = (next_rect.centery - paddle_center) / (paddle.rect.height / 2)
                max_angle = math.radians(60)
                angle = offset * max_angle
                speed = math.hypot(self.velocity_x, self.velocity_y)
                # new velocity components preserving speed
                self.velocity_x = math.copysign(abs(speed * math.cos(angle)), self.velocity_x)
                self.velocity_y = speed * math.sin(angle)

                if on_paddle_hit: on_paddle_hit()
                break

        # finally apply the movement
        self.rect = next_rect
