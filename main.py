import pygame
import pygame_gui
import math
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

#GUI
Stamina_GUI = pygame_gui.elements.UIProgressBar(relative_rect= pygame.Rect((20, 40), (200, 25)), manager=manager, object_id = "#stamina_bar")
Health_GUI = pygame_gui.elements.UIProgressBar(relative_rect= pygame.Rect((20, 20), (200, 25)), manager = manager, object_id = "#health_bar")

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
player_speed = 0.3
sprint_speed = 0.7

#Player Conditions
moving = True
stamina_depleted = False
player_looking = ""

#Position (in the room, not on the screen)
player_pos = pygame.Vector2(room.center)

#Bullets: each one is a dictionary with its own "pos" and "dir"
bullets = []
bullet_speed = 600
bullet_size = 12

while game_running:
    dt = clock.tick(FPS) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                target = pygame.Vector2(event.pos) + camera.topleft
                if target != player_pos:
                    bullets.append({
                        "pos": pygame.Vector2(player_pos),
                        "dir": (target - player_pos).normalize(),
                    })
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
            player_speed += 5 * dt
            if player_speed > sprint_speed:
                player_speed = sprint_speed
    else:
        if stamina <= 100:
            stamina += 30 * dt
        if stamina > 100:
            stamina = 100
        if player_speed > 0.4:
            player_speed -= 13 * dt
            if player_speed < 0.4:
                player_speed = 0.4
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

    player_pos += direction * player_speed * dt*1000
    #Move every bullet, then remove the ones that left the room
    for b in bullets:
        b["pos"] += b["dir"] * bullet_speed * dt
    bullets = [b for b in bullets if room.collidepoint(b["pos"])]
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
    #Draw every bullet
    for b in bullets:
        rect = pygame.Rect(0, 0, bullet_size, bullet_size)
        rect.center = (round(b["pos"].x) - camera.left, round(b["pos"].y) - camera.top)
        pygame.draw.rect(screen, (255, 220, 120), rect)
    manager.draw_ui(screen)
    pygame.display.flip()
