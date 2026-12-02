import pygame
import random

W, H = 800, 600
PAD_W = 15
MIN_PAD_H, MAX_PAD_H = 60, 180
STEP = 10
FPS = 60
DOT_FIRST_DELAY = 5 * FPS
DOT_NEXT_DELAY = 2 * FPS
MIN_PAD_SPEED, MAX_PAD_SPEED = 2, 12


class Paddle:
    def __init__(self, x, up_key, down_key):
        self.x = x
        self.y = H // 2 - 50
        self.h = 100
        self.up_key = up_key
        self.down_key = down_key
        self.speed = 6

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 255, 255), (self.x, self.y, PAD_W, self.h))

    def move(self, keys):
        if keys[self.up_key]:
            self.y -= self.speed
        if keys[self.down_key]:
            self.y += self.speed
        self.y = max(0, min(H - self.h, self.y))

    def boost(self):
        self.speed = min(MAX_PAD_SPEED, self.speed + 2)

    def slow(self):
        self.speed = max(MIN_PAD_SPEED, self.speed - 2)

    def grow(self):
        self.h = min(MAX_PAD_H, self.h + STEP)
        if self.y + self.h > H:
            self.y = H - self.h

    def shrink(self):
        self.h = max(MIN_PAD_H, self.h - STEP)
        if self.y + self.h > H:
            self.y = H - self.h


class Dot:
    def __init__(self):
        self.active = False
        self.x, self.y = 0, 0
        self.color = (255, 0, 0)

    def spawn(self):
        self.x = random.randint(150, W - 150)
        self.y = random.randint(60, H - 60)
        self.color = random.choice([(255, 0, 0), (0, 0, 255)])
        self.active = True

    def draw(self, screen):
        if self.active:
            pygame.draw.circle(screen, self.color, (self.x, self.y), 8)

    def is_red(self):
        return self.color == (255, 0, 0)

    def check_collect(self, ball):
        if self.active:
            dx = ball.x - self.x
            dy = ball.y - self.y
            if dx * dx + dy * dy <= (10 + 8) ** 2:
                self.active = False
                return True
        return False


class Ball:
    def __init__(self):
        self.base_speed = 5
        self.last_hit = 0
        self.reset(-1)

    def reset(self, dir_x):
        self.x, self.y = W // 2, H // 2
        self.dir_x = dir_x
        self.dir_y = 0
        self.speed = self.base_speed
        self.last_hit = 0

    def draw(self, screen):
        pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y), 10)

    def update(self):
        self.x += self.dir_x * self.speed
        self.y += self.dir_y * self.speed

    def handle_wall_collision(self):
        if self.y - 10 <= 0 or self.y + 10 >= H:
            self.dir_y *= -1

    def handle_paddle_collision(self, paddle, side, player_num):
        rect = pygame.Rect(paddle.x, paddle.y, PAD_W, paddle.h)
        if rect.colliderect(pygame.Rect(self.x - 10, self.y - 10, 20, 20)):
            self.dir_x = side
            self.last_hit = player_num
            offset = (self.y - paddle.y) / paddle.h - 0.5
            self.dir_y = offset * 2
            self.speed += 1
            return True
        return False

    def check_scoring(self):
        if self.x <= 0:
            return 1
        if self.x >= W:
            return 2
        return 0


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()
        pygame.display.set_caption("Pong with handicap")
        self.reset()

    def reset(self):
        self.player1 = Paddle(30, pygame.K_w, pygame.K_s)
        self.player2 = Paddle(W - 30 - PAD_W, pygame.K_UP, pygame.K_DOWN)
        self.ball = Ball()
        self.dot = Dot()
        self.dot_timer = DOT_FIRST_DELAY
        self.score1 = 0
        self.score2 = 0
        self.winner = 0
        self.game_over = False

    def draw(self):
        overlay = pygame.Surface((W, H))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(100)
        self.screen.blit(overlay, (0, 0))
        pygame.draw.line(self.screen, (255, 255, 255), (W // 2, 0), (W // 2, H), 2)
        self.player1.draw(self.screen)
        self.player2.draw(self.screen)
        self.ball.draw(self.screen)
        self.dot.draw(self.screen)

        font = pygame.font.Font(None, 48)
        text = font.render(f"{self.score1} : {self.score2}", True, (255, 255, 255))
        self.screen.blit(text, (W // 2 - 40, 20))

        label_font = pygame.font.Font(None, 32)
        label1 = label_font.render("Игрок 1", True, (200, 200, 255))
        label2 = label_font.render("Игрок 2", True, (200, 200, 255))
        self.screen.blit(label1, (30, H - 40))
        self.screen.blit(label2, (W - 30 - label2.get_width(), H - 40))

    def input(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                self.game_over = True
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.game_over = True
        keys = pygame.key.get_pressed()
        self.player1.move(keys)
        self.player2.move(keys)

    def logic(self):
        if self.dot_timer > 0:
            self.dot_timer -= 1
        if self.dot_timer == 0 and not self.dot.active:
            self.dot.spawn()

        self.ball.update()
        self.ball.handle_wall_collision()
        self.ball.handle_paddle_collision(self.player1, +1, 1)
        self.ball.handle_paddle_collision(self.player2, -1, 2)

        if self.dot.check_collect(self.ball):
            last = self.ball.last_hit
            if last == 1:
                if self.dot.is_red():
                    self.player1.boost()
                else:
                    self.player1.slow()
            elif last == 2:
                if self.dot.is_red():
                    self.player2.boost()
                else:
                    self.player2.slow()
            self.dot_timer = DOT_NEXT_DELAY

        result = self.ball.check_scoring()
        if result == 1:
            self.score2 += 1
            self.player1.grow()
            self.player2.shrink()
            self.ball.reset(+1)
        elif result == 2:
            self.score1 += 1
            self.player2.grow()
            self.player1.shrink()
            self.ball.reset(-1)

        if self.score1 >= 10:
            self.winner = 1
            self.game_over = True
        elif self.score2 >= 10:
            self.winner = 2
            self.game_over = True

    def run(self):
        while not self.game_over:
            self.draw()
            self.input()
            self.logic()
            pygame.display.flip()
            self.clock.tick(FPS)

        self.screen.fill((0, 0, 0))
        font_big = pygame.font.Font(None, 64)
        font_small = pygame.font.Font(None, 36)
        win_text = font_big.render(f"Игрок {self.winner} победил!", True, (255, 255, 255))
        hint_text = font_small.render("Нажмите любую кнопку, чтобы выйти", True, (200, 200, 200))
        self.screen.blit(win_text, (W // 2 - win_text.get_width() // 2, H // 2 - 40))
        self.screen.blit(hint_text, (W // 2 - hint_text.get_width() // 2, H // 2 + 20))
        pygame.display.flip()

        waiting = True
        while waiting:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    waiting = False
                if e.type == pygame.KEYDOWN:
                    waiting = False
            pygame.time.delay(50)

        pygame.quit()


game = Game()
game.run()