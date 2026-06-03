import pgzrun
import random

WIDTH = 600
HEIGHT = 400

# Player
player_x = WIDTH // 2
player_y = HEIGHT - 30

# Falling object
obj_x = random.randint(20, WIDTH - 20)
obj_y = 0

score = 0
game_over = False


def draw():
    screen.clear()
    screen.fill((0, 0, 0))

    if game_over:
        screen.draw.text("GAME OVER", center=(WIDTH // 2, HEIGHT // 2), fontsize=50, color="red")
        screen.draw.text(f"Score: {score}", center=(WIDTH // 2, HEIGHT // 2 + 50), fontsize=30, color="white")
    else:
        # Player
        screen.draw.filled_rect(Rect((player_x - 30, player_y - 10), (60, 20)), "blue")
        # Object
        screen.draw.filled_circle((obj_x, obj_y), 10, "yellow")
        # Score
        screen.draw.text(f"Score: {score}", (10, 10), fontsize=30, color="white")


def update():
    global player_x, obj_y, obj_x, score, game_over

    if game_over:
        return

    # Player movement
    if keyboard.left and player_x > 30:
        player_x -= 5
    if keyboard.right and player_x < WIDTH - 30:
        player_x += 5

    # Object falling
    obj_y += 4

    # Collision check
    if abs(player_x - obj_x) < 40 and abs(player_y - obj_y) < 20:
        score += 1
        obj_y = 0
        obj_x = random.randint(20, WIDTH - 20)

    # Game over
    if obj_y > HEIGHT:
        game_over = True


def on_key_down(key):
    global game_over, score, player_x, obj_x, obj_y

    if key == keys.SPACE and game_over:
        # Reset game
        game_over = False
        score = 0
        player_x = WIDTH // 2
        obj_x = random.randint(20, WIDTH - 20)
        obj_y = 0


# Start the game
pgzrun.go()