import pygame, sys, random, os

from pygame.math import Vector2

# --- Base directory for asset loading (works on both desktop and Android) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def asset_path(*parts):
    """Build an absolute path to an asset file. Works on desktop and Android."""
    return os.path.join(BASE_DIR, *parts)

# --- High Score Persistence (Android-safe) ---
def get_storage_path():
    """Get a writable storage path. On Android, app files are read-only."""
    try:
        from android.storage import app_storage_path
        return app_storage_path()
    except ImportError:
        return BASE_DIR

SAVE_DIR = get_storage_path()
HIGH_SCORE_FILE = os.path.join(SAVE_DIR, 'high_score.txt')

def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, 'r') as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0

def save_high_score(score):
    with open(HIGH_SCORE_FILE, 'w') as f:
        f.write(str(score))

# --- Game States ---
STATE_MENU = 'menu'
STATE_PLAYING = 'playing'
STATE_GAME_OVER = 'game_over'

# --- Sound Safety ---
SOUND_ENABLED = True
try:
    pygame.mixer.pre_init(44100, -16, 2, 512)
except Exception:
    SOUND_ENABLED = False

pygame.init()

if not SOUND_ENABLED:
    try:
        pygame.mixer.init()
        SOUND_ENABLED = True
    except Exception:
        SOUND_ENABLED = False

# --- Screen Setup ---
cell_size = 40
cell_number = 20
SCREEN_W = cell_number * cell_size
SCREEN_H = cell_number * cell_size

# pygame.SCALED auto-scales to device resolution while keeping logical coordinates
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()

# --- Load Global Assets ---
apple = pygame.image.load(asset_path('Graphics', 'apple.png')).convert_alpha()
game_font = pygame.font.Font(asset_path('Font', 'MagicYellow.otf'), 25)


