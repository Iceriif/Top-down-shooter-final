import pygame
import math 
from sys import exit

# window size 
WIDTH = 1280
HEIGHT = 720
#Clock
FPS = 60
# Game running 
game_running = True
# player setting
player_start_x = 400
player_start_y = 500

# Game window
pygame.init()
pygame.display.set_caption('Cathedral Crashers')
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

#Loading assets 
background = (pygame.image.load("assets/floor_vampire.png").convert())
class Player(pygame.sprite.Sprite):
    def _int_(self):
        super()._int_()
        self.image = pygame.image.load('')


while game_running :
    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
            game_running = False    


    screen.blit(background,(0,0))

    pygame.display.update()
    clock.tick(FPS)