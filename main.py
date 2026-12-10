import pygame
import pygame_gui
import math
import random
from sys import exit
from pathlib import Path


# window size
WIDTH = 1280
HEIGHT = 720
# Clock
FPS = 60
# Game running
game_running = True
# Map room
COLUMNS, ROWS = 10, 8
WALL = 80
SPEED = 450


# Game window
pygame.init()
pygame.display.set_caption('Cathedral Crashers')
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
manager = pygame_gui.UIManager((WIDTH, HEIGHT), "theme.json")
game_font = pygame.font.Font(None, 36)
small_game_font = pygame.font.Font(None, 28)

#GUI
Stamina_GUI = pygame_gui.elements.UIProgressBar(relative_rect= pygame.Rect((20, 40), (200, 25)), manager=manager, object_id = "#stamina_bar")
Health_GUI = pygame_gui.elements.UIProgressBar(relative_rect= pygame.Rect((20, 20), (200, 25)), manager = manager, object_id = "#health_bar")

#Score and survival
score = 0
time_alive = 0.0

# Loading assets
tile = pygame.image.load("assets/floor_vampire.png").convert()
player = pygame.image.load('assets/vampire.png')
TILEWIDTH, TILEHEIGHT = tile.get_size()

room = pygame.Rect(0, 0, COLUMNS * TILEWIDTH, ROWS * TILEHEIGHT)
inside = room.inflate(-2 * WALL, -2 * WALL)
camera = pygame.Rect(0, 0, WIDTH, HEIGHT)
angle = 0
HALF = 40

#player stats
stamina = 100
health = 100
player_speed = 120
sprint_speed = 200

#Player Conditions
moving = True
stamina_depleted = False
player_looking = ""

#Position (in the room, not on the screen)
player_pos = pygame.Vector2(room.center)

#Bullets
bullets = []
bullet_speed = 600
bullet_size = 12

class Bullet:
    def __init__(self, pos, direction):
        self.pos = pygame.Vector2(pos)
        self.direction = direction

    def update(self, dt):
        self.pos += self.direction * bullet_speed * dt

    def rect(self):
        rect = pygame.Rect(0, 0, bullet_size, bullet_size)
        rect.center = round(self.pos.x), round(self.pos.y)
        return rect

    def draw(self, camera):
        rect = pygame.Rect(0, 0, bullet_size, bullet_size)
        rect.center = (
            round(self.pos.x) - camera.left,
            round(self.pos.y) - camera.top,)
        pygame.draw.rect(screen, (255, 220, 120), rect)

#Enemies
enemies = []
enemy_size = 36
enemy_speed = 110
enemy_health = 2
enemy_damage = 10
enemy_damage_cooldown = 1.0
enemy_damage_timer = 0.0

def spawn_enemy():
    for i in range(100):
        angle = random.uniform(0, math.tau)
        distance = random.randint(180, 300)
        pos = player_pos + pygame.Vector2(
            math.cos(angle) * distance,
            math.sin(angle) * distance,
        )
        pos.x = max(inside.left + enemy_size, min(inside.right - enemy_size, pos.x))
        pos.y = max(inside.top + enemy_size, min(inside.bottom - enemy_size, pos.y))
        if pos.distance_to(player_pos) > 150:
            enemies.append({"pos": pos, "health": enemy_health})
            return
    fallback_pos = pygame.Vector2(player_pos)
    fallback_pos.x = max(
        inside.left + enemy_size,
        min(inside.right - enemy_size, fallback_pos.x + 220),
    )
    fallback_pos.y = max(
        inside.top + enemy_size,
        min(inside.bottom - enemy_size, fallback_pos.y),
    )
    enemies.append({"pos": fallback_pos, "health": enemy_health})

for i in range(5):
    spawn_enemy()

