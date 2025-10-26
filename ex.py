import pygame
import random
import os
import sys

pygame.init()

# --- Screen setup ---
WIDTH, HEIGHT = 600, 700
ROWS, COLS = 8, 8
CANDY_SIZE = WIDTH // COLS
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Candy Match Deluxe")

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
PURPLE = (160, 32, 240)
OLIVE_GREEN = (85, 107, 47)
DARK_PURPLE = (102, 0, 153)
YELLOW = (255, 255, 0)

# --- Fonts ---
TITLE_FONT = pygame.font.Font(None, 80)
MENU_FONT = pygame.font.Font(None, 50)
SMALL_FONT = pygame.font.Font(None, 35)

# --- Load Candy Images ---
def load_candy_images():
    colors = ["red", "blue", "green", "yellow", "purple", "orange"]
    images = {}
    for color in colors:
        jpg_path = os.path.join("assets", f"{color}.jpg")
        jpeg_path = os.path.join("assets", f"{color}.jpeg")
        if os.path.exists(jpg_path):
            path = jpg_path
        elif os.path.exists(jpeg_path):
            path = jpeg_path
        else:
            raise FileNotFoundError(f"Missing {color}.jpg or {color}.jpeg in assets folder")
        img = pygame.image.load(path)
        img = pygame.transform.scale(img, (CANDY_SIZE, CANDY_SIZE))
        images[color] = img
    return images

try:
    CANDY_IMAGES = load_candy_images()
except FileNotFoundError as e:
    print(e)
    pygame.quit()
    sys.exit()

CANDY_COLORS = list(CANDY_IMAGES.keys())

# --- Gradient Background ---
def draw_gradient(surface, color1, color2):
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))

# --- Splash Effect ---
def create_splash(particles, x, y):
    for _ in range(8):
        particles.append({
            "x": x, "y": y,
            "dx": random.uniform(-2, 2),
            "dy": random.uniform(-2, 2),
            "radius": random.randint(3, 5),
            "color": random.choice([WHITE, RED])
        })

def update_splash(particles):
    for p in particles[:]:
        pygame.draw.circle(SCREEN, p["color"], (int(p["x"]), int(p["y"])), int(p["radius"]))
        p["x"] += p["dx"]
        p["y"] += p["dy"]
        p["radius"] -= 0.2
        if p["radius"] <= 0:
            particles.remove(p)

