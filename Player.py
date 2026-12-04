import pygame
import math
import pygame_gui

pygame.init()
#display
screen = pygame.display.set_mode((1280, 700))
manager = pygame_gui.UIManager((1280, 700), "theme.json")

#GUI
Stamina_GUI = pygame_gui.elements.UIProgressBar(relative_rect= pygame.Rect((20, 40), (200, 25)), manager=manager, object_id = "#stamina_bar")
Health_GUI = pygame_gui.elements.UIProgressBar(relative_rect= pygame.Rect((20, 20), (200, 25)), manager = manager, object_id = "#health_bar")

#Game running
clock = pygame.time.Clock()
running = True


#player stats
stamina = 100
health = 100
player_speed = 0.3
sprint_speed = 0.7
#Player Conditions
moving = True
stamina_depleted = False
player_looking = ""

#Position
player_pos = pygame.math.Vector2(400, 300)

player_rect = pygame.Rect(0, 0, 40, 40)

while running:
    dt = clock.tick(60) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        manager.process_events(event)

    manager.update(dt)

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
    if keys[pygame.K_RIGHT]:
        direction.x += 1
        player_looking = "right"
        moving = True
    if keys[pygame.K_LEFT]:
        direction.x -= 1
        player_looking = "left"
        moving = True
    if keys[pygame.K_UP]:
        direction.y -= 1
        player_looking = "up"
        moving = True
    if keys[pygame.K_DOWN]:
        direction.y += 1
        player_looking = "down"
        moving = True
    if direction.length() == 0:
        moving = False
    if direction.length() > 0:
        direction = direction.normalize()

    player_pos += direction * player_speed * dt*1000
    player_rect.center = round(player_pos.x), round(player_pos.y)
    
    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 200, 255), player_rect)



    manager.draw_ui(screen)
    pygame.display.flip()
    