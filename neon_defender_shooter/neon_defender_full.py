import pygame
import random
import math
import sys

# --- CONFIGURATION ---
WIDTH, HEIGHT = 900, 700
FPS = 60

# Neon Color Palette
BLACK = (10, 10, 20)
WHITE = (255, 255, 255)
NEON_GREEN = (57, 255, 20)
NEON_RED = (255, 49, 49)
NEON_BLUE = (10, 186, 181)
NEON_PURPLE = (180, 0, 255)
NEON_YELLOW = (255, 255, 0)
NEON_CYAN = (0, 255, 255)

# --- SETUP ---
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("✨ Neon Defender - Ultimate Edition ✨")
clock = pygame.time.Clock()

# Load fonts
try:
    font = pygame.font.Font(None, 28)
    big_font = pygame.font.Font(None, 64)
    title_font = pygame.font.Font(None, 72)
except:
    font = pygame.font.SysFont("Arial", 24, bold=True)
    big_font = pygame.font.SysFont("Arial", 48, bold=True)
    title_font = pygame.font.SysFont("Arial", 72, bold=True)


# --- PARTICLE SYSTEM ---
class Particle:
    def __init__(self, x, y, color, velocity=None, size=None, lifetime=None):
        self.x = x
        self.y = y
        self.color = color
        self.size = size or random.randint(2, 6)
        self.vel_x = velocity[0] if velocity else random.uniform(-4, 4)
        self.vel_y = velocity[1] if velocity else random.uniform(-4, 4)
        self.lifetime = lifetime or random.randint(15, 30)
        self.max_lifetime = self.lifetime
        self.gravity = 0.1

    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += self.gravity
        self.lifetime -= 1
        return self.lifetime > 0

    def draw(self, surface):
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        if alpha > 0:
            glow_surf = pygame.Surface((self.size * 3, self.size * 3), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*self.color, alpha // 2),
                               (self.size * 1.5, self.size * 1.5), self.size * 1.5)
            surface.blit(glow_surf, (self.x - self.size * 1.5, self.y - self.size * 1.5))

            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)


# --- PLAYER CLASS ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Create player surface with alpha
        self.image = pygame.Surface((60, 50), pygame.SRCALPHA)

        # Draw spaceship with neon glow
        points = [(0, 40), (30, 0), (60, 40), (30, 30)]

        # Outer glow
        glow_surface = pygame.Surface((80, 70), pygame.SRCALPHA)
        pygame.draw.polygon(glow_surface, (*NEON_BLUE, 100),
                            [(10, 50), (40, 10), (70, 50), (40, 40)])
        self.image.blit(glow_surface, (-10, -10))

        # Main spaceship
        pygame.draw.polygon(self.image, NEON_BLUE, points)

        # Cockpit
        pygame.draw.circle(self.image, NEON_CYAN, (30, 15), 8)

        # Engine glow
        pygame.draw.polygon(self.image, NEON_YELLOW,
                            [(25, 40), (30, 50), (35, 40)])

        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH // 2, HEIGHT - 80)
        self.speed = 8
        self.health = 100
        self.shoot_cooldown = 0
        self.shoot_delay = 10  # frames
        self.invincible = 0
        self.last_shot = 0

    def update(self):
        # Handle input
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed

        # Diagonal speed adjustment
        if dx != 0 and dy != 0:
            dx *= 0.7071  # 1/sqrt(2)
            dy *= 0.7071

        # Update position with bounds checking
        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x + dx))
        self.rect.y = max(0, min(HEIGHT - self.rect.height, self.rect.y + dy))

        # Update cooldowns
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.invincible > 0:
            self.invincible -= 1

        # Auto-shoot if space is held
        if keys[pygame.K_SPACE] and self.shoot_cooldown == 0:
            self.shoot()

    def shoot(self):
        self.shoot_cooldown = self.shoot_delay
        self.last_shot = pygame.time.get_ticks()
        return [
            Bullet(self.rect.centerx - 15, self.rect.top, -10),
            Bullet(self.rect.centerx + 15, self.rect.top, -10)
        ]

    def take_damage(self, amount):
        if self.invincible == 0:
            self.health = max(0, self.health - amount)
            self.invincible = 30  # 0.5 seconds of invincibility
            return True
        return False