# --- Main Menu ---
def main_menu():
    clock = pygame.time.Clock()
    selected_level = 1
    particles = []
    candy_flash_timer = 0

    while True:
        draw_gradient(SCREEN, (0, 128, 255), (0, 255, 128))  # Blue→Green gradient
        title = TITLE_FONT.render("Candy Match Deluxe", True, WHITE)
        SCREEN.blit(title, (WIDTH//2 - title.get_width()//2, 120))

        # Level display
        level_text = MENU_FONT.render(f"Selected Level: {selected_level}", True, WHITE)
        SCREEN.blit(level_text, (WIDTH//2 - level_text.get_width()//2, 350))
        info_text = SMALL_FONT.render("LEFT/RIGHT: Change | ENTER: Start | ESC: Exit", True, WHITE)
        SCREEN.blit(info_text, (WIDTH//2 - info_text.get_width()//2, 500))

        # Flashing candy at center
        candy_color = CANDY_COLORS[selected_level % len(CANDY_COLORS)]
        candy_x, candy_y = WIDTH//2 - CANDY_SIZE//2, 420
        SCREEN.blit(CANDY_IMAGES[candy_color], (candy_x, candy_y))
        pygame.draw.rect(SCREEN, RED, (candy_x, candy_y, CANDY_SIZE, CANDY_SIZE), 4)

        # Candy splash every 500ms
        if pygame.time.get_ticks() - candy_flash_timer > 500:
            create_splash(particles, candy_x + CANDY_SIZE//2, candy_y + CANDY_SIZE//2)
            candy_flash_timer = pygame.time.get_ticks()

        update_splash(particles)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected_level = max(1, selected_level - 1)
                elif event.key == pygame.K_RIGHT:
                    selected_level = min(4, selected_level + 1)
                elif event.key == pygame.K_RETURN:
                    return selected_level
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        clock.tick(60)

# --- Game Loop ---
def game_loop(level):
    board = [[random.choice(CANDY_COLORS) for _ in range(COLS)] for _ in range(ROWS)]
    clock = pygame.time.Clock()
    crack_effects = []
    score = 0
    time_limit = 60  # seconds
    start_time = pygame.time.get_ticks()
    selected = None  # currently selected candy

    while True:
        SCREEN.fill(BLACK)

        # --- Draw top UI strip ---
        for y in range(100):
            ratio = y / 100
            r = int(OLIVE_GREEN[0]*(1-ratio) + DARK_PURPLE[0]*ratio)
            g = int(OLIVE_GREEN[1]*(1-ratio) + DARK_PURPLE[1]*ratio)
            b = int(OLIVE_GREEN[2]*(1-ratio) + DARK_PURPLE[2]*ratio)
            pygame.draw.line(SCREEN, (r,g,b), (0,y), (WIDTH,y))

        # --- Timer, score, level ---
        elapsed_ms = pygame.time.get_ticks() - start_time
        elapsed_s = elapsed_ms // 1000
        remaining = max(0, time_limit - elapsed_s)
        SCREEN.blit(SMALL_FONT.render(f"⏰ Time: {remaining}s", True, WHITE), (20, 30))
        SCREEN.blit(SMALL_FONT.render(f"⭐ Score: {score}", True, YELLOW), (200, 30))
        SCREEN.blit(SMALL_FONT.render(f"🏆 Level: {level}", True, WHITE), (420, 30))

        # --- Draw candies ---
        for r in range(ROWS):
            for c in range(COLS):
                x, y = c*CANDY_SIZE, r*CANDY_SIZE + 100
                SCREEN.blit(CANDY_IMAGES[board[r][c]], (x, y))
                pygame.draw.rect(SCREEN, PURPLE, (x, y, CANDY_SIZE, CANDY_SIZE), 2)

        # --- Highlight selected candy ---
        if selected:
            r, c = selected
            pygame.draw.rect(SCREEN, RED, (c*CANDY_SIZE, r*CANDY_SIZE + 100, CANDY_SIZE, CANDY_SIZE), 4)

        # --- Process matches ---
        matches = []
        for r in range(ROWS):
            for c in range(COLS-2):
                if board[r][c] == board[r][c+1] == board[r][c+2]:
                    matches.extend([(r, c), (r, c+1), (r, c+2)])
        for c in range(COLS):
            for r in range(ROWS-2):
                if board[r][c] == board[r+1][c] == board[r+2][c]:
                    matches.extend([(r, c), (r+1, c), (r+2, c)])
        matches = list(set(matches))

        # Apply crack effect and refill
        for (r, c) in matches:
            x, y = c*CANDY_SIZE + CANDY_SIZE//2, r*CANDY_SIZE + 100 + CANDY_SIZE//2
            crack_effects.append({"pos": (x, y), "radius": 5})
            board[r][c] = random.choice(CANDY_COLORS)
            score += 10

        # Draw crack effects
        for crack in crack_effects[:]:
            pygame.draw.circle(SCREEN, WHITE, crack["pos"], crack["radius"], 2)
            crack["radius"] += 2
            if crack["radius"] > 30:
                crack_effects.remove(crack)

        pygame.display.flip()

        # --- Handle events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if my > 100:  # avoid clicking on top UI
                    c, r = mx // CANDY_SIZE, (my - 100) // CANDY_SIZE
                    if selected:
                        r1, c1 = selected
                        # swap only if adjacent
                        if abs(r - r1) + abs(c - c1) == 1:
                            board[r][c], board[r1][c1] = board[r1][c1], board[r][c]
                            # check if swap creates match
                            match_found = False
                            for i in range(ROWS):
                                for j in range(COLS-2):
                                    if board[i][j] == board[i][j+1] == board[i][j+2]:
                                        match_found = True
                            for j in range(COLS):
                                for i in range(ROWS-2):
                                    if board[i][j] == board[i+1][j] == board[i+2][j]:
                                        match_found = True
                            if not match_found:
                                # undo swap if no match
                                board[r][c], board[r1][c1] = board[r1][c1], board[r][c]
                        selected = None
                    else:
                        selected = (r, c)

        # --- Check time up ---
        if remaining <= 0:
            game_over_text = TITLE_FONT.render("⏳ Time Up!", True, RED)
            SCREEN.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2))
            pygame.display.flip()
            pygame.time.wait(3000)
            return  # exit game loop

        clock.tick(30)

# --- Run Game ---
if __name__ == "__main__":
    while True:
        level = main_menu()
        game_loop(level)
