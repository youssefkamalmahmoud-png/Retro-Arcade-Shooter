
"""
Retro Arcade Shooter - Single-file Python game (app.py)

Requirements:
    pip install pygame

Controls:
    Left / Right arrows or A / D - move
    Space - shoot
    Esc or close window - quit

Description:
    - Simple retro-style top-down shooter.
    - Player moves horizontally at the bottom and shoots incoming enemies.
    - Rect-based graphics (no external assets).
    - Score, lives, and increasing difficulty.
    - Press R to restart after game over.
"""

import pygame
import random
import sys

# --- Configuration ---
WIDTH, HEIGHT = 640, 480
FPS = 60

PLAYER_WIDTH, PLAYER_HEIGHT = 48, 12
PLAYER_SPEED = 5
BULLET_WIDTH, BULLET_HEIGHT = 4, 10
BULLET_SPEED = -8
ENEMY_WIDTH, ENEMY_HEIGHT = 32, 16
ENEMY_SPEED_START = 1.0
ENEMY_DROP = 20
SPAWN_INTERVAL_START = 900  # milliseconds
LIVES = 3

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# Retro palette (simple)
PALETTE = [
    (0, 0, 0),
    (255, 255, 255),
    (100, 200, 255),  # cyan
    (255, 180, 180),  # pink
    (180, 255, 180),  # green
    (255, 220, 100),  # yellow
]

# --- Entities ---


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((PLAYER_WIDTH, PLAYER_HEIGHT))
        self.image.fill(PALETTE[3])
        pygame.draw.rect(self.image, PALETTE[2], (4, 0, PLAYER_WIDTH - 8, PLAYER_HEIGHT))
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 10))
        self.speed = PLAYER_SPEED
        self.cooldown = 250  # ms
        self.last_shot = 0

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        # keep inside screen
        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))

    def can_shoot(self, now):
        return now - self.last_shot >= self.cooldown

    def shot(self, now):
        self.last_shot = now
        b = Bullet(self.rect.centerx, self.rect.top)
        return b


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((BULLET_WIDTH, BULLET_HEIGHT))
        self.image.fill(PALETTE[1])
        self.rect = self.image.get_rect(center=(x, y))
        self.vy = BULLET_SPEED

    def update(self):
        self.rect.y += self.vy
        if self.rect.bottom < 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, speed):
        super().__init__()
        self.image = pygame.Surface((ENEMY_WIDTH, ENEMY_HEIGHT))
        self.image.fill(PALETTE[4])
        pygame.draw.rect(self.image, PALETTE[5], (2, 2, ENEMY_WIDTH - 4, ENEMY_HEIGHT - 4))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vx = speed

    def update(self):
        self.rect.x += self.vx
        # bounce horizontally
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.vx = -self.vx
            self.rect.y += ENEMY_DROP


# --- Utility functions ---


def draw_text(surface, text, size, x, y, center=False):
    font = pygame.font.Font(None, size)
    surf = font.render(text, True, WHITE)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(surf, rect)


# --- Game loop ---


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Retro Arcade Shooter - app.py")
    clock = pygame.time.Clock()

    score = 0
    lives = LIVES
    running = True
    game_over = False

    # Groups
    all_sprites = pygame.sprite.Group()
    bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    player = Player()
    all_sprites.add(player)

    enemy_speed = ENEMY_SPEED_START
    spawn_interval = SPAWN_INTERVAL_START
    last_spawn = pygame.time.get_ticks()

    def spawn_wave(count=6):
        padding = 20
        gap = max(10, (WIDTH - padding * 2 - ENEMY_WIDTH) // max(1, count - 1))
        for i in range(count):
            x = padding + i * gap
            y = 40 + random.randint(-10, 30)
            enemy = Enemy(x, y, enemy_speed * random.choice([1, -1]))
            enemies.add(enemy)
            all_sprites.add(enemy)

    # initial wave
    spawn_wave(6)

    while running:
        now = pygame.time.get_ticks()
        dt = clock.tick(FPS)

        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r and game_over:
                    # restart
                    score = 0
                    lives = LIVES
                    game_over = False
                    for s in all_sprites:
                        s.kill()
                    all_sprites.empty()
                    bullets.empty()
                    enemies.empty()
                    player = Player()
                    all_sprites.add(player)
                    enemy_speed = ENEMY_SPEED_START
                    spawn_interval = SPAWN_INTERVAL_START
                    last_spawn = pygame.time.get_ticks()
                    spawn_wave(6)

        keys = pygame.key.get_pressed()
        if not game_over:
            player.update(keys)

            # shooting
            if keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]:
                if player.can_shoot(now):
                    b = player.shot(now)
                    all_sprites.add(b)
                    bullets.add(b)

            # spawn enemies periodically, but also add difficulty
            if now - last_spawn > spawn_interval:
                # small random count and speed increase
                cnt = random.randint(1, 3)
                for _ in range(cnt):
                    x = random.randint(0, WIDTH - ENEMY_WIDTH)
                    y = random.randint(-80, -ENEMY_HEIGHT)
                    enemy = Enemy(x, y, enemy_speed * random.choice([1, -1]))
                    enemies.add(enemy)
                    all_sprites.add(enemy)
                last_spawn = now
                # slowly increase difficulty
                enemy_speed += 0.05
                spawn_interval = max(300, spawn_interval - 15)

            # update sprites
            bullets.update()
            enemies.update()
            # collisions: bullet hits enemy
            hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
            if hits:
                for _ in hits:
                    score += 10

            # enemies hit player (if any enemy reaches bottom or collides)
            for e in enemies:
                if e.rect.colliderect(player.rect) or e.rect.bottom >= HEIGHT:
                    e.kill()
                    lives -= 1
                    if lives <= 0:
                        game_over = True

            # keep enemies reasonable
            if len(enemies) == 0:
                # spawn a stronger wave
                spawn_wave(min(10, 6 + int(enemy_speed)))

        # --- Draw ---
        screen.fill(BLACK)
        all_sprites.draw(screen)
        # HUD
        draw_text(screen, f"Score: {score}", 24, 8, 8)
        draw_text(screen, f"Lives: {lives}", 24, WIDTH - 120, 8)
        if game_over:
            draw_text(screen, "GAME OVER", 64, WIDTH // 2, HEIGHT // 2 - 40, center=True)
            draw_text(screen, f"Final Score: {score}", 36, WIDTH // 2, HEIGHT // 2 + 20, center=True)
            draw_text(screen, "Press R to restart or Esc to quit", 20, WIDTH // 2, HEIGHT // 2 + 60, center=True)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
