import pygame
import math 
from sys import exit

WIDTH = 1280
HEIGHT = 720
FPS = 60
game_running = True


pygame.init()
pygame.display.set_caption('Shooter ')
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

while game_running :
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            game_running = False    