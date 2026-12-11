import math
import random
import sys
import pygame

# NEON DASH — a small, polished arcade game.
# Install once with: py -m pip install pygame
# Run with:         py neon_dash.py

pygame.init()
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NEON DASH")
clock = pygame.time.Clock()

BG = (8, 10, 28)
CYAN = (70, 235, 255)
PINK = (255, 75, 155)
GOLD = (255, 215, 90)
WHITE = (240, 245, 255)

font_big = pygame.font.SysFont("arial", 64, bold=True)
font_mid = pygame.font.SysFont("arial", 28, bold=True)
font_small = pygame.font.SysFont("arial", 18)

def text(surface, msg, font, color, center):
    img = font.render(msg, True, color)
    surface.blit(img, img.get_rect(center=center))

def glow_circle(surface, color, pos, radius, glow=18):
    x, y = int(pos[0]), int(pos[1])
    for r in range(radius + glow, radius, -3):
        alpha = max(3, int(22 * (1 - (r-radius)/glow)))
        layer = pygame.Surface((r*2+4, r*2+4), pygame.SRCALPHA)
        pygame.draw.circle(layer, (*color, alpha), (r+2, r+2), r)
        surface.blit(layer, (x-r-2, y-r-2), special_flags=pygame.BLEND_ADD)
    pygame.draw.circle(surface, color, (x, y), radius)

# Background stars
stars = [(random.randrange(WIDTH), random.randrange(HEIGHT),
          random.choice((1, 1, 2)), random.uniform(0.25, 1.0)) for _ in range(100)]

