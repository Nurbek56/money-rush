import pygame
import random
import sys
import math
import time

# --- Настройки ---
WIDTH, HEIGHT = 800, 600
FPS = 60
GAME_TIME = 60

# --- Инициализация ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Money Rush")
clock = pygame.time.Clock()

# --- Цвета ---
BACKGROUND = (20, 20, 30)
GRID_COLOR = (40, 40, 50)
UI_BG = (0, 0, 0, 180)
UI_BORDER = (100, 100, 150)
TEXT_COLOR = (255, 255, 255)
MONEY_COLOR = (255, 215, 0)
WARNING_COLOR = (255, 50, 50)
SUCCESS_COLOR = (50, 255, 50)
PLAYER_COLOR = (70, 130, 180)
TRAP_COLOR = (180, 60, 60)
COLLECTOR_COLOR = (150, 50, 50)

# --- Шрифты ---
font_large = pygame.font.SysFont("DejaVu Sans", 48, bold=True)
font_medium = pygame.font.SysFont("DejaVu Sans", 32, bold=True)
font_small = pygame.font.SysFont("DejaVu Sans", 24)
font_rules = pygame.font.SysFont("DejaVu Sans", 22)

# --- Константы ---
COIN_VALUE = 1
GOLD_BAR_VALUE = 5
MONEY_STACK_VALUE = 10
COLLECTOR_SPEED = 3


# --- Создание спрайтов ---
def create_player_sprite():
    surface = pygame.Surface((40, 40), pygame.SRCALPHA)
    # Тело игрока
    pygame.draw.rect(surface, PLAYER_COLOR, (10, 10, 20, 20))
    # Голова игрока
    pygame.draw.circle(surface, (240, 200, 150), (20, 12), 8)
    # Глаза
    pygame.draw.circle(surface, (0, 0, 0), (17, 10), 2)
    pygame.draw.circle(surface, (0, 0, 0), (23, 10), 2)
    # Рот
    pygame.draw.arc(surface, (0, 0, 0), (15, 12, 10, 8), 0, math.pi, 2)
    return surface


def create_coin_sprite():
    surface = pygame.Surface((20, 20), pygame.SRCALPHA)
    # Монета
    pygame.draw.circle(surface, MONEY_COLOR, (10, 10), 9)
    pygame.draw.circle(surface, (200, 170, 0), (10, 10), 7, 2)
    # Детали монеты
    pygame.draw.circle(surface, (255, 255, 255), (10, 7), 2)
    return surface


def create_gold_bar_sprite():
    surface = pygame.Surface((25, 15), pygame.SRCALPHA)
    # Золотой слиток
    pygame.draw.rect(surface, MONEY_COLOR, (2, 2, 21, 11))
    pygame.draw.rect(surface, (200, 170, 0), (2, 2, 21, 11), 2)
    # Детали
    pygame.draw.line(surface, (255, 255, 255), (5, 4), (20, 4), 1)
    pygame.draw.line(surface, (255, 255, 255), (5, 7), (20, 7), 1)
    pygame.draw.line(surface, (255, 255, 255), (5, 10), (20, 10), 1)
    return surface


def create_money_stack_sprite():
    surface = pygame.Surface((25, 20), pygame.SRCALPHA)
    # Стек денег
    for i in range(5):
        y_offset = i * 3
        pygame.draw.rect(surface, (50, 200, 50), (2, 2 + y_offset, 21, 6))
        pygame.draw.rect(surface, (30, 150, 30), (2, 2 + y_offset, 21, 6), 1)
    return surface


def create_trap_sprite():
    surface = pygame.Surface((80, 50), pygame.SRCALPHA)
    # Ловушка
    pygame.draw.polygon(surface, TRAP_COLOR, [(10, 40), (70, 40), (40, 10)])
    pygame.draw.polygon(surface, (150, 40, 40), [(10, 40), (70, 40), (40, 10)], 3)
    # Шипы
    for i in range(5):
        x = 15 + i * 15
        pygame.draw.line(surface, (100, 30, 30), (x, 40), (x, 30), 2)
    return surface


