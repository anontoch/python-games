import pygame, random

# Setup
pygame.init()
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()
player = pygame.Rect(375, 500, 50, 50)
bullets, enemies = [], []
score = 0

while True:
    screen.fill((10, 10, 20))  # Clear screen (Dark Blue)

    # 1. Inputs
    for event in pygame.event.get():
        if event.type == pygame.QUIT: exit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            bullets.append(pygame.Rect(player.centerx - 5, player.y, 10, 20))

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and player.x > 0: player.x -= 8
    if keys[pygame.K_RIGHT] and player.x < 750: player.x += 8

    # 2. Game Logic
    if random.randint(1, 60) == 1:  # Spawn enemy
        enemies.append(pygame.Rect(random.randint(0, 750), -50, 50, 50))

    for b in bullets[:]:  # Move Bullets
        b.y -= 10
        pygame.draw.rect(screen, (255, 255, 0), b)  # Yellow Bullets
        if b.y < 0: bullets.remove(b)

    for e in enemies[:]:  # Move Enemies
        e.y += 4
        pygame.draw.rect(screen, (255, 50, 50), e)  # Red Enemies

        if e.colliderect(player):  # Player Hit
            print(f"GAME OVER! Final Score: {score}");
            exit()

        for b in bullets[:]:  # Bullet Hit Enemy
            if e.colliderect(b):
                bullets.remove(b);
                enemies.remove(e)
                score += 100
                break

    # 3. Draw Player & UI
    pygame.draw.rect(screen, (50, 200, 255), player)  # Blue Player
    pygame.display.set_caption(f"Neon Defender | Score: {score}")
    pygame.display.flip()
    clock.tick(60)
