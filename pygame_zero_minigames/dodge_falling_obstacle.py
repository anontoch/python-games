import pgzrun
import random

WIDTH = 600
HEIGHT = 400

# Player
player_x = 50
player_y = HEIGHT // 2

# Obstacle
obs_x = 300
obs_y = 0
obs_width = 50
obs_height = 100

player_speed = 5
obs_speed = 3
game_over = False
score = 0


def draw():
    screen.clear()
    screen.fill((200, 200, 200))

    if game_over:
        screen.draw.text("GAME OVER", center=(WIDTH // 2, HEIGHT // 2), fontsize=50, color="red")
        screen.draw.text(f"Score: {score}", center=(WIDTH // 2, HEIGHT // 2 + 50), fontsize=30, color="black")
    else:
        # Player rectangle
        screen.draw.filled_rect(Rect((player_x - 15, player_y - 15), (30, 30)), "blue")
        # Obstacle rectangle
        screen.draw.filled_rect(Rect((obs_x, obs_y), (obs_width, obs_height)), "green")
        # Score
        screen.draw.text(f"Score: {score}", (10, 10), fontsize=30, color="black")


def update():
    global player_x, player_y, obs_y, score, game_over, obs_x

    if game_over:
        return

    # Player movement
    if keyboard.left and player_x > 15:
        player_x -= player_speed
    if keyboard.right and player_x < WIDTH - 15:
        player_x += player_speed
    if keyboard.up and player_y > 15:
        player_y -= player_speed
    if keyboard.down and player_y < HEIGHT - 15:
        player_y += player_speed

    # Obstacle falling
    obs_y += obs_speed
    if obs_y > HEIGHT:
        obs_y = -obs_height
        obs_x = random.randint(0, WIDTH - obs_width)
        score += 1

    # Collision
    if (player_x + 15 > obs_x and player_x - 15 < obs_x + obs_width and
            player_y + 15 > obs_y and player_y - 15 < obs_y + obs_height):
        game_over = True


def on_key_down(key):
    global game_over, score, player_x, player_y, obs_x, obs_y

    if key == keys.SPACE and game_over:
        # Reset game
        game_over = False
        score = 0
        player_x = 50
        player_y = HEIGHT // 2
        obs_x = 300
        obs_y = 0


# Start the game
pgzrun.go()