def create_collector_sprite():
    surface = pygame.Surface((50, 50), pygame.SRCALPHA)
    # Тело коллекционера
    pygame.draw.rect(surface, COLLECTOR_COLOR, (10, 15, 30, 25))
    # Голова коллекционера
    pygame.draw.circle(surface, (200, 100, 100), (25, 15), 12)
    # Глаза
    pygame.draw.circle(surface, (0, 0, 0), (20, 13), 3)
    pygame.draw.circle(surface, (0, 0, 0), (30, 13), 3)
    # Рот
    pygame.draw.arc(surface, (0, 0, 0), (18, 18, 14, 10), 0, math.pi, 2)
    return surface


# --- Создание спрайтов ---
player_img = create_player_sprite()
coin_img = create_coin_sprite()
gold_bar_img = create_gold_bar_sprite()
money_stack_img = create_money_stack_sprite()
trap_img = create_trap_sprite()
collector_img = create_collector_sprite()


# --- Вспомогательные функции ---
def draw_text(surface, text, font, color, x, y, *, center=False):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_surface, text_rect)
    return text_rect


def draw_ui_panel(surface, x, y, w, h):
    panel = pygame.Surface((w, h), pygame.SRCALPHA)
    panel.fill(UI_BG)
    pygame.draw.rect(panel, UI_BORDER, panel.get_rect(), 2, border_radius=10)
    surface.blit(panel, (x, y))
    return pygame.Rect(x, y, w, h)


def draw_background(surface):
    # Заполнение фона
    surface.fill(BACKGROUND)

    # Рисуем сетку
    grid_size = 40
    for x in range(0, WIDTH, grid_size):
        alpha = 30 if x % (grid_size * 2) == 0 else 15
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, grid_size):
        alpha = 30 if y % (grid_size * 2) == 0 else 15
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WIDTH, y), 1)


# --- Классы ---
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 5)
        self.speed_x = random.uniform(-3, 3)
        self.speed_y = random.uniform(-3, 3)
        self.life = random.randint(20, 40)

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 1
        self.size = max(0, self.size - 0.1)
        return self.life > 0

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))


class FloatingText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 60  # 1 секунда при 60 FPS
        self.speed_y = -1

    def update(self):
        self.y += self.speed_y
        self.life -= 1
        return self.life > 0

    def draw(self, surface):
        # Мигание перед исчезновением
        alpha = 255
        if self.life < 20:
            alpha = int(255 * (self.life / 20))

        text_surface = font_small.render(self.text, True, self.color)
        text_surface.set_alpha(alpha)
        surface.blit(text_surface, (self.x, self.y))


class Player:
    def __init__(self):
        self.image = player_img
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.money = 0
        self.speed = 5
        self.invincible = 0  # Время неуязвимости после столкновения

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += self.speed
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

    def draw(self, surface):
        # Мигание при неуязвимости
        if self.invincible > 0 and self.invincible % 6 < 3:
            return
        surface.blit(self.image, self.rect)

    def make_invincible(self):
        self.invincible = 60  # 1 секунда при 60 FPS

    def update(self):
        if self.invincible > 0:
            self.invincible -= 1


class MoneyItem:
    def __init__(self, kind):
        if kind == "coin":
            self.image, self.value = coin_img, COIN_VALUE
        elif kind == "gold_bar":
            self.image, self.value = gold_bar_img, GOLD_BAR_VALUE
        else:
            self.image, self.value = money_stack_img, MONEY_STACK_VALUE
        self.rect = self.image.get_rect(
            topleft=(random.randint(0, WIDTH - self.image.get_width()),
                     random.randint(0, HEIGHT - self.image.get_height()))
        )
        self.animation_offset = 0

    def update(self):
        # Анимация плавания
        self.animation_offset = math.sin(pygame.time.get_ticks() / 300) * 2

    def draw(self, surface):
        # Рисуем с анимацией
        surface.blit(self.image, (self.rect.x, self.rect.y + self.animation_offset))


