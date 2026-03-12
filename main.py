import pygame
import sys
import math
import time
import logging

# ==========================================
# 日志配置
# ==========================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%main:%S"
)
logger = logging.getLogger("LifeGame")

# ==========================================
# 游戏常量与默认配置
# ==========================================
DEFAULT_WIDTH = 1800
DEFAULT_HEIGHT = 1000
CELL_SIZE = 20
FPS = 60                       # 基础帧率，确保平滑动画

# 时间相关
STEP_DURATION = 1.0            # 游戏每步自动演化的时间间隔(秒)
INTRO_ANIMATION_DURATION = 3.0 # 开屏字体动画的持续时间(秒)

# 颜色定义 (R, G, B)
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
# 网格线颜色基准与亮度波动映射
GRID_BASE_BRIGHTNESS = 10
GRID_PULSE_AMPLITUDE = 10

# 初始全局变量
WIDTH, HEIGHT = DEFAULT_WIDTH, DEFAULT_HEIGHT
COLS = WIDTH // CELL_SIZE
ROWS = HEIGHT // CELL_SIZE

# ==========================================
# 核心逻辑
# ==========================================

def create_grid(rows, cols):
    return [[0 for _ in range(cols)] for _ in range(rows)]

def resize_grid(old_grid, new_rows, new_cols):
    """
    调整网格大小保留已有数据
    """
    old_rows_count = len(old_grid)
    old_cols_count = len(old_grid[0]) if old_rows_count > 0 else 0
    new_grid = create_grid(new_rows, new_cols)
    
    r_limit = min(old_rows_count, new_rows)
    c_limit = min(old_cols_count, new_cols)
    for r in range(r_limit):
        for c in range(c_limit):
            new_grid[r][c] = old_grid[r][c]
    return new_grid