# --- BULLET CLASS ---
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed_y=-12):
        super().__init__()
        self.image = pygame.Surface((8, 20), pygame.SRCALPHA)

        # Draw bullet with glow
        pygame.draw.rect(self.image, NEON_YELLOW, (0, 0, 8, 20), border_radius=4)
        pygame.draw.rect(self.image, (255, 200, 100), (2, 2, 4, 16), border_radius=2)

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed_y = speed_y

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()


# --- ENEMY CLASSES ---
class Enemy(pygame.sprite.Sprite):
    def __init__(self, enemy_type=1):
        super().__init__()
        self.enemy_type = enemy_type
        self.size = random.randint(35, 55)
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)

        # Different enemy types
        if enemy_type == 1:  # Basic enemy
            color = NEON_RED
            pygame.draw.polygon(self.image, color,
                                [(self.size // 2, 0), (self.size, self.size), (0, self.size)])
        elif enemy_type == 2:  # Fast enemy
            color = NEON_PURPLE
            pygame.draw.rect(self.image, color, (0, 0, self.size, self.size // 2))
            pygame.draw.rect(self.image, color, (self.size // 4, self.size // 2, self.size // 2, self.size // 2))
        else:  # Tank enemy
            color = (255, 100, 100)
            pygame.draw.circle(self.image, color, (self.size // 2, self.size // 2), self.size // 2)
            pygame.draw.circle(self.image, (255, 150, 150), (self.size // 2, self.size // 2), self.size // 4)

        # Add glow
        glow = pygame.Surface((self.size + 10, self.size + 10), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, 100),
                           (self.size // 2 + 5, self.size // 2 + 5), self.size // 2 + 5)
        final_image = pygame.Surface((self.size + 10, self.size + 10), pygame.SRCALPHA)
        final_image.blit(glow, (0, 0))
        final_image.blit(self.image, (5, 5))
        self.image = final_image

        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(0, WIDTH - self.rect.width)
        self.rect.y = random.randrange(-150, -50)

        # Different speeds based on type
        if enemy_type == 1:
            self.speed_y = random.uniform(1.5, 3.5)
            self.speed_x = random.uniform(-1, 1)
            self.health = 1
        elif enemy_type == 2:
            self.speed_y = random.uniform(3, 5)
            self.speed_x = random.uniform(-1.5, 1.5)
            self.health = 1
        else:
            self.speed_y = random.uniform(0.5, 1.5)
            self.speed_x = random.uniform(-0.5, 0.5)
            self.health = 3

        self.last_move = pygame.time.get_ticks()
        self.move_delay = random.randint(1000, 3000)

    def update(self):
        current_time = pygame.time.get_ticks()

        # Random movement changes
        if current_time - self.last_move > self.move_delay:
            self.speed_x = random.uniform(-2, 2)
            self.last_move = current_time
            self.move_delay = random.randint(1000, 3000)

        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        # Bounce off walls
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.speed_x *= -1
            self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))

        # Remove if off screen
        if self.rect.top > HEIGHT + 50:
            self.kill()

    def take_damage(self):
        self.health -= 1
        return self.health <= 0


# --- POWERUP CLASS ---
class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, power_type):
        super().__init__()
        self.power_type = power_type  # "health", "speed", "rapid"
        self.size = 25

        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)

        colors = {
            "health": NEON_GREEN,
            "speed": NEON_CYAN,
            "rapid": NEON_YELLOW
        }
        color = colors[power_type]

        # Draw different shapes for different powerups
        if power_type == "health":
            pygame.draw.circle(self.image, color, (self.size // 2, self.size // 2), self.size // 2)
            pygame.draw.circle(self.image, (255, 255, 255), (self.size // 2, self.size // 2), self.size // 4)
        elif power_type == "speed":
            points = [(self.size // 2, 0), (self.size, self.size), (0, self.size)]
            pygame.draw.polygon(self.image, color, points)
        else:  # rapid fire
            pygame.draw.rect(self.image, color, (0, 0, self.size, self.size), border_radius=5)

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed_y = 2

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > HEIGHT:
            self.kill()


# --- STAR BACKGROUND ---
class Star:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(0.5, 2)
        self.size = random.randint(1, 3)
        self.color = (random.randint(150, 255), random.randint(150, 255), random.randint(150, 255))

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)
        # Add glow for larger stars
        if self.size > 1:
            glow_surf = pygame.Surface((self.size * 4, self.size * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*self.color, 50),
                               (self.size * 2, self.size * 2), self.size * 2)
            surface.blit(glow_surf, (int(self.x) - self.size * 2, int(self.y) - self.size * 2))


# --- UI FUNCTIONS ---
def draw_health_bar(surface, x, y, current, maximum, width=200, height=20):
    # Background
    pygame.draw.rect(surface, (50, 50, 50), (x, y, width, height), border_radius=height // 2)

    # Calculate health percentage
    ratio = current / maximum
    fill_width = max(0, int(width * ratio))

    if ratio > 0.6:
        color = NEON_GREEN
    elif ratio > 0.3:
        color = NEON_YELLOW
    else:
        color = NEON_RED

    # Health fill with gradient
    if fill_width > 0:
        pygame.draw.rect(surface, color, (x, y, fill_width, height), border_radius=height // 2)

        # Inner glow
        inner_height = height - 6
        inner_width = max(0, fill_width - 6)
        pygame.draw.rect(surface, (min(255, color[0] + 50), min(255, color[1] + 50), min(255, color[2] + 50)),
                         (x + 3, y + 3, inner_width, inner_height), border_radius=inner_height // 2)

    # Border
    pygame.draw.rect(surface, WHITE, (x, y, width, height), 2, border_radius=height // 2)

    # Health text
    health_text = font.render(f"{current}/{maximum}", True, WHITE)
    surface.blit(health_text, (x + width + 10, y))


def draw_button(surface, text, x, y, width, height, color, hover_color):
    mouse_pos = pygame.mouse.get_pos()
    clicked = pygame.mouse.get_pressed()[0]

    # Check if mouse is over button
    rect = pygame.Rect(x, y, width, height)
    is_hover = rect.collidepoint(mouse_pos)

    # Draw button with hover effect
    current_color = hover_color if is_hover else color
    pygame.draw.rect(surface, current_color, rect, border_radius=10)
    pygame.draw.rect(surface, WHITE, rect, 2, border_radius=10)

    # Draw text
    text_surf = font.render(text, True, WHITE)
    text_rect = text_surf.get_rect(center=rect.center)
    surface.blit(text_surf, text_rect)

    return is_hover and clicked


# --- GAME STATES ---
def show_main_menu():
    stars = [Star() for _ in range(100)]

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        # Update stars
        for star in stars:
            star.update()

        # Draw
        screen.fill(BLACK)

        # Draw stars
        for star in stars:
            star.draw(screen)

        # Draw title with glow effect
        title_text = "NEON DEFENDER"
        for i in range(3):
            offset = i * 2
            title = title_font.render(title_text, True,
                                      (NEON_BLUE[0] // (i + 1), NEON_BLUE[1] // (i + 1), NEON_BLUE[2] // (i + 1)))
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2 + offset,
                                HEIGHT // 4 - title.get_height() // 2 + offset))

        title = title_font.render(title_text, True, NEON_BLUE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 4 - title.get_height() // 2))

        # Draw menu options
        start_button = draw_button(screen, "START GAME [SPACE]",
                                   WIDTH // 2 - 150, HEIGHT // 2, 300, 50,
                                   NEON_GREEN, (100, 255, 100))

        draw_button(screen, "QUIT [ESC]",
                    WIDTH // 2 - 150, HEIGHT // 2 + 70, 300, 50,
                    NEON_RED, (255, 100, 100))

        # Draw controls
        controls = [
            "CONTROLS:",
            "WASD / Arrow Keys - Move",
            "Space - Auto Fire",
            "ESC - Quit"
        ]

        for i, line in enumerate(controls):
            text = font.render(line, True, NEON_CYAN if i == 0 else WHITE)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT - 150 + i * 30))

        # Draw high score
        try:
            with open("highscore.txt", "r") as f:
                high_score = int(f.read())
                hs_text = font.render(f"HIGH SCORE: {high_score}", True, NEON_YELLOW)
                screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, HEIGHT // 2 + 140))
        except:
            pass

        if start_button:
            return True

        pygame.display.flip()
        clock.tick(FPS)


def show_game_over(score):
    # Save high score
    try:
        with open("highscore.txt", "r") as f:
            high_score = int(f.read())
    except:
        high_score = 0

    if score > high_score:
        high_score = score
        with open("highscore.txt", "w") as f:
            f.write(str(score))

    particles = []
    for _ in range(50):
        particles.append(Particle(WIDTH // 2, HEIGHT // 2, NEON_RED))

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
                if event.key == pygame.K_ESCAPE:
                    return False

        # Update particles
        particles = [p for p in particles if p.update()]

        # Draw
        screen.fill(BLACK)

        # Draw particles
        for p in particles:
            p.draw(screen)

        # Game Over text
        game_over = big_font.render("GAME OVER", True, NEON_RED)
        screen.blit(game_over, (WIDTH // 2 - game_over.get_width() // 2, HEIGHT // 4))

        # Score
        score_text = font.render(f"SCORE: {score}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 30))

        # High Score
        hs_text = font.render(f"HIGH SCORE: {high_score}", True, NEON_YELLOW)
        screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, HEIGHT // 2 + 10))

        # Restart button
        restart = draw_button(screen, "PLAY AGAIN [SPACE]",
                              WIDTH // 2 - 150, HEIGHT // 2 + 80, 300, 50,
                              NEON_GREEN, (100, 255, 100))

        # Quit button
        quit_btn = draw_button(screen, "QUIT TO MENU [ESC]",
                               WIDTH // 2 - 150, HEIGHT // 2 + 150, 300, 50,
                               NEON_RED, (255, 100, 100))

        if restart:
            return True
        if quit_btn:
            return False

        pygame.display.flip()
        clock.tick(FPS)


# --- MAIN GAME LOOP ---
def game_loop():
    # Game groups
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    bullets = pygame.sprite.Group()
    powerups = pygame.sprite.Group()
    particles = []

    # Create player
    player = Player()
    all_sprites.add(player)

    # Create stars for background
    stars = [Star() for _ in range(150)]

    # Game variables
    score = 0
    wave = 1
    enemies_killed = 0
    last_spawn = pygame.time.get_ticks()
    spawn_delay = 1000  # Start with 1 second between spawns

    # Powerup timers
    rapid_fire_end = 0
    speed_boost_end = 0

    running = True
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return score
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # Spawn enemies
        current_time = pygame.time.get_ticks()
        if current_time - last_spawn > spawn_delay:
            # Increase difficulty based on wave
            enemy_type = 1
            if wave >= 3:
                enemy_type = random.choices([1, 2, 3], weights=[5, 3, 1])[0]
            elif wave >= 2:
                enemy_type = random.choices([1, 2], weights=[7, 3])[0]

            enemy = Enemy(enemy_type)
            all_sprites.add(enemy)
            enemies.add(enemy)
            last_spawn = current_time

            # Decrease spawn delay as game progresses
            spawn_delay = max(200, 1000 - (wave * 50))

        # Spawn powerups occasionally
        if random.random() < 0.005 and len(powerups) < 2:
            power_type = random.choice(["health", "speed", "rapid"])
            powerup = PowerUp(random.randint(50, WIDTH - 50), -20, power_type)
            all_sprites.add(powerup)
            powerups.add(powerup)

        # Update
        all_sprites.update()

        # Update particles
        particles = [p for p in particles if p.update()]

        # Update stars
        for star in stars:
            star.update()

        # Check bullet-enemy collisions
        for enemy in enemies:
            hits = pygame.sprite.spritecollide(enemy, bullets, True)
            if hits:
                if enemy.take_damage():
                    score += 50 * enemy.enemy_type
                    enemies_killed += 1

                    # Create explosion
                    for _ in range(15):
                        angle = random.uniform(0, math.pi * 2)
                        speed = random.uniform(1, 4)
                        vel = (math.cos(angle) * speed, math.sin(angle) * speed)
                        particles.append(Particle(enemy.rect.centerx, enemy.rect.centery,
                                                  NEON_RED, vel))

                    # Chance to drop powerup
                    if random.random() < 0.2:
                        power_type = random.choice(["health", "speed", "rapid"])
                        powerup = PowerUp(enemy.rect.centerx, enemy.rect.centery, power_type)
                        all_sprites.add(powerup)
                        powerups.add(powerup)

                    enemy.kill()
                else:
                    # Hit but not destroyed
                    for _ in range(5):
                        particles.append(Particle(enemy.rect.centerx, enemy.rect.centery,
                                                  NEON_YELLOW))

        # Check player-enemy collisions
        if player.invincible == 0:
            hits = pygame.sprite.spritecollide(player, enemies, True)
            for hit in hits:
                if player.take_damage(20):
                    # Create explosion
                    for _ in range(20):
                        angle = random.uniform(0, math.pi * 2)
                        speed = random.uniform(1, 5)
                        vel = (math.cos(angle) * speed, math.sin(angle) * speed)
                        particles.append(Particle(player.rect.centerx, player.rect.centery,
                                                  NEON_BLUE, vel))

        # Check powerup collisions
        powerup_hits = pygame.sprite.spritecollide(player, powerups, True)
        for powerup in powerup_hits:
            if powerup.power_type == "health":
                player.health = min(100, player.health + 30)
                color = NEON_GREEN
            elif powerup.power_type == "speed":
                player.speed = 12
                speed_boost_end = pygame.time.get_ticks() + 10000  # 10 seconds
                color = NEON_CYAN
            else:  # rapid fire
                player.shoot_delay = 5
                rapid_fire_end = pygame.time.get_ticks() + 10000  # 10 seconds
                color = NEON_YELLOW

            # Powerup collection effect
            for _ in range(15):
                angle = random.uniform(0, math.pi * 2)
                speed = random.uniform(1, 3)
                vel = (math.cos(angle) * speed, math.sin(angle) * speed)
                particles.append(Particle(powerup.rect.centerx, powerup.rect.centery,
                                          color, vel))

        # Check powerup expiration
        current_time = pygame.time.get_ticks()
        if current_time > speed_boost_end and player.speed > 8:
            player.speed = 8
        if current_time > rapid_fire_end and player.shoot_delay < 10:
            player.shoot_delay = 10

        # Auto-shoot logic
        if current_time - player.last_shot > 100 and player.shoot_cooldown == 0:
            new_bullets = player.shoot()
            for bullet in new_bullets:
                all_sprites.add(bullet)
                bullets.add(bullet)

        # Update wave
        wave = 1 + (score // 1000)

        # Check game over
        if player.health <= 0:
            return score

        # DRAW EVERYTHING
        screen.fill(BLACK)

        # Draw stars
        for star in stars:
            star.draw(screen)

        # Draw all sprites
        all_sprites.draw(screen)

        # Draw particles
        for p in particles:
            p.draw(screen)

        # Draw HUD
        # Health bar
        draw_health_bar(screen, 20, 20, player.health, 100)

        # Score
        score_text = font.render(f"SCORE: {score}", True, WHITE)
        screen.blit(score_text, (20, 50))

        # Wave
        wave_text = font.render(f"WAVE: {wave}", True, NEON_PURPLE)
        screen.blit(wave_text, (20, 80))

        # Enemies killed
        kills_text = font.render(f"KILLS: {enemies_killed}", True, NEON_RED)
        screen.blit(kills_text, (20, 110))

        # Powerup indicators
        y_pos = 150
        if current_time < speed_boost_end:
            speed_text = font.render("SPEED BOOST", True, NEON_CYAN)
            screen.blit(speed_text, (20, y_pos))
            y_pos += 30

        if current_time < rapid_fire_end:
            rapid_text = font.render("RAPID FIRE", True, NEON_YELLOW)
            screen.blit(rapid_text, (20, y_pos))

        # Draw player invincibility indicator
        if player.invincible > 0:
            inv_text = font.render("INVINCIBLE", True, NEON_BLUE)
            screen.blit(inv_text, (player.rect.centerx - inv_text.get_width() // 2,
                                   player.rect.top - 30))

        # Draw FPS
        fps_text = font.render(f"FPS: {int(clock.get_fps())}", True, (100, 100, 100))
        screen.blit(fps_text, (WIDTH - fps_text.get_width() - 20, 20))

        pygame.display.flip()
        clock.tick(FPS)

    return score


# --- MAIN PROGRAM ---
def main():
    pygame.display.set_icon(pygame.Surface((32, 32)))

    while True:
        # Show main menu
        if not show_main_menu():
            break

        # Run game
        score = game_loop()

        # Show game over screen
        if not show_game_over(score):
            break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()