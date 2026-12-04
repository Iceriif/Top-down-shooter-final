import pygame
import math

pygame.init()

screen = pygame.display.set_mode((1280, 700))
clock = pygame.time.Clock()
running = True
 #player
player_pos = pygame.math.Vector2(400, 300)
player_speed = 0.7
player_rect = pygame.Rect(0, 0, 40, 40)
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

   

    #input and logic
    keys = pygame.key.get_pressed()
    direction = pygame.math.Vector2(0, 0)







    if keys[pygame.K_RIGHT]:
        direction.x += 1
    if keys[pygame.K_LEFT]:
        direction.x -= 1
    if keys[pygame.K_UP]:
        direction.y -= 1
    if keys[pygame.K_DOWN]:
        direction.y += 1

    if direction.length() > 0:
        direction = direction.normalize()

    player_pos += direction * player_speed * clock.tick(60)
    player_rect.center = round(player_pos.x), round(player_pos.y)
    
    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 200, 255), player_rect)




    pygame.display.flip()

    clock.tick(60)



pygame.quit()