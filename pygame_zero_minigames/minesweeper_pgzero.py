import pgzrun
import time
from random import randint

# Game constants
WIDTH = 500
HEIGHT = 600
CELL_SIZE = 30
GRID_WIDTH = 16
GRID_HEIGHT = 16
MINE_COUNT = 40

# Colors
BG_COLOR = (220, 220, 220)
GRID_COLOR = (180, 180, 180)
REVEALED_COLOR = (200, 200, 200)
FLAG_COLOR = (255, 100, 100)
MINE_COLOR = (50, 50, 50)
TEXT_COLOR = (20, 20, 20)
NUM_COLORS = [
    (0, 0, 255),  # 1 - Blue
    (0, 128, 0),  # 2 - Green
    (255, 0, 0),  # 3 - Red
    (0, 0, 128),  # 4 - Dark Blue
    (128, 0, 0),  # 5 - Dark Red
    (0, 128, 128),  # 6 - Teal
    (0, 0, 0),  # 7 - Black
    (128, 128, 128)  # 8 - Gray
]


# Game state
class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.neighbor_mines = 0


class Game:
    def __init__(self):
        self.grid = []
        self.game_over = False
        self.game_won = False
        self.first_click = True
        self.start_time = 0
        self.elapsed_time = 0
        self.flags_placed = 0
        self.cells_revealed = 0
        self.init_grid()

    def init_grid(self):
        # Create empty grid
        self.grid = []
        for y in range(GRID_HEIGHT):
            row = []
            for x in range(GRID_WIDTH):
                row.append(Cell(x, y))
            self.grid.append(row)

    def place_mines(self, safe_x, safe_y):
        # Place mines randomly, avoiding the safe cell and its neighbors
        mines_placed = 0
        safe_cells = []

        # Add safe cell and its neighbors to the safe list
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                nx, ny = safe_x + dx, safe_y + dy
                if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT:
                    safe_cells.append((nx, ny))

        # Place mines
        while mines_placed < MINE_COUNT:
            x = randint(0, GRID_WIDTH - 1)
            y = randint(0, GRID_HEIGHT - 1)

            # Check if this cell is safe and not already a mine
            if (x, y) not in safe_cells and not self.grid[y][x].is_mine:
                self.grid[y][x].is_mine = True
                mines_placed += 1

        # Calculate neighbor mine counts
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if not self.grid[y][x].is_mine:
                    self.grid[y][x].neighbor_mines = self.count_neighbor_mines(x, y)

    def count_neighbor_mines(self, x, y):
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT:
                    if self.grid[ny][nx].is_mine:
                        count += 1
        return count

    def reveal_cell(self, x, y):
        if not (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT):
            return

        cell = self.grid[y][x]

        if cell.is_revealed or cell.is_flagged or self.game_over:
            return

        # First click - place mines (ensuring first click is safe)
        if self.first_click:
            self.place_mines(x, y)
            self.first_click = False
            self.start_time = time.time()

        # Reveal the cell
        cell.is_revealed = True

        # Game over if it's a mine
        if cell.is_mine:
            self.game_over = True
            return

        self.cells_revealed += 1

        # If it's an empty cell (no neighboring mines), reveal neighbors
        if cell.neighbor_mines == 0:
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    if dx == 0 and dy == 0:
                        continue
                    self.reveal_cell(x + dx, y + dy)

        # Check for win
        total_cells = GRID_WIDTH * GRID_HEIGHT
        if self.cells_revealed == total_cells - MINE_COUNT:
            self.game_won = True
            self.game_over = True

    def toggle_flag(self, x, y):
        if not (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT):
            return

        cell = self.grid[y][x]

        if cell.is_revealed or self.game_over:
            return

        if cell.is_flagged:
            cell.is_flagged = False
            self.flags_placed -= 1
        else:
            cell.is_flagged = True
            self.flags_placed += 1

    def reveal_all_mines(self):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                cell = self.grid[y][x]
                if cell.is_mine:
                    cell.is_revealed = True

    def reset(self):
        self.__init__()


# Create game instance
game = Game()


