import pygame
import sys
import random

# --- INITIALIZE ---
pygame.init()
WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GauravRun | Final Protocol")
clock = pygame.time.Clock()

# --- COLORS & FONTS ---
NEON_CYAN = (0, 255, 255)
NEON_PINK = (255, 0, 127)
WHITE = (255, 255, 255)
BLACK = (5, 5, 15)
GOLD = (255, 215, 0)
SKY_BLUE = (10, 10, 30)

font_logo = pygame.font.SysFont("Impact", 80)
font_ui = pygame.font.SysFont("Consolas", 25, bold=True)
font_msg = pygame.font.SysFont("Verdana", 45, bold=True)
font_retry = pygame.font.SysFont("Arial", 30, italic=True)

class Game:
    def __init__(self):
        self.state = "MENU" # MENU, PLAYING, PAUSED, GAMEOVER
        self.reset_game()

    def reset_game(self):
        # Player Physics
        self.player_y = 400
        self.player_vel_y = 0
        self.is_jumping = False
        
        # Game Stats
        self.score = 0
        self.speed = 5.5 # Comfortable Starting Speed
        
        # Objects
        self.obstacles = []
        self.spawn_timer = 0 # To prevent impossible jumps
        
        # Parallax Background
        self.bg_mountains = [(i * 300, 220) for i in range(4)]
        self.bg_trees = [(random.randint(0, WIDTH), random.randint(280, 350)) for _ in range(6)]
        
        # Animations
        self.frame = 0
        self.last_milestone = 0
        self.milestone_text = ""
        self.milestone_timer = 0
        self.taunt_y = -100 # Drop start pos
        self.retry_alpha = 0 # Fade-in start

def draw_text_rotated(text, font, color, center_pos, angle):
    img = font.render(text, True, color)
    rotated_img = pygame.transform.rotate(img, angle)
    rect = rotated_img.get_rect(center=center_pos)
    screen.blit(rotated_img, rect)

