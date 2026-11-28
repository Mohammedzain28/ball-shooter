import pygame
import random
import math

pygame.init()

SCREEN_W, SCREEN_H = 800, 600
FPS = 60

CANNON_SPEED = 6
BALL_SPEED = 9
TARGET_SPEED = 5
TARGET_RADIUS = 22
POINTS_PER_HIT = 10
WIN_SCORE = 100
NUM_TARGETS = 3

SKY_COLOR = (135, 190, 255)
GROUND_COLOR = (140, 195, 120)
CANNON_COLOR = (90, 90, 110)
BALL_COLOR = (139, 0, 0)
TARGET_COLOR = (235, 70, 70)
TEXT_COLOR = (255, 255, 255)


# ======================================================================
# CLASS 1: Cannon
# The player-controlled cannon at the bottom of the screen.
# ======================================================================
class Cannon:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 40

    def move(self, direction):
        # direction: -1 = left, 1 = right, 0 = stay still
        self.x += CANNON_SPEED * direction
        self.x = max(0, min(SCREEN_W - self.width, self.x))

    def fire(self):
        # Returns a new Ball starting at the tip of the cannon
        return Ball(self.x + self.width / 2, self.y)

    def draw(self, screen):
        pygame.draw.rect(screen, CANNON_COLOR, (self.x, self.y, self.width, self.height))
        pygame.draw.circle(screen, CANNON_COLOR, (int(self.x + self.width / 2), int(self.y)), 16)


# ======================================================================
# CLASS 2: Ball
# A single cannonball flying up the screen.
# ======================================================================
class Ball:
    RADIUS = 8

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def update(self):
        self.y -= BALL_SPEED

    def is_off_screen(self):
        return self.y < 0

    def draw(self, screen):
        pygame.draw.circle(screen, BALL_COLOR, (int(self.x), int(self.y)), self.RADIUS)

    def hits(self, target):
        distance = math.hypot(self.x - target.x, self.y - target.y)
        return distance < self.RADIUS + target.radius


# ======================================================================
# CLASS 3: Target
# A bouncing target that drifts left/right and respawns when hit.
# ======================================================================
class Target:
    def __init__(self, x, y, direction=1):
        self.x = x
        self.y = y
        self.direction = direction
        self.radius = TARGET_RADIUS

    def update(self):
        self.x += TARGET_SPEED * self.direction
        if self.x <= self.radius or self.x >= SCREEN_W - self.radius:
            self.direction *= -1

    def respawn(self):
        self.x = random.randint(self.radius, SCREEN_W - self.radius)
        self.y = random.randint(60, 220)

    def draw(self, screen):
        pygame.draw.circle(screen, TARGET_COLOR, (int(self.x), int(self.y)), self.radius)


# ======================================================================
# CLASS 4: FloatingText
# A "+10" popup that floats up and disappears after a short time.
# ======================================================================
class FloatingText:
    def __init__(self, x, y, text="+10", lifetime=30):
        self.x = x
        self.y = y
        self.text = text
        self.timer = lifetime

    def update(self):
        self.y -= 1
        self.timer -= 1

    def is_finished(self):
        return self.timer <= 0

    def draw(self, screen, font):
        label = font.render(self.text, True, TEXT_COLOR)
        screen.blit(label, (self.x - 10, self.y))


# ======================================================================
# CLASS 5: Game
# Ties everything together: input, updates, collisions, drawing.
# ======================================================================
class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Cannon Shooter")
        self.clock = pygame.time.Clock()

        self.font_big = pygame.font.SysFont("arial", 60, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 32, bold=True)
        self.font_small = pygame.font.SysFont("arial", 22)

        self.reset()

    def reset(self):
        self.cannon = Cannon(SCREEN_W / 2 - 25, SCREEN_H - 60)
        self.balls = []
        self.targets = [
            Target(random.randint(50, SCREEN_W - 50), random.randint(60, 220),
                   direction=random.choice([-1, 1]))
            for _ in range(NUM_TARGETS)
        ]
        self.floating_texts = []
        self.score = 0
        self.game_won = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not self.game_won:
                self.balls.append(self.cannon.fire())
            if event.key == pygame.K_r and self.game_won:
                self.reset()

    def update(self):
        if self.game_won:
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.cannon.move(-1)
        if keys[pygame.K_RIGHT]:
            self.cannon.move(1)

        for ball in self.balls:
            ball.update()
        self.balls = [b for b in self.balls if not b.is_off_screen()]

        for target in self.targets:
            target.update()

        self.check_collisions()

        for text in self.floating_texts:
            text.update()
        self.floating_texts = [t for t in self.floating_texts if not t.is_finished()]

        if self.score >= WIN_SCORE:
            self.game_won = True

    def check_collisions(self):
        balls_to_remove = []
        for ball in self.balls:
            for target in self.targets:
                if ball.hits(target):
                    self.score += POINTS_PER_HIT
                    balls_to_remove.append(ball)
                    self.floating_texts.append(FloatingText(target.x, target.y))
                    target.respawn()
        self.balls = [b for b in self.balls if b not in balls_to_remove]

    def draw(self):
        self.screen.fill(SKY_COLOR)
        pygame.draw.rect(self.screen, GROUND_COLOR, (0, SCREEN_H - 40, SCREEN_W, 40))

        self.cannon.draw(self.screen)
        for ball in self.balls:
            ball.draw(self.screen)
        for target in self.targets:
            target.draw(self.screen)
        for text in self.floating_texts:
            text.draw(self.screen, self.font_small)

        score_label = self.font_medium.render(f"Score: {self.score}", True, TEXT_COLOR)
        self.screen.blit(score_label, (15, 15))

        title_label = self.font_medium.render("Ball Shooter 2026", True, TEXT_COLOR)
        self.screen.blit(title_label, (SCREEN_W / 2 - title_label.get_width() / 2, 15))

        if self.game_won:
            overlay = pygame.Surface((SCREEN_W, SCREEN_H))
            overlay.set_alpha(160)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            win_label = self.font_big.render("YOU WIN!", True, (255, 215, 0))
            self.screen.blit(win_label, (SCREEN_W / 2 - win_label.get_width() / 2, 230))

            replay_label = self.font_medium.render("Press R to play again", True, TEXT_COLOR)
            self.screen.blit(replay_label, (SCREEN_W / 2 - replay_label.get_width() / 2, 300))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                self.handle_event(event)

            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    Game().run()