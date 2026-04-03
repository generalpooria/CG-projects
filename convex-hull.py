import pygame
import sys
import time

pygame.init()

# ui colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (220, 220, 220)
DARK_GRAY = (150, 150, 150)
RED = (255, 50, 50)
YELLOW = (255, 200, 0)
GREEN = (50, 200, 50)
BLUE = (50, 150, 255)

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Convex Hull - Monotone Chain Algorithm")

font = pygame.font.SysFont("Inter", 24)

class Button:
    def __init__(self, x, y, w, h, text, color, hover_color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False

    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, DARK_GRAY, self.rect, 2, border_radius=5)
        text_surf = font.render(self.text, True, BLACK)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered:
                return True
        return False

def cross_product(o, a, b):
    # returns 2d cross product of OA and OB
    # helps determine if it's a left or right turn
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

def monotone_chain_generator(points):
    # sort points by x (and y if tied)
    sorted_points = sorted(points, key=lambda p: (p[0], p[1]))
    yield ('SORT', sorted_points, None)

    # build lower hull
    lower = []
    for p in sorted_points:
        yield ('CONSIDER', lower, p)
        while len(lower) >= 2:
            cp = cross_product(lower[-2], lower[-1], p)
            # cp < 0 means left turn in pygame's flipped y-axis
            if cp < 0:
                break
            else:
                yield ('DISCARD', lower, lower[-1])
                lower.pop()
        lower.append(p)
        yield ('ADDED', lower, p)

    # build upper hull
    upper = []
    for p in reversed(sorted_points):
        yield ('CONSIDER', upper, p)
        while len(upper) >= 2:
            cp = cross_product(upper[-2], upper[-1], p)
            if cp < 0:
                break
            else:
                yield ('DISCARD', upper, upper[-1])
                upper.pop()
        upper.append(p)
        yield ('ADDED', upper, p)

    # join lower and upper to get final hull
    hull = lower[:-1] + upper[:-1]
    yield ('DONE', hull, None)

def draw_points(surface, points, color=BLACK, radius=5):
    for p in points:
        pygame.draw.circle(surface, color, p, radius)

def main():
    clock = pygame.time.Clock()
    
    start_btn = Button(20, 20, 200, 45, "Start Visualization", GRAY, WHITE)
    reset_btn = Button(240, 20, 100, 45, "Reset", GRAY, WHITE)
    
    points = []
    state = "INPUT"
    generator = None
    
    # vis vars
    vis_hull = []
    vis_point_considered = None
    vis_point_discarded = None
    vis_points_sorted = []
    
    vis_timer = 0
    DELAY_NORMAL = 20
    DELAY_DISCARD = 40
    
    running = True
    while running:
        pos = pygame.mouse.get_pos()
        start_btn.check_hover(pos)
        reset_btn.check_hover(pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if state == "INPUT":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # check if click is outside buttons
                    if not (start_btn.is_hovered or reset_btn.is_hovered):
                        points.append(pos)
                
                if start_btn.handle_event(event):
                    if len(points) >= 3:
                        state = "VISUALIZING"
                        generator = monotone_chain_generator(points)
                        vis_hull = []
                        vis_point_considered = None
                        vis_point_discarded = None
                        vis_points_sorted = []
                        vis_timer = 0
            
            if reset_btn.handle_event(event):
                points = []
                state = "INPUT"
                generator = None
                vis_hull = []
                vis_point_considered = None
                vis_point_discarded = None
                vis_points_sorted = []
                
        if state == "VISUALIZING":
            vis_timer += 1
            if vis_timer >= (DELAY_DISCARD if vis_point_discarded else DELAY_NORMAL):
                vis_timer = 0
                vis_point_discarded = None
                
                try:
                    step_type, current_hull, current_point = next(generator)
                    
                    if step_type == 'SORT':
                        vis_points_sorted = current_hull
                        vis_timer = -30
                    elif step_type == 'CONSIDER':
                        vis_hull = list(current_hull)
                        vis_point_considered = current_point
                    elif step_type == 'DISCARD':
                        vis_hull = list(current_hull)
                        vis_point_discarded = current_point
                        vis_point_considered = None
                    elif step_type == 'ADDED':
                        vis_hull = list(current_hull)
                        vis_point_considered = None
                    elif step_type == 'DONE':
                        state = "DONE"
                        vis_hull = current_hull
                        vis_point_considered = None
                    
                except StopIteration:
                    state = "DONE"

        # render loop
        screen.fill(WHITE)
        
        start_btn.draw(screen)
        reset_btn.draw(screen)

        if state == "INPUT":
            draw_points(screen, points, BLACK, 5)
            
        elif state == "VISUALIZING":
            # show sorted order faintly
            if vis_points_sorted and len(vis_points_sorted) > 1:
                pygame.draw.lines(screen, GRAY, False, vis_points_sorted, 1)
                
            draw_points(screen, points, BLACK, 5)
            
            # current hull progress
            if len(vis_hull) > 1:
                pygame.draw.lines(screen, RED, False, vis_hull, 3)
            
            if len(vis_hull) == 1:
                 pygame.draw.circle(screen, RED, vis_hull[0], 6)
            
            if vis_point_considered and len(vis_hull) > 0:
                pygame.draw.line(screen, YELLOW, vis_hull[-1], vis_point_considered, 2)
                pygame.draw.circle(screen, YELLOW, vis_point_considered, 7)
                
            if vis_point_discarded:
                # highlight point that breaks the chain
                pygame.draw.circle(screen, RED, vis_point_discarded, 8)
                if len(vis_hull) > 0:
                    pygame.draw.line(screen, RED, vis_hull[-1], vis_point_discarded, 2)

        elif state == "DONE":
            draw_points(screen, points, BLACK, 5)
            if len(vis_hull) > 2:
                pygame.draw.lines(screen, GREEN, True, vis_hull, 4)
                draw_points(screen, vis_hull, GREEN, 6)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