class SNAKE:
    def __init__(self):
        self.body = [Vector2(5, 10), Vector2(4, 10), Vector2(3, 10)]
        self.direction = Vector2(0, 0)
        self.new_block = False
        self.blocks_to_add = 0

        self.head_up = pygame.image.load(asset_path('Graphics', 'head_up.png')).convert_alpha()
        self.head_down = pygame.image.load(asset_path('Graphics', 'head_down.png')).convert_alpha()
        self.head_right = pygame.image.load(asset_path('Graphics', 'head_right.png')).convert_alpha()
        self.head_left = pygame.image.load(asset_path('Graphics', 'head_left.png')).convert_alpha()

        self.tail_up = pygame.image.load(asset_path('Graphics', 'tail_up.png')).convert_alpha()
        self.tail_down = pygame.image.load(asset_path('Graphics', 'tail_down.png')).convert_alpha()
        self.tail_right = pygame.image.load(asset_path('Graphics', 'tail_right.png')).convert_alpha()
        self.tail_left = pygame.image.load(asset_path('Graphics', 'tail_left.png')).convert_alpha()

        self.body_vertical = pygame.image.load(asset_path('Graphics', 'body_vertical.png')).convert_alpha()
        self.body_horizontal = pygame.image.load(asset_path('Graphics', 'body_horizontal.png')).convert_alpha()

        self.body_tr = pygame.image.load(asset_path('Graphics', 'body_tr.png')).convert_alpha()
        self.body_tl = pygame.image.load(asset_path('Graphics', 'body_tl.png')).convert_alpha()
        self.body_br = pygame.image.load(asset_path('Graphics', 'body_br.png')).convert_alpha()
        self.body_bl = pygame.image.load(asset_path('Graphics', 'body_bl.png')).convert_alpha()

        # Safe sound loading
        self.crunch_sound = None
        if SOUND_ENABLED:
            try:
                self.crunch_sound = pygame.mixer.Sound(asset_path('Sound', 'crunch_sound.wav'))
            except Exception:
                self.crunch_sound = None

    def draw_snake(self):
        self.update_head_graphics()
        self.update_tail_graphics()

        for index, block in enumerate(self.body):
            x_pos = int(block.x * cell_size)
            y_pos = int(block.y * cell_size)
            block_rect = pygame.Rect(x_pos, y_pos, cell_size, cell_size)

            if index == 0:
                screen.blit(self.head, block_rect)
            elif index == len(self.body) - 1:
                screen.blit(self.tail, block_rect)
            else:
                previous_block = self.body[index + 1] - block
                next_block = self.body[index - 1] - block

                # Normalize vectors for wall wrapping
                previous_block = Vector2(
                    round(previous_block.x) if abs(previous_block.x) <= 1 else (-1 if previous_block.x > 0 else 1),
                    round(previous_block.y) if abs(previous_block.y) <= 1 else (-1 if previous_block.y > 0 else 1)
                )
                next_block = Vector2(
                    round(next_block.x) if abs(next_block.x) <= 1 else (-1 if next_block.x > 0 else 1),
                    round(next_block.y) if abs(next_block.y) <= 1 else (-1 if next_block.y > 0 else 1)
                )

                if previous_block.x == next_block.x:
                    screen.blit(self.body_vertical, block_rect)
                elif previous_block.y == next_block.y:
                    screen.blit(self.body_horizontal, block_rect)
                else:
                    if previous_block.x == -1 and next_block.y == -1 or previous_block.y == -1 and next_block.x == -1:
                        screen.blit(self.body_tl, block_rect)
                    if previous_block.x == -1 and next_block.y == 1 or previous_block.y == 1 and next_block.x == -1:
                        screen.blit(self.body_bl, block_rect)
                    if previous_block.x == 1 and next_block.y == -1 or previous_block.y == -1 and next_block.x == 1:
                        screen.blit(self.body_tr, block_rect)
                    if previous_block.x == 1 and next_block.y == 1 or previous_block.y == 1 and next_block.x == 1:
                        screen.blit(self.body_br, block_rect)

    def update_head_graphics(self):
        head_relation = self.body[1] - self.body[0]
        head_relation = Vector2(
            round(head_relation.x) if abs(head_relation.x) <= 1 else (-1 if head_relation.x > 0 else 1),
            round(head_relation.y) if abs(head_relation.y) <= 1 else (-1 if head_relation.y > 0 else 1)
        )
        if head_relation == Vector2(1, 0): self.head = self.head_left
        elif head_relation == Vector2(-1, 0): self.head = self.head_right
        elif head_relation == Vector2(0, 1): self.head = self.head_up
        elif head_relation == Vector2(0, -1): self.head = self.head_down

    def update_tail_graphics(self):
        tail_relation = self.body[-2] - self.body[-1]
        tail_relation = Vector2(
            round(tail_relation.x) if abs(tail_relation.x) <= 1 else (-1 if tail_relation.x > 0 else 1),
            round(tail_relation.y) if abs(tail_relation.y) <= 1 else (-1 if tail_relation.y > 0 else 1)
        )
        if tail_relation == Vector2(1, 0): self.tail = self.tail_left
        elif tail_relation == Vector2(-1, 0): self.tail = self.tail_right
        elif tail_relation == Vector2(0, 1): self.tail = self.tail_up
        elif tail_relation == Vector2(0, -1): self.tail = self.tail_down

    def move_snake(self):
        if self.blocks_to_add > 0:
            body_copy = self.body[:]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]
            self.blocks_to_add -= 1
        else:
            body_copy = self.body[:-1]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]

        # Wall wrapping
        self.body[0] = Vector2(self.body[0].x % cell_number, self.body[0].y % cell_number)

    def add_block(self, count=1):
        self.blocks_to_add += count

    def play_crunch_sound(self):
        if self.crunch_sound:
            self.crunch_sound.play()

    def reset(self):
        self.body = [Vector2(5, 10), Vector2(4, 10), Vector2(3, 10)]
        self.direction = Vector2(0, 0)
        self.blocks_to_add = 0


class FRUIT:
    def __init__(self):
        self.randomize()

    def draw_fruit(self):
        fruit_rect = pygame.Rect(int(self.pos.x * cell_size), int(self.pos.y * cell_size), cell_size, cell_size)
        screen.blit(apple, fruit_rect)

    def randomize(self, snake_body=None, rat_pos=None):
        while True:
            self.x = random.randint(0, cell_number - 1)
            self.y = random.randint(0, cell_number - 1)
            self.pos = Vector2(self.x, self.y)
            if snake_body is not None and self.pos in snake_body:
                continue
            if rat_pos is not None and self.pos == rat_pos:
                continue
            break