class Trap:
    def __init__(self):
        self.image = trap_img
        self.rect = self.image.get_rect(
            topleft=(random.randint(0, WIDTH - self.image.get_width()),
                     random.randint(0, HEIGHT - self.image.get_height()))
        )
        self.pulse = 0

    def update(self):
        # Пульсация
        self.pulse = math.sin(pygame.time.get_ticks() / 200) * 3

    def draw(self, surface):
        # Рисуем с пульсацией
        surface.blit(self.image, (self.rect.x, self.rect.y))


class Collector:
    def __init__(self):
        self.image = collector_img
        side = random.choice(["top", "bottom", "left", "right"])
        x = random.randint(0, WIDTH - 50) if side in ["top", "bottom"] else (0 if side == "left" else WIDTH)
        y = random.randint(0, HEIGHT - 50) if side in ["left", "right"] else (0 if side == "top" else HEIGHT)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.animation_offset = 0

    def move_towards(self, target):
        dx, dy = target.centerx - self.rect.centerx, target.centery - self.rect.centery
        dist = max(1, (dx ** 2 + dy ** 2) ** 0.5)
        self.rect.x += dx / dist * COLLECTOR_SPEED
        self.rect.y += dy / dist * COLLECTOR_SPEED

    def update(self):
        # Анимация движения
        self.animation_offset = math.sin(pygame.time.get_ticks() / 100) * 2

    def draw(self, surface):
        # Рисуем с анимацией
        surface.blit(self.image, (self.rect.x, self.rect.y + self.animation_offset))


