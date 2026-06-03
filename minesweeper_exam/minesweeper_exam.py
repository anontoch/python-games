import pgzrun
import time
import math
from random import randint, choice

# Game constants
WIDTH = 600
HEIGHT = 700
CELL_SIZE = 35
GRID_WIDTH = 16
GRID_HEIGHT = 16
MINE_COUNT = 40

# Colors
BG_COLOR = (40, 44, 52)
GRID_COLOR = (86, 98, 114)
REVEALED_COLOR = (134, 142, 150)
FLAG_COLOR = (230, 107, 123)
TEXT_COLOR = (241, 250, 238)
NUM_COLORS = [
    (65, 105, 225),  # 1 - Royal Blue
    (60, 179, 113),  # 2 - Medium Sea Green
    (220, 20, 60),  # 3 - Crimson
    (138, 43, 226),  # 4 - Blue Violet
    (178, 34, 34),  # 5 - Fire Brick
    (0, 139, 139),  # 6 - Dark Cyan
    (47, 79, 79),  # 7 - Dark Slate Gray
    (105, 105, 105)  # 8 - Dim Gray
]


# Explosion particle class
class Particle:
    def __init__(self, x, y, color=(255, 100, 0)):
        self.x = x
        self.y = y
        self.color = color
        self.size = randint(2, 6)
        self.speed_x = randint(-5, 5)
        self.speed_y = randint(-5, 5)
        self.life = 30
        self.gravity = 0.1
        self.alpha = 255

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.speed_y += self.gravity
        self.life -= 1
        self.alpha = int(255 * (self.life / 30))
        return self.life > 0

    def draw(self):
        screen.draw.filled_circle((self.x, self.y), self.size, self.color)


# Game state
class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.neighbor_mines = 0
        self.shake_timer = 0
        self.explosion_particles = []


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
        self.shake_intensity = 0
        self.shake_offset = (0, 0)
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

    def create_explosion(self, x, y):
        """Create explosion particles at cell position"""
        grid_left = (WIDTH - GRID_WIDTH * CELL_SIZE) // 2
        grid_top = 150
        cell_x = grid_left + x * CELL_SIZE + CELL_SIZE // 2 + self.shake_offset[0]
        cell_y = grid_top + y * CELL_SIZE + CELL_SIZE // 2 + self.shake_offset[1]

        # Create particles in a circular pattern
        for i in range(20):
            angle = (i / 20) * 2 * math.pi
            speed = randint(3, 8)
            color = choice([(255, 100, 0), (255, 150, 0), (255, 200, 0), (255, 50, 0)])
            particle = Particle(cell_x, cell_y, color)
            particle.speed_x = math.cos(angle) * speed
            particle.speed_y = math.sin(angle) * speed
            self.grid[y][x].explosion_particles.append(particle)

    def create_chain_explosion(self, x, y, delay=0):
        """Create a chain reaction of explosions"""
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT:
                    cell = self.grid[ny][nx]
                    if cell.is_mine and not cell.is_revealed:
                        cell.is_revealed = True
                        self.shake_intensity = 15
                        # Schedule chain explosion
                        if delay == 0:
                            self.create_explosion(nx, ny)
                            self.create_chain_explosion(nx, ny, 0.3)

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
            self.shake_intensity = 30
            self.create_explosion(x, y)
            self.create_chain_explosion(x, y)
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
            cell.shake_timer = 10  # Small visual feedback

    def reveal_all_mines(self):
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                cell = self.grid[y][x]
                if cell.is_mine:
                    cell.is_revealed = True

    def update_particles(self):
        """Update all explosion particles"""
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                cell = self.grid[y][x]
                cell.explosion_particles = [p for p in cell.explosion_particles if p.update()]

    def update_shake(self):
        """Update screen shake effect"""
        if self.shake_intensity > 0:
            self.shake_offset = (randint(-self.shake_intensity, self.shake_intensity),
                                 randint(-self.shake_intensity, self.shake_intensity))
            self.shake_intensity = max(0, self.shake_intensity - 1)
        else:
            self.shake_offset = (0, 0)

    def reset(self):
        self.__init__()


# Create game instance
game = Game()