while game_running:
    dt = clock.tick(FPS) / 1000
    time_alive += dt
    enemy_damage_timer = max(0.0, enemy_damage_timer - dt)

    for event in pygame.event.get():
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                target = pygame.Vector2(event.pos) + camera.topleft
                if target != player_pos:
                    bullets.append(Bullet(player_pos, (target - player_pos).normalize()))
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
            game_running = False

        manager.process_events(event)

    manager.update(dt)


    # how far the floor is shifted: % wraps it back to 0 after each tile
    offset_x = -(round(player_pos.x) % TILEWIDTH)
    offset_y = -(round(player_pos.y) % TILEHEIGHT)

    # draw enough copies of the tile to cover the window
    for x in range(offset_x, WIDTH, TILEWIDTH):
        for y in range(offset_y, HEIGHT, TILEHEIGHT):
            screen.blit(tile, (x, y))

    #input and logic
    keys = pygame.key.get_pressed()
    direction = pygame.math.Vector2(0, 0)

    #Sprint and Stamina logic
    if stamina == 0:
        stamina_depleted = True
    else:
        stamina_depleted = False

    if keys[pygame.K_LSHIFT] and stamina_depleted == False and moving == True:
        if stamina > 0:
            stamina -= 40 * dt
            if stamina < 0:
                stamina = 0

        if player_speed < sprint_speed:
            player_speed += 500 * dt
            if player_speed > sprint_speed:
                player_speed = sprint_speed
    else:
        if stamina <= 100:
            stamina += 30 * dt
        if stamina > 100:
            stamina = 100
        if player_speed > 120:
            player_speed -= 1000 * dt
            if player_speed < 120:
                player_speed = 120
    #SET GUI PROGRESS
    if stamina_depleted == False:
        Stamina_GUI.set_current_progress(stamina)
    elif stamina_depleted == True:
        Stamina_GUI.set_current_progress((0))
    Health_GUI.set_current_progress(health)
    #Movement and direction
    if keys[pygame.K_d]:
        direction.x += 1
        player_looking = "right"
        moving = True
    if keys[pygame.K_a]:
        direction.x -= 1
        player_looking = "left"
        moving = True
    if keys[pygame.K_w]:
        direction.y -= 1
        player_looking = "up"
        moving = True
    if keys[pygame.K_s]:
        direction.y += 1
        player_looking = "down"
        moving = True
    if direction.length() == 0:
        moving = False
    if direction.length() > 0:
        direction = direction.normalize()
        angle = pygame.Vector2(0, 1).angle_to(direction)

    player_pos += direction * player_speed * dt
    #Move every bullet, then remove the ones that left the room
    for bullet in bullets:
        bullet.update(dt)
    bullets = [bullet for bullet in bullets if room.collidepoint(bullet.pos)]

    #Move enemies toward the player and let bullets damage them.
    for enemy in enemies:
        to_player = player_pos - enemy["pos"]
        if to_player.length() > 0:
            enemy["pos"] += to_player.normalize() * enemy_speed * dt
        enemy["pos"].x = max(
            inside.left + enemy_size // 2,
            min(inside.right - enemy_size // 2, enemy["pos"].x),
        )
        enemy["pos"].y = max(
            inside.top + enemy_size // 2,
            min(inside.bottom - enemy_size // 2, enemy["pos"].y),
        )

        enemy_rect = pygame.Rect(
            0, 0, enemy_size, enemy_size
        )
        enemy_rect.center = round(enemy["pos"].x), round(enemy["pos"].y)

        if enemy_damage_timer == 0:
            player_rect = pygame.Rect(
                0, 0, HALF * 2, HALF * 2
            )
            player_rect.center = round(player_pos.x), round(player_pos.y)
            if enemy_rect.colliderect(player_rect):
                health = max(0, health - enemy_damage)
                enemy_damage_timer = enemy_damage_cooldown

    remaining_bullets = []
    for bullet in bullets:
        bullet_hit = False
        for enemy in enemies:
            enemy_rect = pygame.Rect(
                0, 0, enemy_size, enemy_size
            )
            enemy_rect.center = round(enemy["pos"].x), round(enemy["pos"].y)
            if bullet.rect().colliderect(enemy_rect):
                enemy["health"] -= 1
                if enemy["health"] <= 0:
                    score += 100
                bullet_hit = True
                break

        if not bullet_hit:
            remaining_bullets.append(bullet)

    bullets = remaining_bullets
    enemies = [enemy for enemy in enemies if enemy["health"] > 0]

    while len(enemies) < 5:
        spawn_enemy()
    # Keep the player's body inside the walls.
    player_pos.x = max(inside.left + HALF, min(inside.right - HALF, player_pos.x))
    player_pos.y = max(inside.top + HALF, min(inside.bottom - HALF, player_pos.y))

    camera.center = (round(player_pos.x), round(player_pos.y))
    camera.clamp_ip(room)

    # Draw only the tiles the camera can see.
    for col in range(camera.left // TILEWIDTH, (camera.right - 1) // TILEWIDTH + 1):
        for row in range(camera.top // TILEHEIGHT, (camera.bottom - 1) // TILEHEIGHT + 1):
            screen.blit(tile, (col * TILEWIDTH - camera.left, row * TILEHEIGHT - camera.top))

    # Draw the four walls, shifted by the camera position.
    for wall in (
        (0, 0, room.width, WALL),
        (0, room.height - WALL, room.width, WALL),
        (0, 0, WALL, room.height),
        (room.width - WALL, 0, WALL, room.height),
    ):
        pygame.draw.rect(screen, (45, 24, 48), pygame.Rect(wall).move(-camera.left, -camera.top))

    # Gold trim along the inner edge of the walls.
    pygame.draw.rect(screen, (201, 166, 90), inside.move(-camera.left, -camera.top), 6)

    sprite = pygame.transform.rotate(player, -angle)
    screen.blit(
        sprite,
        sprite.get_rect(center=(round(player_pos.x) - camera.left, round(player_pos.y) - camera.top)),
    )
    #Draw enemies
    for enemy in enemies:
        enemy_rect = pygame.Rect(
            0, 0, enemy_size, enemy_size
        )
        enemy_rect.center = (
            round(enemy["pos"].x) - camera.left,
            round(enemy["pos"].y) - camera.top,
        )
        pygame.draw.circle(screen, (170, 45, 55), enemy_rect.center, enemy_size // 2)
        pygame.draw.circle(screen, (245, 180, 170), enemy_rect.center, enemy_size // 5)
    #Draw every bullet
    for bullet in bullets:
        bullet.draw(camera)

    #Score and time alive
    minutes = int(time_alive // 60)
    seconds = int(time_alive % 60)
    score_text = game_font.render(f"SCORE  {score}", True, (255, 236, 171))
    time_text = small_game_font.render(
        f"TIME ALIVE  {minutes:02d}:{seconds:02d}",
        True,
        (255, 236, 171),
    )
    hud_width = max(score_text.get_width(), time_text.get_width()) + 32
    hud_height = score_text.get_height() + time_text.get_height() + 24
    hud_panel = pygame.Surface((hud_width, hud_height), pygame.SRCALPHA)
    hud_panel.fill((35, 20, 42, 220))
    pygame.draw.rect(
        hud_panel,
        (201, 166, 90),
        hud_panel.get_rect(),
        3,
    )
    hud_x = WIDTH - hud_width - 20
    hud_y = 20
    screen.blit(hud_panel, (hud_x, hud_y))
    screen.blit(score_text, (hud_x + 16, hud_y + 8))
    screen.blit(time_text, (hud_x + 16, hud_y + 48))
    manager.draw_ui(screen)
    pygame.display.flip()
