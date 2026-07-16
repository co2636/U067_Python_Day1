import pygame
import random
import os  # 파일 존재 여부 확인을 위해 추가

# 초기화
pygame.init()
pygame.mixer.init() # 소리 출력을 위한 믹서 초기화

# 게임 화면 설정
CELL_SIZE = 30
COLS, ROWS = 10, 20

# 미리보기 영역(왼쪽)을 위해 가로 크기를 확장
SIDE_PANEL_WIDTH = CELL_SIZE * 6
GAME_WIDTH = CELL_SIZE * COLS
WIDTH = GAME_WIDTH + SIDE_PANEL_WIDTH
HEIGHT = CELL_SIZE * ROWS
FPS = 60

# 색상 정의
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (50, 50, 50)
YELLOW = (255, 255, 0)
COLORS = [
    (0, 0, 0),
    (0, 255, 255),    # I
    (255, 255, 0),    # O
    (128, 0, 128),    # T
    (0, 255, 0),      # S
    (255, 0, 0),      # Z
    (0, 0, 255),      # J
    (255, 165, 0)     # L
]

SHAPES = [
    [[1, 1, 1, 1]],
    [[2, 2], [2, 2]],
    [[0, 3, 0], [3, 3, 3]],
    [[0, 4, 4], [4, 4, 0]],
    [[5, 5, 0], [0, 5, 5]],
    [[6, 0, 0], [6, 6, 6]],
    [[0, 0, 7], [7, 7, 7]]
]

class Tetris:
    def __init__(self):
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.game_over = False
        self.score = 0
        
        # 다음 블록을 미리 생성
        self.next_shape = random.choice(SHAPES)
        self.next_color = SHAPES.index(self.next_shape) + 1
        
        self.new_piece()

    def new_piece(self):
        self.current_shape = self.next_shape
        self.current_color = self.next_color
        
        self.next_shape = random.choice(SHAPES)
        self.next_color = SHAPES.index(self.next_shape) + 1
        
        self.current_x = COLS // 2 - len(self.current_shape[0]) // 2
        self.current_y = 0

        if self.check_collision(self.current_x, self.current_y, self.current_shape):
            self.game_over = True
            # [변경] 게임 오버 시 배경 음악 정지
            pygame.mixer.music.stop()

    def check_collision(self, next_x, next_y, shape):
        for r, row in enumerate(shape):
            for c, val in enumerate(row):
                if val:
                    grid_x, grid_y = next_x + c, next_y + r
                    if grid_x < 0 or grid_x >= COLS or grid_y >= ROWS:
                        return True
                    if grid_y >= 0 and self.grid[grid_y][grid_x]:
                        return True
        return False

    def rotate_piece(self):
        rotated = [list(x) for x in zip(*self.current_shape[::-1])]
        if not self.check_collision(self.current_x, self.current_y, rotated):
            self.current_shape = rotated

    def move_sideways(self, dx):
        if not self.check_collision(self.current_x + dx, self.current_y, self.current_shape):
            self.current_x += dx

    def move_down(self):
        if not self.check_collision(self.current_x, self.current_y + 1, self.current_shape):
            self.current_y += 1
            return True
        self.lock_piece()
        return False

    def hard_drop(self):
        while not self.check_collision(self.current_x, self.current_y + 1, self.current_shape):
            self.current_y += 1
        self.lock_piece()

    def lock_piece(self):
        for r, row in enumerate(self.current_shape):
            for c, val in enumerate(row):
                if val:
                    self.grid[self.current_y + r][self.current_x + c] = self.current_color
        self.clear_lines()
        self.new_piece()

    def clear_lines(self):
        lines_to_clear = [r for r in range(ROWS) if all(self.grid[r])]
        for r in lines_to_clear:
            del self.grid[r]
            self.grid.insert(0, [0 for _ in range(COLS)])
            self.score += 100

    def draw(self, screen):
        pygame.draw.line(screen, WHITE, (SIDE_PANEL_WIDTH, 0), (SIDE_PANEL_WIDTH, HEIGHT), 2)

        for r in range(ROWS):
            for c in range(COLS):
                color_idx = self.grid[r][c]
                pygame.draw.rect(screen, COLORS[color_idx], 
                                 (SIDE_PANEL_WIDTH + c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1))

        if not self.game_over:
            for r, row in enumerate(self.current_shape):
                for c, val in enumerate(row):
                    if val:
                        pygame.draw.rect(screen, COLORS[self.current_color], 
                                         (SIDE_PANEL_WIDTH + (self.current_x + c) * CELL_SIZE, 
                                          (self.current_y + r) * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1))

        font = pygame.font.SysFont('malgungothic', 20)
        next_text = font.render("NEXT", True, WHITE)
        screen.blit(next_text, (20, 20))
        
        start_x = 30
        start_y = 60
        for r, row in enumerate(self.next_shape):
            for c, val in enumerate(row):
                if val:
                    pygame.draw.rect(screen, COLORS[self.next_color], 
                                     (start_x + c * CELL_SIZE, start_y + r * CELL_SIZE, CELL_SIZE - 1, CELL_SIZE - 1))

        score_text = font.render(f"SCORE: {self.score}", True, YELLOW)
        screen.blit(score_text, (WIDTH - score_text.get_width() - 20, 20))


def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris with BGM")
    clock = pygame.time.Clock()
    game = Tetris()
    
    # ----------------------------------------------------
    # [변경] 배경 음악 추가 영역
    # ----------------------------------------------------
    bgm_file = "bgm.mp3"
    if os.path.exists(bgm_file): # 폴더 내에 bgm.mp3 파일이 있는지 체크
        pygame.mixer.music.load(bgm_file)
        pygame.mixer.music.set_volume(0.3) # 볼륨 설정 (0.0 ~ 1.0) 너무 크지 않게 0.3 설정
        pygame.mixer.music.play(-1)        # -1은 무한 반복 재생을 의미합니다.
    else:
        print(f"경고: {bgm_file} 파일이 존재하지 않아 음악 없이 게임을 시작합니다.")
    # ----------------------------------------------------

    FALL_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(FALL_EVENT, 500)

    running = True
    while running:
        screen.fill(BLACK)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == FALL_EVENT and not game.game_over:
                game.move_down()
            elif event.type == pygame.KEYDOWN and not game.game_over:
                if event.key == pygame.K_LEFT:
                    game.move_sideways(-1)
                elif event.key == pygame.K_RIGHT:
                    game.move_sideways(1)
                elif event.key == pygame.K_UP:
                    game.rotate_piece()
                elif event.key == pygame.K_DOWN:
                    game.move_down()
                elif event.key == pygame.K_SPACE:
                    game.hard_drop()

        game.draw(screen)
        if game.game_over:
            font = pygame.font.SysFont('malgungothic', 30)
            text = font.render("GAME OVER", True, WHITE)
            screen.blit(text, (SIDE_PANEL_WIDTH + GAME_WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 20))
        pygame.display.flip()
        clock.tick(FPS)
        
    pygame.quit()

if __name__ == "__main__":
    main()