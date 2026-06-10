import pygame, sys

pygame.init()

screen= pygame.display.set_mode((400, 500))
clock= pygame.time.Clock()

test_surface= pygame.Surface((100,200))
test_surface.fill(pygame.Color('blue'))


test_rect= test_surface.get_rect(center= (200, 250))


# test_rect = pygame.Rect(100, 200, 100, 100 ) 
# #pygame.Rect(x, y, w, h)



#The Game Loop

while True:
    #event loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    #draw all our elements

    #adding color- using rgb tuple or color object
    # screen.fill(pygame.Color('gold'))
    #screen.blit(surface, (x,y))


    screen.fill((175,215,70))
    pygame.draw.rect(screen,pygame.Color('red'), test_rect)  #pygame.draw.rect(surface, color, rectangle)
    
    screen.blit(test_surface, test_rect)
    
    # screen.blit(test_surface, (200, 250)) 
    #the co-ordinates of top-left of the surface is in the tuple

    pygame.display.update()
    clock.tick(60) #60 is the frame rate, the while loop is never going to execute more than 60 times