# --- MAIN ENGINE ---
g = Game()
btn_play = pygame.Rect(WIDTH//2 - 110, 260, 220, 55)
btn_pause_ui = pygame.Rect(20, 20, 110, 45) # Clean Pause button

while True:
    screen.fill(SKY_BLUE) # Base Sky Color
    mx, my = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if g.state == "MENU" and btn_play.collidepoint((mx, my)): g.state = "PLAYING"
            elif g.state in ["PLAYING", "PAUSED"]:
                if btn_pause_ui.collidepoint((mx, my)):
                    g.state = "PAUSED" if g.state == "PLAYING" else "PLAYING"
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if g.state == "PLAYING" and not g.is_jumping:
                    g.player_vel_y = -17
                    g.is_jumping = True
                elif g.state == "GAMEOVER":
                    g.reset_game(); g.state = "MENU"
            if event.key == pygame.K_p: # Hotkey for Pause
                if g.state in ["PLAYING", "PAUSED"]:
                    g.state = "PAUSED" if g.state == "PLAYING" else "PLAYING"

    # --- PARALLAX BACKGROUND (Draw even when paused, move only when playing) ---
    # Layer 1: Mountains (Slow)
    for i, m in enumerate(g.bg_mountains):
        pygame.draw.polygon(screen, (25, 25, 55), [(m[0]-150, 400), (m[0], m[1]), (m[0]+150, 400)])
        if g.state == "PLAYING":
            g.bg_mountains[i] = (m[0] - (g.speed * 0.2), m[1]) # Move slow
            if m[0] < -200: g.bg_mountains[i] = (WIDTH + 200, m[1])

    # Layer 2: Trees (Medium)
    for i, t in enumerate(g.bg_trees):
        # Trunk
        pygame.draw.rect(screen, (40, 25, 10), (t[0]-5, t[1], 10, 400-t[1]))
        # Leaves
        pygame.draw.circle(screen, (34, 139, 34), (t[0], t[1]), 30)
        if g.state == "PLAYING":
            g.bg_trees[i] = (t[0] - (g.speed * 0.5), t[1]) # Move medium
            if t[0] < -60: g.bg_trees[i] = (WIDTH + 60, t[1])

    # --- GAME LOGIC ---
    if g.state == "MENU":
        draw_text_rotated("GauravRun", font_logo, NEON_CYAN, (WIDTH//2, 140), 0)
        color = NEON_CYAN if btn_play.collidepoint((mx, my)) else (120, 120, 120)
        pygame.draw.rect(screen, color, btn_play, border_radius=15, width=2)
        txt = font_ui.render("START MISSION", True, color)
        screen.blit(txt, txt.get_rect(center=btn_play.center))

    elif g.state in ["PLAYING", "PAUSED"]:
        # Ground
        pygame.draw.rect(screen, (15, 15, 15), (0, 400, WIDTH, 100)) # Solid Ground
        pygame.draw.line(screen, NEON_CYAN, (0, 400), (WIDTH, 400), 3)
        
        # Player Physics & Animation (Only when playing)
        if g.state == "PLAYING":
            g.player_vel_y += 0.9; g.player_y += g.player_vel_y
            if g.player_y >= 400: g.player_y = 400; g.is_jumping = False
            g.frame += 1; g.score += 1
            
            # Smart Speed Scaling
            cur_sc = g.score // 10
            if cur_sc < 400: g.speed = 5.5 + (cur_sc * 0.005) 
            elif cur_sc < 800: g.speed = 7.5 + ((cur_sc - 400) * 0.01)
            else: g.speed = 11.5 + ((cur_sc - 800) * 0.015)

            # --- ANTI-IMPOSSIBLE OBSTACLE LOGIC ---
            g.spawn_timer += 1
            min_gap = max(30, 70 - int(g.speed * 2)) # Dynamic gap, decreases with speed
            
            # Spawn only if gap is safe
            if g.spawn_timer > min_gap and random.randint(1, 40) == 1:
                g.obstacles.append(pygame.Rect(WIDTH, 360, 25, 40))
                g.spawn_timer = 0 # Reset timer
            
            for obs in g.obstacles[:]:
                obs.x -= g.speed
                # Collision
                if obs.colliderect(pygame.Rect(100, g.player_y-55, 30, 55)): g.state = "GAMEOVER"
                if obs.x < -50: g.obstacles.remove(obs)

            # Milestones
            if cur_sc > 0 and cur_sc % 100 == 0 and cur_sc != g.last_milestone:
                g.milestone_text = "WELL DONE! GREAT JOB!"
                g.milestone_timer = 60; g.last_milestone = cur_sc

        # Draw Player
        pygame.draw.circle(screen, NEON_CYAN, (115, g.player_y - 55), 8, 2)
        pygame.draw.line(screen, NEON_CYAN, (115, g.player_y - 47), (115, g.player_y - 20), 2)
        for obs in g.obstacles: pygame.draw.rect(screen, NEON_PINK, obs, border_radius=5)

        # Milestone Popup
        if g.milestone_timer > 0:
            draw_text_rotated(g.milestone_text, font_msg, GOLD, (WIDTH//2, HEIGHT//2), 0)
            g.milestone_timer -= 1
        
        # UI (Pause Button & Score)
        color_p = NEON_CYAN if btn_pause_ui.collidepoint((mx, my)) else WHITE
        pygame.draw.rect(screen, color_p, btn_pause_ui, border_radius=8, width=2)
        draw_text_rotated("PAUSE" if g.state == "PLAYING" else "RESUME", font_ui, color_p, btn_pause_ui.center, 0)
        
        img_s = font_ui.render(f"SCORE: {g.score//10}", True, WHITE)
        screen.blit(img_s, (WIDTH - 150, 30))

        # Pause Overlay
        if g.state == "PAUSED":
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150)); screen.blit(overlay, (0,0))
            draw_text_rotated("SYSTEM PAUSED", font_msg, WHITE, (WIDTH//2, HEIGHT//2), 0)

    elif g.state == "GAMEOVER":
        # Falling Animation
        if g.taunt_y < HEIGHT//2 - 50: g.taunt_y += 15
        else:
            if g.retry_alpha < 255: g.retry_alpha += 5
        
        # Draw Taunt (Tilted, No Emoji)
        draw_text_rotated("Hahaha khelna seekho", font_msg, NEON_PINK, (WIDTH//2, g.taunt_y), -5)
        
        retry_img = font_retry.render("Phir se try kar...", True, WHITE)
        retry_img.set_alpha(g.retry_alpha)
        screen.blit(retry_img, retry_img.get_rect(center=(WIDTH//2, g.taunt_y + 80)))
        
        if g.retry_alpha >= 200:
            img_r = font_ui.render("[ PRESS SPACE TO REBOOT ]", True, NEON_CYAN)
            screen.blit(img_r, img_r.get_rect(center=(WIDTH//2, HEIGHT - 50)))

    pygame.display.flip()
    clock.tick(60)