def draw_mine(x, y, size):
    """Draw a mine with detailed graphics"""
    center_x = x + size // 2
    center_y = y + size // 2
    radius = size // 3

    # Mine body (dark gray)
    screen.draw.filled_circle((center_x, center_y), radius, (60, 60, 60))
    screen.draw.circle((center_x, center_y), radius, (30, 30, 30))

    # Mine spikes
    for i in range(8):
        angle = (i / 8) * 2 * math.pi
        spike_x = center_x + math.cos(angle) * radius * 1.3
        spike_y = center_y + math.sin(angle) * radius * 1.3
        spike_length = size // 5
        end_x = center_x + math.cos(angle) * (radius * 1.3 + spike_length)
        end_y = center_y + math.sin(angle) * (radius * 1.3 + spike_length)

        screen.draw.line((spike_x, spike_y), (end_x, end_y), (80, 80, 80))

    # Mine top light reflection
    screen.draw.filled_circle((center_x - 2, center_y - 2), radius // 3, (100, 100, 100))


def draw_flag(x, y, size):
    """Draw a flag with pole"""
    center_x = x + size // 2
    center_y = y + size // 2

    # Flag pole
    pole_color = (180, 180, 180)
    screen.draw.line(
        (center_x - 4, center_y - 10),
        (center_x - 4, center_y + 10),
        pole_color
    )

    # Flag cloth
    flag_color = FLAG_COLOR
    screen.draw.filled_triangle(
        (center_x - 4, center_y - 10),
        (center_x + 8, center_y - 3),
        (center_x - 4, center_y + 4),
        flag_color
    )

    # Flag details
    screen.draw.line(
        (center_x - 4, center_y - 10),
        (center_x + 8, center_y - 3),
        (255, 255, 255)
    )
    screen.draw.line(
        (center_x - 4, center_y + 4),
        (center_x + 8, center_y - 3),
        (255, 255, 255)
    )


def draw():
    # Apply screen shake offset
    screen_offset = game.shake_offset

    screen.fill(BG_COLOR)

    # Draw title with simple animation
    title = "MINEFIELD MASTER"
    screen.draw.text(
        title,
        center=(WIDTH // 2 + screen_offset[0], 40 + screen_offset[1]),
        fontsize=36,
        color=TEXT_COLOR
    )

    # Draw game info panel
    info_bg = Rect((20 + screen_offset[0], 80 + screen_offset[1]), (WIDTH - 40, 60))
    screen.draw.filled_rect(info_bg, (60, 70, 90))
    screen.draw.rect(info_bg, (100, 110, 140))

    # Draw mine counter
    mines_remaining = MINE_COUNT - game.flags_placed
    screen.draw.text(
        f"MINES: {mines_remaining}",
        topleft=(40 + screen_offset[0], 95 + screen_offset[1]),
        fontsize=30,
        color=TEXT_COLOR
    )

    # Draw timer
    if not game.first_click and not game.game_over:
        game.elapsed_time = int(time.time() - game.start_time)

    timer_color = (100, 255, 100) if game.game_won else TEXT_COLOR
    screen.draw.text(
        f"TIME: {game.elapsed_time}s",
        topright=(WIDTH - 40 + screen_offset[0], 95 + screen_offset[1]),
        fontsize=30,
        color=timer_color
    )

    # Calculate grid position (centered)
    grid_left = (WIDTH - GRID_WIDTH * CELL_SIZE) // 2 + screen_offset[0]
    grid_top = 150 + screen_offset[1]

    # Draw grid background with shadow
    screen.draw.filled_rect(
        Rect((grid_left - 8, grid_top - 8),
             (GRID_WIDTH * CELL_SIZE + 16, GRID_HEIGHT * CELL_SIZE + 16)),
        (30, 35, 42)
    )

    # Draw grid with bevel effect
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            cell = game.grid[y][x]
            cell_x = grid_left + x * CELL_SIZE
            cell_y = grid_top + y * CELL_SIZE

            # Draw cell with 3D effect
            if not cell.is_revealed:
                # Raised cell effect
                screen.draw.filled_rect(
                    Rect((cell_x, cell_y), (CELL_SIZE, CELL_SIZE)),
                    GRID_COLOR
                )

                # Top and left highlight
                screen.draw.line((cell_x, cell_y), (cell_x + CELL_SIZE, cell_y), (200, 210, 220))
                screen.draw.line((cell_x, cell_y), (cell_x, cell_y + CELL_SIZE), (200, 210, 220))

                # Bottom and right shadow
                screen.draw.line((cell_x, cell_y + CELL_SIZE),
                                 (cell_x + CELL_SIZE, cell_y + CELL_SIZE), (60, 70, 80))
                screen.draw.line((cell_x + CELL_SIZE, cell_y),
                                 (cell_x + CELL_SIZE, cell_y + CELL_SIZE), (60, 70, 80))
            else:
                # Flat revealed cell
                screen.draw.filled_rect(
                    Rect((cell_x, cell_y), (CELL_SIZE, CELL_SIZE)),
                    REVEALED_COLOR
                )

            # Draw cell content
            if cell.is_revealed:
                if cell.is_mine:
                    draw_mine(cell_x, cell_y, CELL_SIZE)
                elif cell.neighbor_mines > 0:
                    # Draw number with shadow
                    screen.draw.text(
                        str(cell.neighbor_mines),
                        center=(cell_x + CELL_SIZE // 2 + 1, cell_y + CELL_SIZE // 2 + 1),
                        fontsize=22,
                        color=(20, 20, 20)
                    )
                    screen.draw.text(
                        str(cell.neighbor_mines),
                        center=(cell_x + CELL_SIZE // 2, cell_y + CELL_SIZE // 2),
                        fontsize=22,
                        color=NUM_COLORS[cell.neighbor_mines - 1]
                    )
            elif cell.is_flagged:
                draw_flag(cell_x, cell_y, CELL_SIZE)

            # Draw cell border
            screen.draw.rect(Rect((cell_x, cell_y), (CELL_SIZE, CELL_SIZE)), (40, 45, 60))

    # Draw explosion particles
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            for particle in game.grid[y][x].explosion_particles:
                particle.draw()

    # Draw instructions
    screen.draw.text(
        "LEFT CLICK: Reveal | RIGHT CLICK: Flag",
        center=(WIDTH // 2 + screen_offset[0], HEIGHT - 40 + screen_offset[1]),
        fontsize=18,
        color=(200, 200, 220)
    )

    # Draw game over message
    if game.game_over:
        # Dark overlay
        overlay = Rect((0, 0), (WIDTH, HEIGHT))
        screen.draw.filled_rect(overlay, (0, 0, 0, 180))

        # Result box
        result_box = Rect((WIDTH // 2 - 200, HEIGHT // 2 - 100), (400, 200))
        screen.draw.filled_rect(result_box, (40, 44, 52))
        screen.draw.rect(result_box, (100, 110, 140))

        # Message
        if game.game_won:
            message = "VICTORY!"
            submessage = "All mines cleared!"
            color = (100, 255, 100)
            emoji = "🎉"
        else:
            message = "GAME OVER"
            submessage = "You hit a mine!"
            color = (255, 100, 100)
            emoji = "💥"

        screen.draw.text(
            f"{emoji} {message} {emoji}",
            center=(WIDTH // 2 + screen_offset[0], HEIGHT // 2 - 40 + screen_offset[1]),
            fontsize=48,
            color=color
        )

        screen.draw.text(
            submessage,
            center=(WIDTH // 2 + screen_offset[0], HEIGHT // 2 + 10 + screen_offset[1]),
            fontsize=24,
            color=TEXT_COLOR
        )

        screen.draw.text(
            f"Time: {game.elapsed_time}s | Score: {game.cells_revealed * 10}",
            center=(WIDTH // 2 + screen_offset[0], HEIGHT // 2 + 50 + screen_offset[1]),
            fontsize=20,
            color=(200, 200, 220)
        )

        # Restart instruction
        screen.draw.text(
            "Press R to restart or ESC to quit",
            center=(WIDTH // 2 + screen_offset[0], HEIGHT // 2 + 90 + screen_offset[1]),
            fontsize=18,
            color=(180, 180, 200)
        )


def update():
    # Update game effects
    game.update_particles()
    game.update_shake()

    # Update visual feedback timers
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            if game.grid[y][x].shake_timer > 0:
                game.grid[y][x].shake_timer -= 1


def on_mouse_down(pos, button):
    if game.game_over:
        return

    # Calculate grid position
    grid_left = (WIDTH - GRID_WIDTH * CELL_SIZE) // 2
    grid_top = 150

    # Check if click is within grid
    x, y = pos
    if (grid_left <= x < grid_left + GRID_WIDTH * CELL_SIZE and
            grid_top <= y < grid_top + GRID_HEIGHT * CELL_SIZE):

        # Convert to grid coordinates
        grid_x = (x - grid_left) // CELL_SIZE
        grid_y = (y - grid_top) // CELL_SIZE

        # Handle click
        if button == mouse.LEFT:
            game.reveal_cell(grid_x, grid_y)
        elif button == mouse.RIGHT:
            game.toggle_flag(grid_x, grid_y)


def on_key_down(key):
    # Reset game when R is pressed
    if key == keys.R:
        game.reset()
    # Quit game when ESC is pressed
    elif key == keys.ESCAPE:
        exit()


# Run the game
pgzrun.go()