def draw_background():
    screen.fill(BG)
    # Subtle neon horizon lines
    for y in range(90, HEIGHT, 55):
        pygame.draw.line(screen, (15, 27, 55), (0, y), (WIDTH, y), 1)
    for x in range(0, WIDTH, 60):
        pygame.draw.line(screen, (12, 22, 48), (x, 0), (x, HEIGHT), 1)
    for x, y, r, speed in stars:
        twinkle = 120 + int(100 * abs(math.sin(pygame.time.get_ticks()/700 + x)))
        pygame.draw.circle(screen, (twinkle//3, twinkle//2, twinkle), (x, y), r)

class Player:
    def __init__(self):
        self.x = WIDTH / 2
        self.y = HEIGHT - 85
        self.speed = 7
        self.radius = 17

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        self.x = max(30, min(WIDTH - 30, self.x))

    def draw(self):
        # Little glowing spaceship
        glow_circle(screen, CYAN, (self.x, self.y + 5), 11, 20)
        points = [(self.x, self.y-24), (self.x-19, self.y+17),
                  (self.x, self.y+9), (self.x+19, self.y+17)]
        pygame.draw.polygon(screen, WHITE, points)
        pygame.draw.polygon(screen, CYAN, points, 2)
        pygame.draw.circle(screen, (20, 80, 120), (int(self.x), int(self.y)), 5)

class Falling:
    def __init__(self, kind, speed):
        self.kind = kind
        self.x = random.randint(35, WIDTH-35)
        self.y = -30
        self.radius = 10 if kind == "star" else 15
        self.speed = speed + random.random() * 1.7
        self.phase = random.random() * 6

    def update(self):
        self.y += self.speed
        self.phase += 0.08

    def draw(self):
        if self.kind == "star":
            glow_circle(screen, GOLD, (self.x, self.y), self.radius, 15)
            # Tiny four-point sparkle
            pygame.draw.line(screen, WHITE, (self.x-5, self.y), (self.x+5, self.y), 2)
            pygame.draw.line(screen, WHITE, (self.x, self.y-5), (self.x, self.y+5), 2)
        else:
            glow_circle(screen, PINK, (self.x, self.y), self.radius, 18)
            pygame.draw.circle(screen, (90, 15, 65), (int(self.x-4), int(self.y-4)), 4)

def new_game():
    return Player(), [], 0, 3, 0.0, "playing"

player, objects, score, lives, spawn_timer, state = Player(), [], 0, 3, 0.0, "menu"
best_score = 0
particles = []

def burst(x, y, color):
    for _ in range(12):
        angle = random.random() * math.tau
        speed = random.uniform(1.5, 4.5)
        particles.append([x, y, math.cos(angle)*speed, math.sin(angle)*speed, 22, color])

running = True
while running:
    dt = clock.tick(60) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if state == "menu" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                player, objects, score, lives, spawn_timer, state = new_game()
            elif state == "gameover" and event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN):
                player, objects, score, lives, spawn_timer, state = new_game()

    draw_background()

    if state == "menu":
        # Decorative orbit rings
        t = pygame.time.get_ticks()/1000
        pygame.draw.circle(screen, (20, 70, 100), (WIDTH//2, 260), 75, 1)
        pygame.draw.circle(screen, (25, 45, 90), (WIDTH//2, 260), 105, 1)
        glow_circle(screen, CYAN, (WIDTH//2 + math.cos(t)*85, 260 + math.sin(t)*85), 5, 12)
        text(screen, "NEON DASH", font_big, CYAN, (WIDTH//2, 170))
        text(screen, "CATCH THE GOLD. DODGE THE PINK.", font_small, WHITE, (WIDTH//2, 225))
        text(screen, "←  →  or  A  D  to move", font_mid, WHITE, (WIDTH//2, 390))
        text(screen, "Press SPACE to play", font_mid, GOLD, (WIDTH//2, 450))
        text(screen, "ESC to quit", font_small, (145, 160, 190), (WIDTH//2, 500))

    elif state == "playing":
        keys = pygame.key.get_pressed()
        player.update(keys)

        spawn_timer += dt
        interval = max(0.28, 0.72 - score * 0.006)
        if spawn_timer >= interval:
            spawn_timer = 0
            kind = "star" if random.random() < 0.62 else "orb"
            objects.append(Falling(kind, 3.2 + score * 0.025))

        for obj in objects[:]:
            obj.update()
            obj.draw()
            distance = math.hypot(player.x - obj.x, player.y - obj.y)
            if distance < player.radius + obj.radius + 5:
                if obj.kind == "star":
                    score += 10
                    burst(obj.x, obj.y, GOLD)
                else:
                    lives -= 1
                    burst(obj.x, obj.y, PINK)
                objects.remove(obj)
            elif obj.y > HEIGHT + 35:
                objects.remove(obj)

        player.draw()

        # HUD
        pygame.draw.rect(screen, (20, 28, 58), (22, 20, 220, 46), border_radius=14)
        text(screen, f"SCORE  {score:05d}", font_mid, WHITE, (132, 43))
        pygame.draw.rect(screen, (20, 28, 58), (WIDTH-190, 20, 168, 46), border_radius=14)
        text(screen, f"LIVES  {'♥ ' * lives}", font_mid, PINK, (WIDTH-106, 43))
        text(screen, "NEON DASH", font_small, (100, 125, 165), (WIDTH//2, 42))

        if lives <= 0:
            best_score = max(best_score, score)
            state = "gameover"

    elif state == "gameover":
        # Keep a little ambient motion behind the overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((4, 5, 20, 190))
        screen.blit(overlay, (0, 0))
        text(screen, "GAME OVER", font_big, PINK, (WIDTH//2, 210))
        text(screen, f"Your score: {score}", font_mid, WHITE, (WIDTH//2, 290))
        text(screen, f"Best this session: {best_score}", font_small, GOLD, (WIDTH//2, 335))
        text(screen, "Press R or SPACE to play again", font_mid, CYAN, (WIDTH//2, 420))
        text(screen, "ESC to quit", font_small, (145, 160, 190), (WIDTH//2, 475))

    # Particle effects
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1
        if p[4] <= 0:
            particles.remove(p)
        else:
            pygame.draw.circle(screen, p[5], (int(p[0]), int(p[1])), max(1, p[4]//7))

    pygame.display.flip()

pygame.quit()
sys.exit()
