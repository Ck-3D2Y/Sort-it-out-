import pygame
import sys

# --- Initialize ---
pygame.init()
WIDTH, HEIGHT = 600, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Menu System Test")
clock = pygame.time.Clock()

# --- Colors & Fonts ---
BACKGROUND_COLOR = (230, 240, 255)
BLUE = (0, 102, 204)
GREEN = (34, 139, 34)
WHITE = (255, 255, 255)
TEXT_COLOR = (0, 0, 0)

font = pygame.font.SysFont(None, 36)
large_font = pygame.font.SysFont(None, 64)

# --- State Variable ---
state = "MENU" # Can be MENU, TRASH_DEX, or PLAYING_TEST

# --- Button Helper Function ---
def draw_button(text, x, y, w, h, color):
    mouse = pygame.mouse.get_pos()
    rect = pygame.Rect(x, y, w, h)
    
    # Hover effect: Change color slightly if mouse is over button
    current_color = tuple(min(c + 30, 255) for c in color) if rect.collidepoint(mouse) else color
    
    pygame.draw.rect(screen, current_color, rect, border_radius=12)
    label = font.render(text, True, WHITE)
    screen.blit(label, (x + (w - label.get_width()) // 2, y + (h - label.get_height()) // 2))
    return rect

# --- Main Test Loop ---
running = True
while running:
    screen.fill(BACKGROUND_COLOR)
    mouse_pos = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if state == "MENU":
                if btn_play.collidepoint(mouse_pos):
                    state = "PLAYING_TEST"
                if btn_dex.collidepoint(mouse_pos):
                    state = "TRASH_DEX"
            else:
                # Back button logic for other screens
                if btn_back.collidepoint(mouse_pos):
                    state = "MENU"

    # --- Draw Screens ---
    if state == "MENU":
        title = large_font.render("SORT IT OUT!", True, BLUE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 200))
        
        # Draw buttons and store their rects for clicking
        btn_play = draw_button("START GAME", WIDTH//2 - 125, 350, 250, 60, GREEN)
        btn_dex = draw_button("TRASH-DEX", WIDTH//2 - 125, 430, 250, 60, BLUE)

    elif state == "TRASH_DEX":
        header = large_font.render("TRASH-DEX", True, TEXT_COLOR)
        screen.blit(header, (WIDTH//2 - header.get_width()//2, 100))
        
        info = font.render("Item discovery logic goes here.", True, (100, 100, 100))
        screen.blit(info, (WIDTH//2 - info.get_width()//2, 300))
        
        btn_back = draw_button("BACK TO MENU", WIDTH//2 - 125, 600, 250, 50, (200, 0, 0))

    elif state == "PLAYING_TEST":
        msg = font.render("The Game is Running...", True, TEXT_COLOR)
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))
        
        btn_back = draw_button("QUIT TO MENU", WIDTH//2 - 125, 600, 250, 50, (200, 0, 0))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()