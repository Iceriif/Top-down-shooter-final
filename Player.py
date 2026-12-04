import pygame
import math

pygame.init()

screen = pygame.display.set_mode((1280, 700))
clock = pygame.time.Clock()
running = True
#player
stamina = 100
moving = True
stamina_depleted = False
player_pos = pygame.math.Vector2(400, 300)
player_speed = 0.4
sprint_speed = 1.1
player_rect = pygame.Rect(0, 0, 40, 40)
player_looking = ""
while running:
    dt = clock.tick(60) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

   

    #input and logic
    keys = pygame.key.get_pressed()
    direction = pygame.math.Vector2(0, 0)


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

    player_pos += direction * player_speed * clock.tick(60)
    player_rect.center = round(player_pos.x), round(player_pos.y)
    
    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 200, 255), player_rect)




    pygame.display.flip()
    print(stamina)


pygame.quit()