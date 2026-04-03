import pygame

# Initial settings
WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simple Trend Tracker")
clock = pygame.time.Clock()

points = []
drawing = False
direction = "Neutral"

def get_direction_color(dir_text):
    if dir_text == "Ascending (Up)": return GREEN
    if dir_text == "Descending (Down)": return RED
    return BLACK

running = True
while running:
    screen.fill(WHITE)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            drawing = True
            points = [event.pos] # Start from the click point
            direction = "Neutral"
        
        if event.type == pygame.MOUSEBUTTONUP:
            drawing = False

    if drawing:
        curr_pos = pygame.mouse.get_pos()
        # Only if the mouse has moved relative to the last point
        if len(points) > 0 and curr_pos != points[-1]:
            # Compare with the previous point
            prev_y = points[-1][1]
            curr_y = curr_pos[1]
            
            # In screen coordinates, Y increases downwards.
            # So if current Y is less than previous, it's moving up (Ascending).
            if curr_y < prev_y:
                direction = "Ascending (Up)"
            elif curr_y > prev_y:
                direction = "Descending (Down)"
            
            points.append(curr_pos)

    # Draw the line
    if len(points) > 1:
        pygame.draw.lines(screen, BLUE, False, points, 3)

    # Display status text
    font = pygame.font.SysFont("Arial", 30, bold=True)
    text_surface = font.render(f"Direction: {direction}", True, get_direction_color(direction))
    screen.blit(text_surface, (20, 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()