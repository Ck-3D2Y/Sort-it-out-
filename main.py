import pygame
import random
import sys
import os

# --- Initialize ---
# Using display and font init separately to avoid ALSA audio errors
pygame.display.init()
pygame.font.init()

# --- Screen Settings ---
WIDTH, HEIGHT = 600, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sort It Out! - Educational Edition")
clock = pygame.time.Clock()

# --- Colors ---
BACKGROUND_COLOR = (230, 240, 255)
LOADING_BG_COLOR = (220, 230, 245)
TEXT_COLOR = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (200, 0, 0)
BLUE = (0, 102, 204)
GREEN = (34, 139, 34)
GRASS_GREEN = (34, 139, 34)
CLOUD_COLOR = (245, 245, 255)

# Fallback Colors for Bins
TRASH_BIN_COLOR = (150, 150, 150)
RECYCLE_BIN_COLOR = (0, 102, 204)

# --- Fonts ---
font = pygame.font.SysFont("timesnewroman", 24)
large_font = pygame.font.SysFont("timesnewroman", 48)
info_font = pygame.font.SysFont("timesnewroman", 20)
mini_font = pygame.font.SysFont("timesnewroman", 16)
menu_font = pygame.font.SysFont(None, 36)
menu_large_font = pygame.font.SysFont(None, 64)
menu_info_font = pygame.font.SysFont(None, 22)

# --- Sizes ---
player_w, player_h = 240, 360  # Increased size!
item_w, item_h = 100, 100 

# --- Helper Functions ---
def draw_wrapped_text(surface, text, text_font, color, rect, align="center"):
    y_offset = rect.y
    paragraphs = text.split('\n')
    
    for paragraph in paragraphs:
        if paragraph.strip() == "":
            y_offset += text_font.get_linesize() 
            continue
            
        # FIX: Using .split() instead of .split(' ') catches ALL weird spaces from copy/pasting
        words = paragraph.split()
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            if text_font.size(test_line)[0] < rect.width: 
                current_line = test_line
            else:
                if current_line:  # Prevent empty lines if a single word is huge
                    lines.append(current_line)
                current_line = word + " "
        if current_line:
            lines.append(current_line)
        
        for line in lines:
            rendered = text_font.render(line.strip(), True, color)
            if align == "center":
                x_offset = rect.x + (rect.width - rendered.get_width()) // 2
            else: 
                x_offset = rect.x
            surface.blit(rendered, (x_offset, y_offset))
            y_offset += text_font.get_linesize()

def load_and_scale_image(filename, width, height):
    try:
        img = pygame.image.load(filename).convert_alpha()
        return pygame.transform.scale(img, (width, height))
    except (FileNotFoundError, pygame.error, Exception): 
        return None

