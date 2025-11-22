import pygame
import random
import sys
import math
import os

# -------------------- INIT --------------------
pygame.init()

# Window setup
WIDTH, HEIGHT = 800, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Quantum Conflict 🚀")

clock = pygame.time.Clock()

# -------------------- IMAGE LOADER (JPG/PNG Auto Support) --------------------
def load_image(path_without_extension):
    for ext in [".png", ".jpg", ".jpeg"]:
        full_path = path_without_extension + ext
        if os.path.exists(full_path):
            return pygame.image.load(full_path)
    print("❌ Image not found with any extension:", path_without_extension)
    sys.exit()

# -------------------- ASSETS --------------------
# Just write the path WITHOUT extension
BACKGROUND = load_image("C:/Users/lenov/Pictures/Saved Pictures/1065654")
BACKGROUND = pygame.transform.scale(BACKGROUND, (WIDTH, HEIGHT))

# -------------------- COLORS --------------------
BLACK = (0, 0, 0)
GREEN = (16, 185, 129)
YELLOW = (253, 224, 71)
RED = (239, 68, 68)
LIGHT_RED = (252, 165, 165)
BLUE = (56, 189, 248)
WHITE = (255, 255, 255)

# -------------------- FONTS --------------------
FONT = pygame.font.SysFont("arial", 24)
BIG_FONT = pygame.font.SysFont("arial", 48)

# -------------------- CONSTANTS --------------------
PLAYER_SIZE = 40
PLAYER_SPEED = 6

BULLET_SPEED = 9
FIRE_COOLDOWN = 250

ENEMY_SPEED = 2
ENEMY_SPAWN_RATE = 1200

# -------------------- CLASSES --------------------
class Player:
    def __init__(self):
        self.w = PLAYER_SIZE
        self.h = PLAYER_SIZE
        self.x = WIDTH // 2 - self.w // 2
        self.y = HEIGHT - self.h * 2
        self.health = 3

    def draw(self):
        pygame.draw.polygon(WIN, GREEN, [
            (self.x + self.w // 2, self.y),
            (self.x, self.y + self.h),
            (self.x + self.w, self.y + self.h),
        ])
        pygame.draw.rect(WIN, YELLOW, (self.x + self.w * 0.4, self.y + self.h, self.w * 0.2, 6))

    def move(self, keys):
        if (keys[pygame.K_a] or keys[pygame.K_LEFT]) and self.x > 0:
            self.x -= PLAYER_SPEED
        if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and self.x < WIDTH - self.w:
            self.x += PLAYER_SPEED

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    @property
    def hitbox(self):
        return (self.x + self.w // 2, self.y + self.h // 2, self.w // 2.4)


class Bullet:
    def __init__(self, x, y, speed, enemy=False):
        self.x = x
        self.y = y
        self.w = 5
        self.h = 12
        self.speed = speed
        self.enemy = enemy

    def update(self):
        self.y += self.speed

    def draw(self):
        color = RED if self.enemy else BLUE
        pygame.draw.rect(WIN, color, (self.x, self.y, self.w, self.h))

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)


class Enemy:
    def __init__(self, x, y, score):
        self.w = 32
        self.h = 32
        self.x = x
        self.y = y
        self.speed = ENEMY_SPEED + score * 0.002

    def update(self):
        self.y += self.speed

    def draw(self):
        pygame.draw.rect(WIN, RED, (self.x, self.y, self.w, self.h))
        pygame.draw.rect(WIN, LIGHT_RED, (self.x + 4, self.y + 12, self.w - 8, 8))

    @property
    def hitbox(self):
        return (self.x + self.w // 2, self.y + self.h // 2, self.w // 2)


# -------------------- MAIN GAME --------------------
def game():
    player = Player()
    bullets = []
    enemies = []
    score = 0
    game_over = False

    last_shot = 0
    last_spawn = 0

    while True:
        dt = clock.tick(60)
        WIN.blit(BACKGROUND, (0, 0))

        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # GAME LOOP
        if not game_over:

            # PLAYER
            player.move(keys)
            player.draw()

            # SHOOT
            if keys[pygame.K_SPACE] and pygame.time.get_ticks() - last_shot > FIRE_COOLDOWN:
                bullets.append(Bullet(player.x + player.w // 2 - 2, player.y, -BULLET_SPEED))
                last_shot = pygame.time.get_ticks()

            # ENEMY SPAWN
            if pygame.time.get_ticks() - last_spawn > ENEMY_SPAWN_RATE:
                enemies.append(Enemy(random.randint(0, WIDTH - 32), -40, score))
                last_spawn = pygame.time.get_ticks()

            # BULLETS
            for b in bullets[:]:
                b.update()
                b.draw()

                if b.y < -40 or b.y > HEIGHT + 40:
                    bullets.remove(b)

            # ENEMIES
            for e in enemies[:]:
                e.update()
                e.draw()

                if e.y > HEIGHT:
                    enemies.remove(e)

                if random.random() < 0.004:
                    bullets.append(Bullet(e.x + e.w // 2, e.y + e.h, 5, enemy=True))

                px, py, pr = player.hitbox
                ex, ey, er = e.hitbox

                if math.dist((px, py), (ex, ey)) < pr + er:
                    player.health -= 1
                    enemies.remove(e)
                    if player.health <= 0:
                        game_over = True

            # BULLET vs ENEMY
            for b in bullets[:]:
                if not b.enemy:
                    for e in enemies[:]:
                        dx = b.x - e.hitbox[0]
                        dy = b.y - e.hitbox[1]
                        if math.hypot(dx, dy) < e.hitbox[2]:
                            score += 10
                            bullets.remove(b)
                            enemies.remove(e)
                            break

            # ENEMY BULLET → PLAYER
            for b in bullets[:]:
                if b.enemy and b.rect.colliderect(player.rect):
                    player.health -= 1
                    bullets.remove(b)
                    if player.health <= 0:
                        game_over = True

            # UI
            WIN.blit(FONT.render(f"Score: {score}", True, WHITE), (10, 10))
            WIN.blit(FONT.render(f"Health: {player.health}", True, WHITE), (WIDTH - 120, 10))

        else:
            game_over_text = BIG_FONT.render("GAME OVER", True, RED)
            final_score = FONT.render(f"Final Score: {score}", True, WHITE)
            restart_text = FONT.render("Press R to Restart", True, WHITE)

            WIN.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 80))
            WIN.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2))
            WIN.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 40))

            if keys[pygame.K_r]:
                return game()

        pygame.display.update()


# -------------------- START --------------------
game()