def draw():
    screen.fill(BG_COLOR)

    # Draw title
    screen.draw.text(
        "MINE SWEEPER",
        center=(WIDTH // 2, 30),
        fontsize=40,
        color=TEXT_COLOR
    )

    # Draw game info
    screen.draw.text(
        f"Mines: {MINE_COUNT - game.flags_placed}",
        topleft=(20, 70),
        fontsize=30,
        color=TEXT_COLOR
    )

    # Draw timer
    if not game.first_click and not game.game_over:
        game.elapsed_time = int(time.time() - game.start_time)

    screen.draw.text(
        f"Time: {game.elapsed_time}s",
        topright=(WIDTH - 20, 70),
        fontsize=30,
        color=TEXT_COLOR
    )

    # Calculate grid position (centered)
    grid_left = (WIDTH - GRID_WIDTH * CELL_SIZE) // 2
    grid_top = 120

    # Draw grid background
    screen.draw.filled_rect(
        Rect((grid_left - 5, grid_top - 5),
             (GRID_WIDTH * CELL_SIZE + 10, GRID_HEIGHT * CELL_SIZE + 10)),
        GRID_COLOR
    )

    # Draw cells
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            cell = game.grid[y][x]
            cell_rect = Rect(
                (grid_left + x * CELL_SIZE, grid_top + y * CELL_SIZE),
                (CELL_SIZE - 1, CELL_SIZE - 1)
            )

            # Draw cell background
            if cell.is_revealed:
                screen.draw.filled_rect(cell_rect, REVEALED_COLOR)
            else:
                screen.draw.filled_rect(cell_rect, BG_COLOR)

            # Draw cell border
            screen.draw.rect(cell_rect, GRID_COLOR)

            # Draw cell content
            if cell.is_revealed:
                if cell.is_mine:
                    # Draw mine
                    center_x = cell_rect.x + CELL_SIZE // 2
                    center_y = cell_rect.y + CELL_SIZE // 2
                    radius = CELL_SIZE // 3
                    screen.draw.filled_circle((center_x, center_y), radius, MINE_COLOR)
                elif cell.neighbor_mines > 0:
                    # Draw number
                    screen.draw.text(
                        str(cell.neighbor_mines),
                        center=(cell_rect.x + CELL_SIZE // 2, cell_rect.y + CELL_SIZE // 2),
                        fontsize=20,
                        color=NUM_COLORS[cell.neighbor_mines - 1]
                    )
            elif cell.is_flagged:
                # Draw flag
                center_x = cell_rect.x + CELL_SIZE // 2
                center_y = cell_rect.y + CELL_SIZE // 2

                # Flag pole
                screen.draw.line(
                    (center_x - 3, center_y - 8),
                    (center_x - 3, center_y + 8),
                    FLAG_COLOR
                )

                # Flag
                screen.draw.filled_triangle(
                    (center_x - 3, center_y - 8),
                    (center_x + 8, center_y),
                    (center_x - 3, center_y + 8),
                    FLAG_COLOR
                )

    # Draw game over message
    if game.game_over:
        message = "YOU WIN!" if game.game_won else "GAME OVER!"
        color = (0, 180, 0) if game.game_won else (255, 0, 0)

        # Semi-transparent overlay
        overlay = Rect((0, 0), (WIDTH, HEIGHT))
        screen.draw.filled_rect(overlay, (0, 0, 0, 150))

        # Game over message
        screen.draw.text(
            message,
            center=(WIDTH // 2, HEIGHT // 2 - 30),
            fontsize=60,
            color=color
        )

        # Instructions to restart
        screen.draw.text(
            "Press R to restart",
            center=(WIDTH // 2, HEIGHT // 2 + 30),
            fontsize=30,
            color=(255, 255, 255)
        )

    # Draw instructions
    screen.draw.text(
        "Left-click: Reveal cell | Right-click: Place flag",
        center=(WIDTH // 2, HEIGHT - 30),
        fontsize=20,
        color=TEXT_COLOR
    )


def update():
    # Update the timer if game is active
    if not game.first_click and not game.game_over:
        game.elapsed_time = int(time.time() - game.start_time)


def on_mouse_down(pos, button):
    # Calculate grid position
    grid_left = (WIDTH - GRID_WIDTH * CELL_SIZE) // 2
    grid_top = 120

    # Check if click is within grid
    x, y = pos
    if (grid_left <= x < grid_left + GRID_WIDTH * CELL_SIZE and
            grid_top <= y < grid_top + GRID_HEIGHT * CELL_SIZE):

        # Convert to grid coordinates
        grid_x = (x - grid_left) // CELL_SIZE
        grid_y = (y - grid_top) // CELL_SIZE

        # Handle click
        if button == mouse.LEFT:
            if game.game_over and game.game_won:
                game.reveal_all_mines()
            else:
                game.reveal_cell(grid_x, grid_y)
        elif button == mouse.RIGHT:
            game.toggle_flag(grid_x, grid_y)


def on_key_down(key):
    # Reset game when R is pressed
    if key == keys.R:
        game.reset()


# Run the game
pgzrun.go()