class RAT:
    def __init__(self):
        self.pos = Vector2(-1, -1)
        self.active = False
        self.spawn_timer = 0.0
        self.image = pygame.transform.scale(
            pygame.image.load(asset_path('Graphics', 'rat.png')).convert_alpha(),
            (cell_size, cell_size))

    def spawn(self, snake_body, fruit_pos):
        while True:
            x = random.randint(0, cell_number - 1)
            y = random.randint(0, cell_number - 1)
            pos = Vector2(x, y)
            if pos not in snake_body and pos != fruit_pos:
                break
        self.pos = pos
        self.active = True
        self.spawn_timer = 10.0

    def deactivate(self):
        self.active = False
        self.pos = Vector2(-1, -1)

    def update(self, dt):
        if self.active:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.deactivate()

    def draw(self):
        if self.active:
            rect = pygame.Rect(
                int(self.pos.x * cell_size),
                int(self.pos.y * cell_size),
                cell_size, cell_size)
            screen.blit(self.image, rect)


class MAIN:
    def __init__(self):
        self.snake = SNAKE()
        self.fruit = FRUIT()
        self.rat = RAT()

        # Score system
        self.score = 0
        self.high_score = load_high_score()

        # Rat spawn tracking
        self.apples_since_rat = 0
        self.next_rat_threshold = random.randint(3, 7)

        # Game state: STATE_MENU, STATE_PLAYING, STATE_GAME_OVER
        self.state = STATE_MENU

        # Fonts
        self.title_font = pygame.font.Font(asset_path('Font', 'MagicYellow.otf'), 60)
        self.medium_font = pygame.font.Font(asset_path('Font', 'MagicYellow.otf'), 30)
        self.button_font = pygame.font.Font(asset_path('Font', 'MagicYellow.otf'), 28)
        self.small_font = pygame.font.Font(asset_path('Font', 'MagicYellow.otf'), 20)

        # Button rects (set during drawing)
        self.start_button_rect = pygame.Rect(0, 0, 0, 0)
        self.quit_button_rect = pygame.Rect(0, 0, 0, 0)
        self.restart_button_rect = pygame.Rect(0, 0, 0, 0)
        self.menu_button_rect = pygame.Rect(0, 0, 0, 0)

        # Swipe tracking
        self.touch_start_pos = None

        # Decorative snake animation for menu
        self.menu_snake_offset = 0

    # --- Swipe Handling ---
    def handle_swipe(self, start_pos, end_pos):
        """Process a swipe gesture. Returns the new direction or None."""
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]

        # Minimum swipe distance threshold (in logical pixels)
        min_swipe = 30

        if abs(dx) < min_swipe and abs(dy) < min_swipe:
            return None  # Too short, not a swipe

        if abs(dx) > abs(dy):
            # Horizontal swipe
            if dx > 0:
                return Vector2(1, 0)   # Right
            else:
                return Vector2(-1, 0)  # Left
        else:
            # Vertical swipe
            if dy > 0:
                return Vector2(0, 1)   # Down
            else:
                return Vector2(0, -1)  # Up

    def try_set_direction(self, new_dir):
        """Set snake direction if it's not the opposite of current direction."""
        if new_dir is None:
            return
        # Prevent 180-degree reversal
        if new_dir.x != 0 and self.snake.direction.x == -new_dir.x:
            return
        if new_dir.y != 0 and self.snake.direction.y == -new_dir.y:
            return
        self.snake.direction = new_dir

    # --- Game Update ---
    def update(self, dt):
        if self.state != STATE_PLAYING:
            return
        if self.snake.direction == Vector2(0, 0):
            return
        self.snake.move_snake()
        self.check_collision()
        self.check_fail()
        self.rat.update(dt)

    def check_collision(self):
        # Apple collision
        if self.fruit.pos == self.snake.body[0]:
            self.fruit.randomize(self.snake.body, self.rat.pos if self.rat.active else None)
            self.snake.add_block(1)
            self.snake.play_crunch_sound()
            self.score += 2
            self.apples_since_rat += 1

            if not self.rat.active and self.apples_since_rat >= self.next_rat_threshold:
                self.rat.spawn(self.snake.body, self.fruit.pos)
                self.apples_since_rat = 0
                self.next_rat_threshold = random.randint(3, 7)

        # Rat collision
        if self.rat.active and self.rat.pos == self.snake.body[0]:
            self.rat.deactivate()
            self.snake.add_block(2)
            self.snake.play_crunch_sound()
            self.score += 5
            self.apples_since_rat = 0
            self.next_rat_threshold = random.randint(3, 7)

    def check_fail(self):
        for block in self.snake.body[1:]:
            if block == self.snake.body[0]:
                self.game_over()

    def game_over(self):
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)
        self.state = STATE_GAME_OVER

    def restart(self):
        self.snake.reset()
        self.fruit.randomize()
        self.rat.deactivate()
        self.score = 0
        self.apples_since_rat = 0
        self.next_rat_threshold = random.randint(3, 7)
        self.state = STATE_PLAYING

    def go_to_menu(self):
        self.snake.reset()
        self.fruit.randomize()
        self.rat.deactivate()
        self.score = 0
        self.apples_since_rat = 0
        self.next_rat_threshold = random.randint(3, 7)
        self.high_score = load_high_score()  # refresh
        self.state = STATE_MENU

    # --- Drawing: Grass Background ---
    def draw_grass(self):
        grass_color = (167, 209, 61)
        for row in range(cell_number):
            if row % 2 == 0:
                for col in range(cell_number):
                    if col % 2 == 0:
                        grass_rect = pygame.Rect(col * cell_size, row * cell_size, cell_size, cell_size)
                        pygame.draw.rect(screen, grass_color, grass_rect)
            else:
                for col in range(cell_number):
                    if col % 2 != 0:
                        grass_rect = pygame.Rect(col * cell_size, row * cell_size, cell_size, cell_size)
                        pygame.draw.rect(screen, grass_color, grass_rect)

    # --- Drawing: Game Elements ---
    def draw_elements(self):
        self.draw_grass()
        self.fruit.draw_fruit()
        self.rat.draw()
        self.snake.draw_snake()
        self.draw_score()
        self.draw_rat_countdown()

    def draw_score(self):
        score_surface = game_font.render(f"Score: {self.score}", True, (56, 74, 12))
        score_rect = score_surface.get_rect(topleft=(15, 10))

        high_score_surface = game_font.render(f"High Score: {self.high_score}", True, (56, 74, 12))
        high_score_rect = high_score_surface.get_rect(topright=(SCREEN_W - 15, 10))

        score_bg = pygame.Rect(score_rect.left - 6, score_rect.top - 4, score_rect.width + 12, score_rect.height + 8)
        high_bg = pygame.Rect(high_score_rect.left - 6, high_score_rect.top - 4, high_score_rect.width + 12, high_score_rect.height + 8)

        pygame.draw.rect(screen, (167, 209, 61), score_bg)
        pygame.draw.rect(screen, (56, 74, 12), score_bg, 2)
        screen.blit(score_surface, score_rect)

        pygame.draw.rect(screen, (167, 209, 61), high_bg)
        pygame.draw.rect(screen, (56, 74, 12), high_bg, 2)
        screen.blit(high_score_surface, high_score_rect)

    def draw_rat_countdown(self):
        if self.rat.active:
            seconds_left = max(0, int(self.rat.spawn_timer) + 1)
            if self.rat.spawn_timer <= 0:
                seconds_left = 0
            countdown_surface = game_font.render(f"Rat: {seconds_left}s", True, (180, 60, 30))
            countdown_rect = countdown_surface.get_rect(midtop=(SCREEN_W // 2, 10))

            bg = pygame.Rect(countdown_rect.left - 6, countdown_rect.top - 4, countdown_rect.width + 12, countdown_rect.height + 8)
            pygame.draw.rect(screen, (167, 209, 61), bg)
            pygame.draw.rect(screen, (180, 60, 30), bg, 2)
            screen.blit(countdown_surface, countdown_rect)

    # --- Drawing: Start Menu ---
    def draw_menu(self):
        self.draw_grass()

        center_x = SCREEN_W // 2
        center_y = SCREEN_H // 2

        # Semi-transparent overlay for readability
        overlay = pygame.Surface((SCREEN_W, SCREEN_H))
        overlay.set_alpha(120)
        overlay.fill((30, 60, 20))
        screen.blit(overlay, (0, 0))

        # Decorative snake body segments around the title
        self.menu_snake_offset = (self.menu_snake_offset + 1) % 360
        for i in range(8):
            seg_x = center_x - 140 + i * 40
            seg_y = center_y - 200 + int(8 * pygame.math.Vector2(1, 0).rotate(self.menu_snake_offset + i * 45).y)
            seg_rect = pygame.Rect(seg_x, seg_y, cell_size, cell_size)
            if i == 0:
                screen.blit(self.snake.head_right, seg_rect)
            elif i == 7:
                screen.blit(self.snake.tail_left, seg_rect)
            else:
                screen.blit(self.snake.body_horizontal, seg_rect)

        # Title
        title_surface = self.title_font.render("SNAKE", True, (255, 255, 255))
        title_shadow = self.title_font.render("SNAKE", True, (30, 60, 20))
        title_rect = title_surface.get_rect(center=(center_x, center_y - 120))
        screen.blit(title_shadow, title_shadow.get_rect(center=(center_x + 3, center_y - 117)))
        screen.blit(title_surface, title_rect)

        # High Score
        if self.high_score > 0:
            hs_surface = self.medium_font.render(f"High Score: {self.high_score}", True, (255, 215, 0))
            hs_rect = hs_surface.get_rect(center=(center_x, center_y - 55))
            screen.blit(hs_surface, hs_rect)

        # Start Game button
        self.start_button_rect = self._draw_button(
            "Start Game", center_x, center_y + 20,
            bg_color=(56, 140, 56), hover_color=(80, 180, 80)
        )

        # Quit Game button
        self.quit_button_rect = self._draw_button(
            "Quit Game", center_x, center_y + 100,
            bg_color=(140, 56, 56), hover_color=(180, 80, 80)
        )

        # Swipe hint for mobile
        hint_surface = self.small_font.render("Swipe to control  |  Tap to select", True, (200, 200, 200))
        hint_rect = hint_surface.get_rect(center=(center_x, SCREEN_H - 40))
        screen.blit(hint_surface, hint_rect)

    # --- Drawing: Game Over ---
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        center_x = SCREEN_W // 2
        center_y = SCREEN_H // 2

        # "GAME OVER" title
        title_surface = self.title_font.render("GAME OVER", True, (220, 50, 50))
        title_shadow = self.title_font.render("GAME OVER", True, (80, 15, 15))
        screen.blit(title_shadow, title_shadow.get_rect(center=(center_x + 3, center_y - 117)))
        screen.blit(title_surface, title_surface.get_rect(center=(center_x, center_y - 120)))

        # Final Score
        score_surface = self.medium_font.render(f"Score: {self.score}", True, (255, 255, 255))
        screen.blit(score_surface, score_surface.get_rect(center=(center_x, center_y - 50)))

        # High Score
        high_surface = self.medium_font.render(f"High Score: {self.high_score}", True, (255, 215, 0))
        screen.blit(high_surface, high_surface.get_rect(center=(center_x, center_y - 5)))

        # Restart Button
        self.restart_button_rect = self._draw_button(
            "Restart Game", center_x, center_y + 60,
            bg_color=(56, 120, 56), hover_color=(80, 160, 80)
        )

        # Main Menu Button
        self.menu_button_rect = self._draw_button(
            "Main Menu", center_x, center_y + 135,
            bg_color=(80, 80, 140), hover_color=(110, 110, 180)
        )

        # Hint
        hint_surface = self.small_font.render("Tap or press ENTER to restart", True, (180, 180, 180))
        screen.blit(hint_surface, hint_surface.get_rect(center=(center_x, center_y + 200)))

    # --- Shared Button Drawing ---
    def _draw_button(self, text, center_x, center_y, bg_color, hover_color):
        """Draw a button and return its rect. Handles mouse hover."""
        text_surface = self.button_font.render(text, True, (255, 255, 255))
        btn_w = max(text_surface.get_width() + 50, 240)
        btn_h = text_surface.get_height() + 24
        btn_rect = pygame.Rect(center_x - btn_w // 2, center_y - btn_h // 2, btn_w, btn_h)

        # Hover detection (works for mouse on desktop)
        mouse_pos = pygame.mouse.get_pos()
        color = hover_color if btn_rect.collidepoint(mouse_pos) else bg_color

        pygame.draw.rect(screen, color, btn_rect, border_radius=12)
        pygame.draw.rect(screen, (255, 255, 255), btn_rect, 2, border_radius=12)
        screen.blit(text_surface, text_surface.get_rect(center=btn_rect.center))

        return btn_rect

    # --- Input Handling ---
    def handle_event(self, event):
        """Central event handler dispatching to current state."""
        if self.state == STATE_MENU:
            self._handle_menu_event(event)
        elif self.state == STATE_PLAYING:
            self._handle_playing_event(event)
        elif self.state == STATE_GAME_OVER:
            self._handle_game_over_event(event)

    def _handle_menu_event(self, event):
        # Keyboard
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.restart()
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

        # Mouse click
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.start_button_rect.collidepoint(event.pos):
                self.restart()
            elif self.quit_button_rect.collidepoint(event.pos):
                pygame.quit()
                sys.exit()

        # Touch tap (for Android)
        if event.type == pygame.FINGERDOWN:
            self.touch_start_pos = (event.x * SCREEN_W, event.y * SCREEN_H)
        if event.type == pygame.FINGERUP:
            tap_pos = (event.x * SCREEN_W, event.y * SCREEN_H)
            if self.start_button_rect.collidepoint(tap_pos):
                self.restart()
            elif self.quit_button_rect.collidepoint(tap_pos):
                pygame.quit()
                sys.exit()

    def _handle_playing_event(self, event):
        # Keyboard
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                if self.snake.direction.y != 1:
                    self.snake.direction = Vector2(0, -1)
            elif event.key == pygame.K_DOWN:
                if self.snake.direction.y != -1:
                    self.snake.direction = Vector2(0, 1)
            elif event.key == pygame.K_RIGHT:
                if self.snake.direction.x != -1:
                    self.snake.direction = Vector2(1, 0)
            elif event.key == pygame.K_LEFT:
                if self.snake.direction.x != 1:
                    self.snake.direction = Vector2(-1, 0)

        # Touch swipe (for Android)
        if event.type == pygame.FINGERDOWN:
            self.touch_start_pos = (event.x * SCREEN_W, event.y * SCREEN_H)
        if event.type == pygame.FINGERUP:
            if self.touch_start_pos is not None:
                end_pos = (event.x * SCREEN_W, event.y * SCREEN_H)
                new_dir = self.handle_swipe(self.touch_start_pos, end_pos)
                self.try_set_direction(new_dir)
                self.touch_start_pos = None

    def _handle_game_over_event(self, event):
        # Keyboard
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.restart()
            elif event.key == pygame.K_ESCAPE:
                self.go_to_menu()

        # Mouse click
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.restart_button_rect.collidepoint(event.pos):
                self.restart()
            elif self.menu_button_rect.collidepoint(event.pos):
                self.go_to_menu()

        # Touch tap (for Android)
        if event.type == pygame.FINGERDOWN:
            self.touch_start_pos = (event.x * SCREEN_W, event.y * SCREEN_H)
        if event.type == pygame.FINGERUP:
            tap_pos = (event.x * SCREEN_W, event.y * SCREEN_H)
            if self.restart_button_rect.collidepoint(tap_pos):
                self.restart()
            elif self.menu_button_rect.collidepoint(tap_pos):
                self.go_to_menu()


# --- Timer Event ---
SCREEN_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SCREEN_UPDATE, 150)

# --- Create Game Instance ---
main_game = MAIN()

# --- Delta Time ---
dt = 0

# --- Main Game Loop ---
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == SCREEN_UPDATE and main_game.state == STATE_PLAYING:
            main_game.update(dt)
            dt = 0

        main_game.handle_event(event)

    # --- Draw ---
    screen.fill((175, 215, 70))

    if main_game.state == STATE_MENU:
        main_game.draw_menu()
    elif main_game.state == STATE_PLAYING:
        main_game.draw_elements()
    elif main_game.state == STATE_GAME_OVER:
        main_game.draw_elements()
        main_game.draw_game_over()

    pygame.display.update()
    dt += clock.tick(60) / 1000.0
