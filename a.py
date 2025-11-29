import pygame
import random
import math
import base64
import io
import wave

pygame.init()
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

PLAYER_START_X = 370
PLAYER_START_Y = 480

PLAYER_SPEED = 4
ENEMY_X_CHANGE = 1.5
ENEMY_Y_CHANGE = 20
BULLET_Y_CHANGE = 7
laser_b64 = """
UklGRjQAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YaQAAAD//wD///8A//8A
//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A
"""
explosion_b64 = """
UklGRlQAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YVoAAAD//wD///8A//8A
//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A
"""
background_b64 = """
UklGRlQAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YVcAAAD//wD///8A//8A
//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A//8A
"""

def save_sound(b64_string, filename):
    sound_data = base64.b64decode(b64_string)
    with open(filename, 'wb') as f:
        f.write(sound_data)

save_sound(laser_b64, 'laser.wav')
save_sound(explosion_b64, 'explosion.wav')
save_sound(background_b64, 'background.wav')

# ------------------ SOUND SETUP ------------------------
pygame.mixer.music.load('background.wav')
pygame.mixer.music.play(-1)

laser_sound = pygame.mixer.Sound('laser.wav')
explosion_sound = pygame.mixer.Sound('explosion.wav')

# ------------------ SCREEN SETUP -----------------------
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

# Background image
bg_img = pygame.image.load('space invader.webp')
background = pygame.transform.scale(bg_img, (SCREEN_WIDTH, SCREEN_HEIGHT))

pygame.display.set_caption("Space Invader")

# ------------------ PLAYER SETUP -----------------------
raw_player = pygame.image.load('rocketd-removebg-preview.png')
playerImg = pygame.transform.scale(raw_player, (70, 70))
playerX = PLAYER_START_X
playerY = PLAYER_START_Y
playerX_change = 0

# ------------------ ENEMY SETUP ------------------------
enemyImg = []
enemyX = []
enemyY = []
enemyX_change = []
enemyY_change = []

num_of_enemies = 7
enemy_raw = pygame.image.load('Space-Invaders-Monster-removebg-preview.png')
enemy_resized = pygame.transform.scale(enemy_raw, (60, 60))

for i in range(num_of_enemies):
    enemyImg.append(enemy_resized)
    enemyX.append(random.randint(0, 736))
    enemyY.append(random.randint(50, 150))
    enemyX_change.append(ENEMY_X_CHANGE)
    enemyY_change.append(ENEMY_Y_CHANGE)

# ------------------ BULLET SETUP -----------------------
raw_bullet = pygame.image.load('bullet-removebg-preview.png')
bulletImg = pygame.transform.scale(raw_bullet, (25, 25))

bulletX = 0
bulletY = playerY
bullet_state = "ready"

# ------------------ SCORE SETUP ------------------------
score_value = 0
font = pygame.font.Font(None, 36)
over_font = pygame.font.Font(None, 64)

def show_score():
    text = font.render("Score : " + str(score_value), True, (255, 255, 255))
    screen.blit(text, (10, 10))

def game_over_text():
    over_text = over_font.render("GAME OVER", True, (255, 60, 60))
    screen.blit(over_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 50))

# ------------------ DRAW FUNCTIONS ---------------------
def player(x, y):
    screen.blit(playerImg, (x, y))

def enemy(x, y, i):
    screen.blit(enemyImg[i], (x, y))

def fire_bullet(x, y):
    global bullet_state
    bullet_state = "fire"
    laser_sound.play()
    screen.blit(bulletImg, (x + 22, y + 10))

# ------------------ COLLISION DETECTION -----------------
def isCollision(ex, ey, bx, by):
    return math.dist((ex, ey), (bx, by)) < 40

# ------------------ GAME LOOP --------------------------
running = True
while running:

    screen.blit(background, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                playerX_change = -PLAYER_SPEED
            if event.key == pygame.K_RIGHT:
                playerX_change = PLAYER_SPEED
            if event.key == pygame.K_SPACE:
                if bullet_state == "ready":
                    bulletX = playerX
                    fire_bullet(bulletX, bulletY)

        if event.type == pygame.KEYUP:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                playerX_change = 0

    # Player movement
    playerX += playerX_change
    playerX = max(0, min(playerX, 736))

    # Enemy movement
    for i in range(num_of_enemies):

        if enemyY[i] > 440:
            for j in range(num_of_enemies):
                enemyY[j] = 2000
            game_over_text()
            pygame.display.update()
            continue

        enemyX[i] += enemyX_change[i]

        if enemyX[i] <= 0:
            enemyX_change[i] = abs(ENEMY_X_CHANGE)
            enemyY[i] += enemyY_change[i]
        elif enemyX[i] >= 736:
            enemyX_change[i] = -abs(ENEMY_X_CHANGE)
            enemyY[i] += enemyY_change[i]

        if isCollision(enemyX[i], enemyY[i], bulletX, bulletY):
            explosion_sound.play()
            bulletY = playerY
            bullet_state = "ready"
            score_value += 1
            enemyX[i] = random.randint(0, 736)
            enemyY[i] = random.randint(50, 150)

        enemy(enemyX[i], enemyY[i], i)

    if bullet_state == "fire":
        fire_bullet(bulletX, bulletY)
        bulletY -= BULLET_Y_CHANGE

    if bulletY <= 0:
        bulletY = playerY
        bullet_state = "ready"

    player(playerX, playerY)
    show_score()
    pygame.display.update()