# --- Экран правил ---
def show_rules():
    particles = [Particle(
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.choice([MONEY_COLOR, PLAYER_COLOR, (50, 255, 50)])
    ) for _ in range(100)]

    def draw_panel(x, y, w, h, alpha=180, border=2, radius=15):
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        panel.fill((0, 0, 0, alpha))
        pygame.draw.rect(panel, UI_BORDER, panel.get_rect(), border, border_radius=radius)
        screen.blit(panel, (x, y))

    def draw_rules(panel_x, panel_y):
        rules = [
            "Правила игры:",
            "• Собирайте деньги (монеты, слитки, стопки) для увеличения счета",
            "• Избегайте ловушек — они уменьшают ваш счет на 25%",
            "• Уворачивайтесь от коллекционеров — они моментально завершают игру",
            "• Используйте WASD или стрелки для перемещения",
            "",
            "Стоимость предметов:",
            "• Монета: $1",
            "• Золотой слиток: $5",
            "• Стопка денег: $10",
            "",
            "У вас есть 60 секунд, чтобы заработать как можно больше денег!"
        ]

        rules_y = panel_y + 30
        line_spacing = 32

        for i, rule in enumerate(rules):
            # Выбор цвета текста
            if rule.startswith("•"):
                color = (200, 200, 200)
            elif rule.startswith("Правила") or rule.startswith("Стоимость"):
                color = PLAYER_COLOR
            elif "монета" in rule.lower():
                color = MONEY_COLOR
            elif "слиток" in rule.lower():
                color = MONEY_COLOR
            elif "стопка" in rule.lower():
                color = (50, 200, 50)
            else:
                color = TEXT_COLOR

            draw_text(screen, rule, font_rules, color, panel_x + 30, rules_y + i * line_spacing)

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return  # Начать игру
                elif e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        # Обновление частиц
        for p in particles[:]:
            if not p.update():
                particles.remove(p)
                particles.append(Particle(
                    random.randint(0, WIDTH),
                    random.randint(0, HEIGHT),
                    random.choice([MONEY_COLOR, PLAYER_COLOR, (50, 255, 50)])
                ))

        # Фон
        screen.fill((0, 0, 0))

        # Частицы
        for p in particles:
            p.draw(screen)

        # Заголовок с анимацией "дышания"
        time_factor = pygame.time.get_ticks() / 500  # быстрее пульсация
        pulse_size = int(48 + math.sin(time_factor) * 6)
        title_font = pygame.font.SysFont("DejaVu Sans", pulse_size, bold=True)
        glow_color = (
            PLAYER_COLOR[0],
            int(PLAYER_COLOR[1] * (0.7 + 0.3 * abs(math.sin(time_factor)))),
            PLAYER_COLOR[2]
        )
        draw_text(screen, "Money Rush", title_font, glow_color, WIDTH // 2, 50, center=True)

        # Панель правил
        panel_width, panel_height = 700, 420
        panel_x, panel_y = (WIDTH - panel_width) // 2, (HEIGHT - panel_height) // 2
        draw_panel(panel_x, panel_y, panel_width, panel_height)

        # Правила
        draw_rules(panel_x, panel_y)

        # Инструкции
        # Инструкции (опущены ниже)
        margin_bottom = 20  # отступ от нижнего края

        draw_text(
            screen,
            "ENTER / ПРОБЕЛ — начать игру",
            font_small,
            (50, 255, 50),
            WIDTH // 2,
            HEIGHT - margin_bottom - 40,
            center=True
        )
        draw_text(
            screen,
            "ESC — выход",
            font_small,
            (255, 50, 50),
            WIDTH // 2,
            HEIGHT - margin_bottom,
            center=True
        )

        pygame.display.flip()
        clock.tick(FPS)

# --- Экран конца игры ---
def game_over_screen(money):
    particles = []
    pygame.time.set_timer(pygame.USEREVENT + 4, 100)  # Частицы

    # Создание начальных частиц
    for _ in range(100):
        particles.append(Particle(
            random.randint(0, WIDTH),
            random.randint(0, HEIGHT),
            random.choice([MONEY_COLOR, (255, 50, 50), (50, 255, 50)])
        ))

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif e.type == pygame.USEREVENT + 4:
                # Обновление частиц
                for p in particles[:]:
                    if not p.update():
                        particles.remove(p)
                # Добавление новых частиц
                if len(particles) < 150:
                    particles.append(Particle(
                        random.randint(0, WIDTH),
                        random.randint(0, HEIGHT),
                        random.choice([MONEY_COLOR, (255, 50, 50), (50, 255, 50)])
                    ))
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN:
                    pygame.time.set_timer(pygame.USEREVENT + 4, 0)  # Остановка таймера
                    main()
                elif e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        # Обновление частиц
        for p in particles[:]:
            if not p.update():
                particles.remove(p)

        # Рисование
        screen.fill((0, 0, 0))

        # Рисование частиц
        for p in particles:
            p.draw(screen)

        # Рисование текста с анимацией
        time_factor = pygame.time.get_ticks() / 1000
        scale = 1 + math.sin(time_factor * 3) * 0.1

        # Заголовок
        title_font = pygame.font.SysFont("DejaVu Sans", int(48 + math.sin(time_factor * 2) * 5), bold=True)
        draw_text(screen, "Вы умерли!", title_font, (255, 50, 50), WIDTH // 2, HEIGHT // 2 - 80, center=True)

        # Счет
        score_font = pygame.font.SysFont("DejaVu Sans", int(36 + math.sin(time_factor * 2.5) * 3))
        draw_text(screen, f"Заработано: ${money}", score_font, MONEY_COLOR, WIDTH // 2, HEIGHT // 2, center=True)

        # Инструкции
        draw_text(screen, "ENTER — снова, ESC — выйти", font_small, TEXT_COLOR, WIDTH // 2, HEIGHT // 2 + 80,
                  center=True)

        pygame.display.flip()
        clock.tick(FPS)


# --- Основной игровой цикл ---
def spawn_money():
    kind = random.choices(["coin", "gold_bar", "money_stack"], weights=[60, 30, 10])[0]
    return MoneyItem(kind)


def main():
    # Показ правил перед началом игры
    show_rules()

    player = Player()
    money_items, traps, collectors = [], [], []
    particles = []
    floating_texts = []

    pygame.time.set_timer(pygame.USEREVENT + 1, 1500)  # Деньги
    pygame.time.set_timer(pygame.USEREVENT + 2, 5000)  # Ловушки
    pygame.time.set_timer(pygame.USEREVENT + 3, 10000)  # Коллекционеры
    pygame.time.set_timer(pygame.USEREVENT + 4, 100)  # Частицы

    start = time.time()
    running = True
    score_animation = 0

    while running:
        dt = clock.tick(FPS) / 1000

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif e.type == pygame.USEREVENT + 1:
                money_items.append(spawn_money())
            elif e.type == pygame.USEREVENT + 2:
                traps.append(Trap())
            elif e.type == pygame.USEREVENT + 3:
                collectors.append(Collector())
            elif e.type == pygame.USEREVENT + 4:
                # Обновление частиц
                for p in particles[:]:
                    if not p.update():
                        particles.remove(p)

        keys = pygame.key.get_pressed()
        player.move(keys)
        player.update()

        # Обновление объектов
        for m in money_items:
            m.update()
        for t in traps:
            t.update()
        for c in collectors:
            c.update()
            c.move_towards(player.rect)
        for ft in floating_texts[:]:
            if not ft.update():
                floating_texts.remove(ft)

        # Проверка столкновений с деньгами
        for m in money_items[:]:
            if player.rect.colliderect(m.rect):
                player.money += m.value
                score_animation = 10  # Анимация увеличения счета

                # Создание всплывающего текста
                floating_texts.append(FloatingText(
                    m.rect.centerx,
                    m.rect.centery,
                    f"+${m.value}",
                    MONEY_COLOR
                ))

                # Создание частиц
                for _ in range(15):
                    particles.append(Particle(
                        m.rect.centerx,
                        m.rect.centery,
                        MONEY_COLOR
                    ))

                money_items.remove(m)

        # Проверка столкновений с ловушками
        if player.invincible == 0:
            for t in traps[:]:
                if player.rect.colliderect(t.rect):
                    player.money = max(0, player.money - player.money // 4)
                    player.make_invincible()

                    # Создание всплывающего текста
                    floating_texts.append(FloatingText(
                        t.rect.centerx,
                        t.rect.centery,
                        "-25%",
                        WARNING_COLOR
                    ))

                    # Создание частиц
                    for _ in range(20):
                        particles.append(Particle(
                            t.rect.centerx,
                            t.rect.centery,
                            WARNING_COLOR
                        ))

                    traps.remove(t)

        # Проверка столкновений с коллекционерами
        for c in collectors[:]:
            if player.rect.colliderect(c.rect) and player.invincible == 0:
                # Создание частиц
                for _ in range(30):
                    particles.append(Particle(
                        c.rect.centerx,
                        c.rect.centery,
                        WARNING_COLOR
                    ))
                running = False

        # Рисование
        draw_background(screen)

        # Рисование частиц
        for p in particles:
            p.draw(screen)

        # Рисование объектов
        for obj in money_items + traps + collectors:
            obj.draw(screen)
        player.draw(screen)

        # Рисование всплывающих текстов
        for ft in floating_texts:
            ft.draw(screen)

        # Рисование UI
        elapsed = int(time.time() - start)
        remaining = max(0, GAME_TIME - elapsed)

        # Панель денег
        money_panel = draw_ui_panel(screen, 10, 10, 250, 50)
        color = SUCCESS_COLOR if score_animation > 0 else TEXT_COLOR
        if score_animation > 0:
            score_animation -= 1
        draw_text(screen, f"Деньги: ${player.money}", font_medium, color, money_panel.centerx, money_panel.centery,
                  center=True)

        # Панель времени
        time_panel = draw_ui_panel(screen, WIDTH - 260, 10, 250, 50)
        color = WARNING_COLOR if remaining < 10 else TEXT_COLOR
        draw_text(screen, f"Время: {remaining}s", font_medium, color, time_panel.centerx, time_panel.centery,
                  center=True)

        pygame.display.flip()

    game_over_screen(player.money)


if __name__ == "__main__":
    main()