import pgzrun
import random

# Game setup
WIDTH = 400
HEIGHT = 600

# Bird
bird_x = 100
bird_y = 300
bird_speed = 0
gravity = 0.5
flap = -8

# Pipes
pipes = []
pipe_width = 60
pipe_gap = 150
pipe_speed = 3

# Game
score = 0
playing = False
dead = False


def draw():
    # Background
    screen.fill((135, 206, 235))

    # Ground
    screen.draw.filled_rect(Rect((0, 550), (WIDTH, 50)), (222, 184, 135))

    # Pipes
    for pipe in pipes:
        # Top pipe
        screen.draw.filled_rect(Rect((pipe[0], 0), (pipe_width, pipe[1])), (0, 200, 0))
        # Bottom pipe
        screen.draw.filled_rect(Rect((pipe[0], pipe[1] + pipe_gap), (pipe_width, 600)), (0, 200, 0))

    # Bird
    screen.draw.filled_circle((bird_x, bird_y), 15, (255, 255, 0))

    # Score
    screen.draw.text(str(score), (WIDTH // 2, 20), fontsize=40, color="white")

    # Messages
    if not playing and not dead:
        screen.draw.text("PRESS SPACE", center=(WIDTH // 2, 300), fontsize=40, color="white")
    if dead:
        screen.draw.text("GAME OVER", center=(WIDTH // 2, 300), fontsize=50, color="red")


def update():
    # Declare which variables are global
    global bird_y, bird_speed, score, dead

    if not playing or dead:
        return

    # Move bird
    bird_speed += gravity
    bird_y += bird_speed

    # Move pipes
    for pipe in pipes:
        pipe[0] -= pipe_speed

    # Remove old pipes
    if pipes and pipes[0][0] < -pipe_width:
        pipes.pop(0)

    # Add new pipe
    if len(pipes) == 0 or pipes[-1][0] < WIDTH - 200:
        height = random.randint(100, 400)
        pipes.append([WIDTH, height, False])

    # Score
    for pipe in pipes:
        if pipe[0] + pipe_width < bird_x and not pipe[2]:
            score += 1
            pipe[2] = True

    # Collisions
    # Ground
    if bird_y > 535:
        dead = True

    # Ceiling
    if bird_y < 15:
        dead = True

    # Pipes
    for pipe in pipes:
        if bird_x + 15 > pipe[0] and bird_x - 15 < pipe[0] + pipe_width:
            if bird_y - 15 < pipe[1] or bird_y + 15 > pipe[1] + pipe_gap:
                dead = True


def on_key_down(key):
    # Declare which variables are global
    global bird_speed, playing, dead, score, bird_y, pipes

    if key == keys.SPACE:
        if dead:
            # Reset
            bird_y = 300
            bird_speed = 0
            score = 0
            pipes.clear()
            dead = False
            playing = True
        elif not playing:
            playing = True
            bird_speed = flap
        else:
            bird_speed = flap


# Run game
pgzrun.go()