def draw_button(text, rect, color, text_font):
    mouse = pygame.mouse.get_pos()
    current_color = tuple(min(c + 30, 255) for c in color) if rect.collidepoint(mouse) else color
    pygame.draw.rect(screen, current_color, rect, border_radius=12)
    label = text_font.render(text, True, WHITE)
    screen.blit(label, (rect.x + (rect.width - label.get_width()) // 2, rect.y + (rect.height - label.get_height()) // 2))

def get_sky_color(lvl):
    r = max(40, 135 - (lvl * 12))
    g = max(40, 206 - (lvl * 15))
    b = max(80, 235 - (lvl * 8))
    return (r, g, b)

# --- Load Images ---
img_trash_bin = load_and_scale_image("trash_bin.png", player_w, player_h)
img_recycle_bin = load_and_scale_image("recycle_bin.png", player_w, player_h)

# --- Item Data Setup ---
TRASH_TYPES = [
    {"file": "pixelstyrofoam.png", "color": (139, 69, 19), "name": "Apple Core"},
    {"file": "pixeltowel.png", "color": (105, 105, 105), "name": "Wrapper"},
    {"file": "pixelpizza.png", "color": (160, 82, 45), "name": "Styrofoam"},
    {"file": "pixlel straws.png", "color": (160, 82, 45), "name": "Straw"},
    {"file": "pixelchips.png", "color": (160, 82, 45), "name": "Chip Bag"}
]

RECYCLE_TYPES = [
    {"file": "pixel aluminumcan.png", "color": (0, 200, 255), "name": "Can"},
    {"file": "pixelcardboard.png", "color": (173, 216, 230), "name": "Glass"},
    {"file": "pixeldetergent.png", "color": (210, 180, 140), "name": "Cardboard"},
    {"file": "pixeljar.png", "color": (210, 180, 140), "name": "Cardboard"},
    {"file": "pixelsteeljar.png", "color": (210, 180, 140), "name": "Cardboard"}
]

for t in TRASH_TYPES + RECYCLE_TYPES:
    t["img"] = load_and_scale_image(t["file"], item_w, item_h)

trash_data = {
    "RECYCLE_CAN": {"name": "Aluminum Soda Can", "type": "RECYCLE", "carbon": 90, "unlocked": True, "fact": "Saves energy to run an HDTV for a full movie."},
    "RECYCLE_BOX": {"name": "Cardboard Box", "type": "RECYCLE", "carbon": 50, "unlocked": True, "fact": "Can be recycled 7x before fibers get too short."},
    "RECYCLE_JAR": {"name": "Glass Jelly Jar", "type": "RECYCLE", "carbon": 40, "unlocked": True, "fact": "Takes 1-2 million years to decompose in landfills."},
    "RECYCLE_SOUP": {"name": "Steel Soup Can", "type": "RECYCLE", "carbon": 85, "unlocked": True, "fact": "Uses 75% less energy than making from raw materials."},
    "RECYCLE_BOTTLE": {"name": "Detergent Bottle", "type": "RECYCLE", "carbon": 110, "unlocked": True, "fact": "Turned into long-lasting park benches and decking."},
    "TRASH_STRAW": {"name": "Plastic Straw", "type": "TRASH", "carbon": 0, "unlocked": True, "fact": "Tiny Terror: Harmful to sea turtles and fish."},
    "TRASH_PIZZA": {"name": "Greasy Pizza Box", "type": "TRASH", "carbon": 0, "unlocked": True, "fact": "Oil ruins recycling. Only recycle the clean top!"},
    "TRASH_STYRO": {"name": "Styrofoam Cup", "type": "TRASH", "carbon": 0, "unlocked": True, "fact": "Non-biodegradable; breaks into microplastics."},
    "TRASH_CHIPS": {"name": "Chip Bag", "type": "TRASH", "carbon": 0, "unlocked": True, "fact": "Multi-material layers cannot be separated."},
    "TRASH_TOWEL": {"name": "Used Paper Towel", "type": "TRASH", "carbon": 0, "unlocked": True, "fact": "Fibers are too short and residue ruins batches."}
}

# --- Game Variables ---
state = "MENU" 
scroll_y = 0  
level = 1
item_speed = 3
spawn_rate = 45
items_collected = 0
ITEMS_NEEDED = 10

frame_count = 0
item_list = []
score = 0
level_duration = 30000 
start_time = 0 

# Environment
cloud_list = [{"x": random.randint(0, WIDTH), "y": random.randint(20, 250), "w": random.randint(80, 140), "h": random.randint(40, 60), "speed": random.uniform(0.3, 1.0)} for _ in range(5)]
grass_offset = 0
grass_speed = 2

# Timers
loading_start_time = 0
loading_duration = 6000 
pause_start_time = 0
pause_duration = 3000 
info_message = ""
intermission_start_time = 0
intermission_duration = 5000
current_fact = ""

# Player
player_x = WIDTH // 2 - player_w // 2
player_y = HEIGHT - player_h 
player_speed = 14  # Increased speed!
player_mode = "TRASH"

# --- UI Button Rectangles ---
btn_play_rect = pygame.Rect(WIDTH//2 - 125, 350, 250, 60)
btn_dex_rect = pygame.Rect(WIDTH//2 - 125, 430, 250, 60)
btn_back_rect = pygame.Rect(WIDTH//2 - 125, 720, 250, 50)
button_rect_game = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 60, 200, 50)

# --- Text Data ---
sustainability_info = (
    "• Recycling 1 aluminum can saves enough energy to run a TV for 3 hours!\n\n"
    "• Over 8 million tons of plastic enter the ocean every year.\n\n"
    "• Composting food waste reduces methane emissions from landfills.\n\n"
    "• Glass is 100% recyclable and can be recycled endlessly without losing quality."
)

instructions_text = (
    "1. Use ARROW KEYS or A/D to move left and right.\n\n"
    "2. Press SPACEBAR to swap your bin between TRASH and RECYCLE.\n\n"
    "3. Catch the falling items in the correct bin to score points.\n\n"
    "4. Catch 10 correct items before the timer runs out to win!"
)

INTERMISSION_FACTS = [
    "Recycling 1 aluminum can saves enough energy to run a TV for 3 hours!",
    "Over 8 million tons of plastic enter the ocean every year.",
    "Composting food waste reduces methane emissions from landfills.",
    "Glass is 100% recyclable and can be recycled endlessly without losing quality.",
    "Paper can be recycled 5 to 7 times before the fibers become too short.",
    "Only about 9% of all plastic ever made has actually been recycled."
]

# --- High Score Setup ---
high_score = 0
high_score_file = "highscore.txt"
if os.path.exists(high_score_file):
    try:
        with open(high_score_file, "r") as f:
            high_score = int(f.read())
    except: pass

def save_high_score(new_score):
    try:
        with open(high_score_file, "w") as f:
            f.write(str(new_score))
    except: pass

def setup_level(lvl):
    global level, item_speed, spawn_rate, items_collected, item_list, player_mode
    global state, intermission_start_time, current_fact
    
    level = lvl
    item_speed = 3 + (level - 1) * 1.5 
    spawn_rate = max(15, 45 - (level - 1) * 5)
    
    items_collected = 0
    item_list.clear()
    player_mode = "TRASH"
    
    state = "INTERMISSION"
    intermission_start_time = pygame.time.get_ticks()
    current_fact = random.choice(INTERMISSION_FACTS)


# ==========================================
# --- MAIN GAME LOOP ---
# ==========================================
running = True
while running:
    # 1. ALWAYS FILL BACKGROUND FIRST based on state
    if state in ["MENU", "TRASH_DEX"]:
        screen.fill(BACKGROUND_COLOR)
    elif state in ["LOADING", "INTERMISSION"]:
        screen.fill(LOADING_BG_COLOR)
    elif state == "INSTRUCTIONS":
        screen.fill((135, 206, 235))
    else:
        screen.fill(get_sky_color(level))

    mouse_pos = pygame.mouse.get_pos()
    keys = pygame.key.get_pressed()

    # 2. HANDLE EVENTS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.MOUSEWHEEL and state == "TRASH_DEX":
            scroll_y += event.y * 30
            scroll_y = min(0, max(scroll_y, -500))

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and state == "PLAYING":
                player_mode = "RECYCLE" if player_mode == "TRASH" else "TRASH"

        if event.type == pygame.MOUSEBUTTONDOWN:
            if state == "MENU":
                if btn_play_rect.collidepoint(mouse_pos): 
                    state = "LOADING"
                    loading_start_time = pygame.time.get_ticks()
                elif btn_dex_rect.collidepoint(mouse_pos): 
                    state = "TRASH_DEX"
            
            elif state == "TRASH_DEX":
                if btn_back_rect.collidepoint(mouse_pos): 
                    state = "MENU"
                    scroll_y = 0 
            
            elif state == "INSTRUCTIONS":
                if button_rect_game.collidepoint(mouse_pos):
                    setup_level(1)

            elif state in ["GAME_OVER", "LEVEL_WON"]:
                if button_rect_game.collidepoint(mouse_pos):
                    if state == "GAME_OVER":
                        score = 0
                        state = "MENU" # Return to menu on loss
                    else:
                        setup_level(level + 1)

    # 3. DRAW SCREENS AND RUN LOGIC
    if state == "MENU":
        title = menu_large_font.render("SORT IT OUT!", True, BLUE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 200))
        draw_button("START GAME", btn_play_rect, GREEN, menu_font)
        draw_button("TRASH-DEX", btn_dex_rect, BLUE, menu_font)

    elif state == "TRASH_DEX":
        y_start = 120 + scroll_y
        for key, item in trash_data.items():
            if y_start > -150 and y_start < HEIGHT:
                # FIX: Taller card, wrapped text for the fact so it doesn't break the box
                card_rect = pygame.Rect(30, y_start, 540, 90)
                pygame.draw.rect(screen, WHITE, card_rect, border_radius=8)
                
                name_lbl = menu_font.render(item["name"], True, BLUE if item["type"] == "RECYCLE" else TEXT_COLOR)
                screen.blit(name_lbl, (45, y_start + 8))
                
                fact_rect = pygame.Rect(45, y_start + 38, 480, 45)
                draw_wrapped_text(screen, item["fact"], menu_info_font, (80, 80, 80), fact_rect, align="left")
                
                if item["carbon"] > 0:
                    carb_lbl = menu_info_font.render(f"+{item['carbon']}g CO2", True, GREEN)
                    screen.blit(carb_lbl, (440, y_start + 10))
            y_start += 100 # Adjust space between cards

        # Masking Header & Footer
        pygame.draw.rect(screen, BACKGROUND_COLOR, (0, 0, WIDTH, 110))
        pygame.draw.rect(screen, BACKGROUND_COLOR, (0, 700, WIDTH, 100))
        
        header = menu_large_font.render("TRASH-DEX", True, BLUE)
        screen.blit(header, (WIDTH//2 - header.get_width()//2, 30))
        draw_button("BACK TO MENU", btn_back_rect, RED, menu_font)

    elif state == "LOADING":
        time_elapsed = pygame.time.get_ticks() - loading_start_time
        progress = min(1.0, time_elapsed / loading_duration)
        
        title_surf = large_font.render("DID YOU KNOW?", True, BLUE)
        screen.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, 50))
        
        info_rect = pygame.Rect(60, 130, 480, 500)
        draw_wrapped_text(screen, sustainability_info, info_font, TEXT_COLOR, info_rect, align="left")
            
        bar_w, bar_h = 400, 30
        bar_x, bar_y = WIDTH // 2 - bar_w // 2, HEIGHT - 150
        
        pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_w, bar_h), 3)
        fill_w = int(bar_w * progress)
        pygame.draw.rect(screen, BLUE, (bar_x, bar_y, fill_w, bar_h))
        
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            load_text = font.render(f"Loading Game... {int(progress * 100)}%", True, TEXT_COLOR)
            screen.blit(load_text, (WIDTH // 2 - load_text.get_width() // 2, bar_y - 40))
            
        if progress >= 1.0:
            state = "INSTRUCTIONS"

    elif state == "INSTRUCTIONS":
        s = pygame.Surface((520, 500))
        s.set_alpha(230) 
        s.fill(WHITE)
        screen.blit(s, (40, 60))
        pygame.draw.rect(screen, BLUE, (40, 60, 520, 500), 4)
        
        title_surf = large_font.render("HOW TO PLAY", True, BLUE)
        screen.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, 80))
        
        inst_rect = pygame.Rect(60, 160, 480, 400)
        draw_wrapped_text(screen, instructions_text, font, TEXT_COLOR, inst_rect, align="left")
        
        draw_button("Start Game", button_rect_game, BLUE, font)

    elif state == "INTERMISSION":
        time_elapsed = pygame.time.get_ticks() - intermission_start_time
        progress = min(1.0, time_elapsed / intermission_duration)
        
        title_text = large_font.render(f"GET READY FOR LEVEL {level}", True, BLUE)
        screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, 150))
        
        fact_title = font.render("Did you know?", True, GRASS_GREEN)
        screen.blit(fact_title, (WIDTH//2 - fact_title.get_width()//2, 300))
        
        fact_rect = pygame.Rect(50, 350, 500, 200)
        draw_wrapped_text(screen, current_fact, font, TEXT_COLOR, fact_rect, align="center")
            
        bar_w, bar_h = 400, 30
        bar_x, bar_y = WIDTH // 2 - bar_w // 2, HEIGHT - 150
        pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_w, bar_h), 3)
        fill_w = int(bar_w * progress)
        pygame.draw.rect(screen, BLUE, (bar_x, bar_y, fill_w, bar_h))
        
        if progress >= 1.0:
            state = "PLAYING"
            start_time = pygame.time.get_ticks()

    else: 
        # State is PLAYING, PAUSED_INFO, LEVEL_WON, or GAME_OVER
        for cloud in cloud_list:
            if state in ["PLAYING", "LEVEL_WON", "GAME_OVER"]:
                cloud["x"] += cloud["speed"]
                if cloud["x"] > WIDTH:
                    cloud["x"] = -cloud["w"]
                    cloud["y"] = random.randint(20, 250)
                    cloud["speed"] = random.uniform(0.3, 1.0)
            
            cx, cy = int(cloud["x"]), int(cloud["y"])
            cw, ch = cloud["w"], cloud["h"]
            pygame.draw.ellipse(screen, CLOUD_COLOR, (cx, cy, cw, ch))
            pygame.draw.ellipse(screen, CLOUD_COLOR, (cx + cw//5, cy - ch//2, cw - cw//2.5, ch + ch//4))
        
        if state == "PLAYING":
            if keys[pygame.K_LEFT] or keys[pygame.K_a]: player_x -= player_speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: player_x += player_speed
            player_x = max(0, min(WIDTH - player_w, player_x))

            grass_offset -= grass_speed
            if grass_offset <= -40: grass_offset = 0

            frame_count += 1
            if frame_count >= spawn_rate:
                random_x = random.randint(0, WIDTH - item_w)
                category = random.choice(["TRASH", "RECYCLE"])
                specific_item = random.choice(TRASH_TYPES) if category == "TRASH" else random.choice(RECYCLE_TYPES)
                    
                new_item = {
                    "rect": pygame.Rect(random_x, -item_h, item_w, item_h), 
                    "type": category,
                    "sub_item": specific_item
                }
                item_list.append(new_item)
                frame_count = 0

            hitbox_rect = pygame.Rect(player_x + 30, player_y + 110, player_w - 60, 20)

            for item in item_list[:]:
                item["rect"].y += item_speed
                
                if item["rect"].colliderect(hitbox_rect):
                    if player_mode == item["type"]:
                        score += 1 
                        items_collected += 1 
                        if score > high_score:
                            high_score = score
                            save_high_score(high_score)
                    else:
                        score -= 1
                        state = "PAUSED_INFO"
                        pause_start_time = pygame.time.get_ticks()
                        
                        if item["type"] == "TRASH":
                            info_message = f"Oops! {item['sub_item']['name']} contaminates the recycle bin! (-1)"
                        else:
                            if random.randint(0, 1) == 0:
                                info_message = f"Oops! Recyclable {item['sub_item']['name']}s in Trash go to landfills! (-1)"
                            else:
                                info_message = "Burning recyclables wastes valuable materials! (-1)"
                            
                    item_list.remove(item)
                        
                elif item["rect"].y > HEIGHT:
                    item_list.remove(item)

            if items_collected >= ITEMS_NEEDED:
                state = "LEVEL_WON"
            elif pygame.time.get_ticks() - start_time >= level_duration:
                state = "GAME_OVER"

        elif state == "PAUSED_INFO":
            if pygame.time.get_ticks() - pause_start_time >= pause_duration:
                state = "PLAYING"
                start_time += pause_duration 

        # --- Draw Player ---
        if player_mode == "TRASH":
            if img_trash_bin: screen.blit(img_trash_bin, (player_x, player_y))
            else: pygame.draw.rect(screen, TRASH_BIN_COLOR, pygame.Rect(player_x, player_y, player_w, player_h))
        else:
            if img_recycle_bin: screen.blit(img_recycle_bin, (player_x, player_y))
            else: pygame.draw.rect(screen, RECYCLE_BIN_COLOR, pygame.Rect(player_x, player_y, player_w, player_h))
        
        if not img_trash_bin: 
            bin_label = font.render("TRASH" if player_mode == "TRASH" else "RECYCLE", True, WHITE)
            screen.blit(bin_label, (player_x + 10, player_y + 40))

        # --- Draw Items ---
        for item in item_list:
            sub = item["sub_item"]
            if sub["img"]:
                screen.blit(sub["img"], (item["rect"].x, item["rect"].y))
            else:
                pygame.draw.rect(screen, sub["color"], item["rect"])
                pygame.draw.rect(screen, WHITE, item["rect"], 2) 
                letter = mini_font.render(sub["name"][0], True, WHITE)
                screen.blit(letter, (item["rect"].x + 12, item["rect"].y + 10))

        # --- Draw Grass ---
        pygame.draw.rect(screen, GRASS_GREEN, (0, HEIGHT - 20, WIDTH, 20))
        for i in range(-1, WIDTH // 40 + 2):
            x = i * 40 + grass_offset
            pygame.draw.polygon(screen, GRASS_GREEN, [(x, HEIGHT - 20), (x + 20, HEIGHT - 40), (x + 40, HEIGHT - 20)])

        # --- Draw HUD ---
        if state in ["PLAYING", "PAUSED_INFO"]:
            if state == "PLAYING":
                time_left = max(0, (level_duration - (pygame.time.get_ticks() - start_time)) // 1000)
            else:
                time_left = max(0, (level_duration - (pause_start_time - start_time)) // 1000)
                
            hud1 = font.render(f"Level: {level}  |  Time: {time_left}s", True, TEXT_COLOR)
            hud2 = font.render(f"Progress: {items_collected}/{ITEMS_NEEDED}", True, BLUE)
            hud3 = font.render(f"Score: {score}  |  High Score: {high_score}", True, TEXT_COLOR)
            screen.blit(hud1, (20, 20))
            screen.blit(hud2, (20, 50))
            screen.blit(hud3, (20, 80))

            mini_bg = pygame.Surface((220, 90))
            mini_bg.set_alpha(180) 
            mini_bg.fill(WHITE)
            screen.blit(mini_bg, (WIDTH - 230, 15))
            
            screen.blit(info_font.render("CONTROLS:", True, BLUE), (WIDTH - 220, 25))
            screen.blit(info_font.render("Move: Arrows or A/D", True, TEXT_COLOR), (WIDTH - 220, 50))
            screen.blit(info_font.render("Swap: Spacebar", True, TEXT_COLOR), (WIDTH - 220, 75))

        # --- Draw Pause Info Screen ---
        if state == "PAUSED_INFO":
            pause_box = pygame.Rect(30, HEIGHT//3 - 40, 540, 280)
            pygame.draw.rect(screen, (255, 255, 200), pause_box)
            pygame.draw.rect(screen, RED, pause_box, 4) 
            
            pause_title = large_font.render("DID YOU KNOW?", True, RED)
            screen.blit(pause_title, (WIDTH//2 - pause_title.get_width()//2, pause_box.y + 20))
            
            msg_rect = pygame.Rect(pause_box.x + 20, pause_box.y + 100, pause_box.width - 40, 100)
            draw_wrapped_text(screen, info_message, font, TEXT_COLOR, msg_rect, align="center")
            
            time_waiting = (pygame.time.get_ticks() - pause_start_time) // 1000
            countdown = 3 - time_waiting 
            countdown_text = font.render(f"Resuming in {countdown}...", True, (100, 100, 100))
            screen.blit(countdown_text, (WIDTH//2 - countdown_text.get_width()//2, pause_box.bottom - 40))

        # --- Draw Win/Lose Screens ---
        if state == "LEVEL_WON":
            popup_box = pygame.Rect(50, HEIGHT//2 - 150, 500, 320)
            pygame.draw.rect(screen, (200, 200, 255), popup_box) 
            pygame.draw.rect(screen, BLUE, popup_box, 4) 
            
            win_text = large_font.render("LEVEL CLEARED!", True, BLUE)
            screen.blit(win_text, (WIDTH//2 - win_text.get_width()//2, popup_box.y + 40))
            draw_button("Next Level", button_rect_game, BLUE, font)

        elif state == "GAME_OVER":
            popup_box = pygame.Rect(50, HEIGHT//2 - 150, 500, 320)
            pygame.draw.rect(screen, (255, 200, 200), popup_box) 
            pygame.draw.rect(screen, RED, popup_box, 4) 
            
            lose_text = large_font.render("TIME'S UP!", True, RED)
            screen.blit(lose_text, (WIDTH//2 - lose_text.get_width()//2, popup_box.y + 40))
            draw_button("Back to Menu", button_rect_game, RED, font)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()