def draw_grid(surface, grid, pulse_factor=1.0, cell_alpha=1.0):
    surface.fill(COLOR_BLACK)
    
    # 用 max 和 min 确保颜色范围不会超出 0-255
    grid_brightness = max(0, min(255, int(GRID_BASE_BRIGHTNESS + GRID_PULSE_AMPLITUDE * pulse_factor)))
    pulse_color = (grid_brightness, grid_brightness, grid_brightness)
    
    # 动态细胞颜色以支持开屏动画
    cell_color_val = max(0, min(255, int(255 * cell_alpha)))
    cell_color = (cell_color_val, cell_color_val, cell_color_val)

    for r in range(ROWS):
        for c in range(COLS):
            # 如果是活细胞，画方块
            if grid[r][c] == 1:
                pygame.draw.rect(surface, cell_color, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))
            
            # 画呼吸/闪烁效果的网格线
            pygame.draw.rect(surface, pulse_color, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

def count_neighbors(grid, r, c):
    count = 0
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            # 采用环形边界处理越界问题
            nr = (r + dr) % ROWS
            nc = (c + dc) % COLS
            count += grid[nr][nc]
    return count

def update_grid(grid):
    new_grid = create_grid(ROWS, COLS)
    for r in range(ROWS):
        for c in range(COLS):
            neighbors = count_neighbors(grid, r, c)
            # 康托生命游戏核心规则
            if grid[r][c] == 1:
                if neighbors in (2, 3):
                    new_grid[r][c] = 1 # 存活
                else:
                    new_grid[r][c] = 0 # 死亡 (孤单或拥挤)
            else:
                if neighbors == 3:
                    new_grid[r][c] = 1 # 繁衍
    return new_grid

def generate_intro_grid():
    logger.info("Generating intro splash grid...")
    grid = create_grid(ROWS, COLS)
    
    # 像素字母表 (1 代表填充，0 代表空白)
    font = {
        'A': [" 1 ", "1 1", "111", "1 1", "1 1"],
        'B': ["11 ", "1 1", "11 ", "1 1", "11 "],
        'C': [" 11", "1  ", "1  ", "1  ", " 11"],
        'D': ["11 ", "1 1", "1 1", "1 1", "11 "],
        'E': ["111", "1  ", "11 ", "1  ", "111"],
        'F': ["111", "1  ", "11 ", "1  ", "1  "],
        'G': [" 11", "1  ", "1 1", "1 1", " 11"],
        'H': ["1 1", "1 1", "111", "1 1", "1 1"],
        'I': ["111", " 1 ", " 1 ", " 1 ", "111"],
        'J': ["  1", "  1", "  1", "1 1", " 1 "],
        'K': ["1 1", "11 ", "1  ", "11 ", "1 1"],
        'L': ["1  ", "1  ", "1  ", "1  ", "111"],
        'M': ["11111", "1 1 1", "1 1 1", "1   1", "1   1"],
        'N': ["1   1", "11  1", "1 1 1", "1  11", "1   1"],
        'O': [" 1 ", "1 1", "1 1", "1 1", " 1 "],
        'P': ["11 ", "1 1", "11 ", "1  ", "1  "],
        'Q': [" 1 ", "1 1", "1 1", " 11", "  1"],
        'R': ["11 ", "1 1", "11 ", "1 1", "1 1"],
        'S': [" 11", "1  ", " 1 ", "  1", "11 "],
        'T': ["111", " 1 ", " 1 ", " 1 ", " 1 "],
        'U': ["1 1", "1 1", "1 1", "1 1", " 11"],
        'V': ["1   1", "1   1", "1   1", " 1 1 ", "  1  "],
        'W': ["1   1", "1   1", "1 1 1", "11 11", "1   1"],
        'X': ["1 1", "1 1", " 1 ", "1 1", "1 1"],
        'Y': ["1 1", "1 1", " 1 ", " 1 ", " 1 "],
        'Z': ["111", "  1", " 1 ", "1  ", "111"],
        'a': ["   ", " 11", "1 1", "111", "1 1"],
        'b': ["1  ", "11 ", "1 1", "1 1", "11 "],
        'c': ["   ", " 11", "1  ", "1  ", " 11"],
        'd': ["  1", " 11", "1 1", "1 1", " 11"],
        'e': ["   ", " 1 ", "1 1", "11 ", " 11"],
        'f': [" 11", "1  ", "111", "1  ", "1  "],
        'g': ["   ", " 11", "1 1", " 11", "  1", "11 "],
        'h': ["1  ", "11 ", "1 1", "1 1", "1 1"],
        'i': ["1", " ", "1", "1", "1"],
        'j': ["  1", "   ", "  1", "  1", "1 1", " 1 "],
        'k': ["1  ", "1  ", "1 1", "11 ", "1 1"],
        'l': ["1", "1", "1", "1", "1"],
        'm': ["     ", "11 11", "1 1 1", "1 1 1", "1   1"],
        'n': ["   ", "11 ", "1 1", "1 1", "1 1"],
        'o': ["   ", " 1 ", "1 1", "1 1", " 1 "],
        'p': ["   ", "11 ", "1 1", "11 ", "1  ", "1  "],
        'q': ["   ", " 11", "1 1", " 11", "  1", "  1"],
        'r': ["   ", "11 ", "1  ", "1  ", "1  "],
        's': ["   ", " 11", "1  ", " 1 ", "11 "],
        't': [" 1 ", "111", " 1 ", " 1 ", "  1"],
        'u': ["   ", "1 1", "1 1", "1 1", " 11"],
        'v': ["   ", "1 1", "1 1", "1 1", " 1 "],
        'w': ["     ", "1   1", "1 1 1", "11 11", "1   1"],
        'x': ["   ", "1 1", " 1 ", " 1 ", "1 1"],
        'y': ["   ", "1 1", "1 1", " 11", "  1", "11 "],
        'z': ["   ", "111", "  1", " 1 ", "111"],
        '\'':["1", "1", " ", " ", " "],
        ',': [" ", " ", " ", "1", "1"],
        ' ': ["  ", "  ", "  ", "  ", "  "]
    }

    def draw_text(text, start_r, start_c):
        curr_c = start_c
        for char in text:
            if char in font:
                char_map = font[char]
                char_width = max(len(row) for row in char_map)
                for i, row in enumerate(char_map):
                    for j, val in enumerate(row):
                        if val == '1' and 0 <= start_r + i < ROWS and 0 <= curr_c + j < COLS:
                            grid[start_r + i][curr_c + j] = 1
                curr_c += char_width + 1 # 字母间距
            else:
                curr_c += 3 # 未知字符当做空格处理

    text1 = "Conway's Game of Life"
    text2 = "Click, Drag, Enter"
    
    width1 = sum(max(len(row) for row in font.get(c, ["   "])) + 1 for c in text1)
    width2 = sum(max(len(row) for row in font.get(c, ["   "])) + 1 for c in text2)
    
    start_c1 = (COLS - width1) // 2
    start_c2 = (COLS - width2) // 2
    
    start_r1 = ROWS // 2 - 6
    start_r2 = ROWS // 2 + 2
    
    draw_text(text1, start_r1, start_c1)
    draw_text(text2, start_r2, start_c2)
    
    return grid

# ==========================================
# 主循环
# ==========================================
def main():
    global WIDTH, HEIGHT, COLS, ROWS
    
    logger.info("Initializing Pygame...")
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Conway's Game of Life")
    clock = pygame.time.Clock()

    grid = generate_intro_grid()
    running = True
    playing = False               # 运行状态
    game_started = False          # 是否已经被用户干预或开始过
    is_fullscreen = False
    windowed_width, windowed_height = WIDTH, HEIGHT
    
    intro_start_time = time.time()
    last_step_time = time.time()

    mouse_down = False
    start_cell = None
    is_dragging = False

    logger.info("Game Loop Started. Awaiting user input.")

    while running:
        current_time = time.time()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                logger.info("Quit event received. Shutting down...")
                running = False
                
            elif event.type == pygame.VIDEORESIZE:
                if not is_fullscreen:
                    WIDTH, HEIGHT = event.w, event.h
                    windowed_width, windowed_height = WIDTH, HEIGHT
                    COLS, ROWS = max(1, WIDTH // CELL_SIZE), max(1, HEIGHT // CELL_SIZE)
                    
                    logger.info(f"Window resized to {WIDTH}x{HEIGHT}. Grid size: {COLS} cols x {ROWS} rows.")
                    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                    
                    if not game_started:
                        grid = generate_intro_grid()
                        intro_start_time = time.time()
                    else:
                        grid = resize_grid(grid, ROWS, COLS)
            
            # 鼠标控制
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # 左键按下
                    if not game_started:
                        logger.info("User interactions started (Left Click).")
                    game_started = True
                    mouse_down = True
                    start_cell = (event.pos[1] // CELL_SIZE, event.pos[0] // CELL_SIZE)
                    is_dragging = False
                    
                elif event.button == 3: # 右键直接清空屏幕
                    logger.info("Grid cleared via Right Click.")
                    game_started = True
                    playing = False
                    grid = create_grid(ROWS, COLS)

            elif event.type == pygame.MOUSEMOTION:
                if mouse_down:
                    r, c = event.pos[1] // CELL_SIZE, event.pos[0] // CELL_SIZE
                    if (r, c) != start_cell:
                        is_dragging = True
                        if 0 <= c < COLS and 0 <= r < ROWS:
                            grid[r][c] = 1
                        if start_cell:
                            sr, sc = start_cell
                            if 0 <= sc < COLS and 0 <= sr < ROWS:
                                grid[sr][sc] = 1
                                
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    if mouse_down and not is_dragging and start_cell:
                        sr, sc = start_cell
                        if 0 <= sc < COLS and 0 <= sr < ROWS:
                            grid[sr][sc] = 1 if grid[sr][sc] == 0 else 0
                    mouse_down = False
                    start_cell = None
                    is_dragging = False

            # 键盘控制
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or (event.key == pygame.K_w and (pygame.key.get_mods() & pygame.KMOD_CTRL)):
                    logger.info("Exit shortcut pressed. Shutting down...")
                    running = False
                    
                elif event.key == pygame.K_F11:
                    is_fullscreen = not is_fullscreen
                    if is_fullscreen:
                        logger.info("Entering fullscreen mode.")
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                        WIDTH, HEIGHT = screen.get_size()
                    else:
                        logger.info(f"Exiting fullscreen mode to {windowed_width}x{windowed_height}.")
                        WIDTH, HEIGHT = windowed_width, windowed_height
                        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                    
                    COLS, ROWS = max(1, WIDTH // CELL_SIZE), max(1, HEIGHT // CELL_SIZE)
                    
                    if not game_started:
                        grid = generate_intro_grid()
                        intro_start_time = time.time()
                    else:
                        grid = resize_grid(grid, ROWS, COLS)
                
                elif event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if not game_started:
                        logger.info("User interactions started (Keyboard).")
                    game_started = True
                    playing = not playing
                    logger.info(f"Simulation {'Resumed' if playing else 'Paused'}.")
                    if playing:
                        last_step_time = time.time()
                        
                elif event.key in (pygame.K_c, pygame.K_r, pygame.K_BACKSPACE, pygame.K_DELETE):
                    logger.info("Grid cleared via Keyboard shortcut.")
                    game_started = True
                    playing = False
                    grid = create_grid(ROWS, COLS) 

        # 演化与动画处理
        pulse_factor = 1.0
        if playing:
            time_since_last_step = current_time - last_step_time
            if time_since_last_step >= STEP_DURATION:
                grid = update_grid(grid)
                last_step_time = current_time
                time_since_last_step = 0.0
            
            # 计算呼吸动画因子 [0, 1] 周期变化
            progress = time_since_last_step / STEP_DURATION
            pulse_factor = 0.65 + 0.35 * math.sin(progress * math.pi * 2 - math.pi/2)

        # 开屏UI动画处理
        cell_alpha = 1.0
        if not game_started:
            intro_dt = current_time - intro_start_time
            if intro_dt < INTRO_ANIMATION_DURATION:
                progress = intro_dt / INTRO_ANIMATION_DURATION
                base_fade = progress
                flash_bump = math.sin(progress * math.pi) * 0.8
                cell_alpha = min(1.0, base_fade + flash_bump)
                
        # 绘制
        draw_grid(screen, grid, pulse_factor, cell_alpha)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
