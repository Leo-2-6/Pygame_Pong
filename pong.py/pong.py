
import pygame
import sys
import random

pygame.init()

# Bildschirm
x, y = 800, 600
screen = pygame.display.set_mode((x, y))
pygame.display.set_caption("Racket Game mit ESC-Menü")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)
bigFont = pygame.font.SysFont(None, 60)

# Farben
colorMap = {
    "gelb": (255, 255, 0),
    "rot": (255, 0, 0),
    "blau": (0, 0, 255),
    "grün": (0, 255, 0),
    "lila": (128, 0, 128),
    "gold": (255, 215, 0)
}

# Shop
ballShop = {"rot":20, "blau":40, "grün":60, "lila":80, "gold":100}
racketUpgradeCost = 5

# Menüoptionen
menu_options = ["Zurück zum Spiel", "Shop", "Hauptmenü", "Beenden"]
menu_active = True  # Start im Hauptmenü
shopOpen = False
game_running = False

menu_mapping = {
    pygame.K_1: 0,
    pygame.K_2: 1,
    pygame.K_3: 2,
    pygame.K_4: 3
}

# Spielvariablen
def init_game_vars():
    global racketWidth, racketHeight, racketX, racketY
    global ballX, ballY, ballRadius, ballXSpeed, ballYSpeed
    global speed, score, highscore, lives, coins
    global biggerRacket, ballType

    # Racket
    racketWidth, racketHeight = 100, 15
    racketX, racketY = 200, 450

    # Ball
    ballRadius = 15
    ballX, ballY = int(x/2), int(y/2)
    ballXSpeed, ballYSpeed = 3, -3

    # Bewegung
    speed = 0

    # Spielstände
    score, highscore, lives, coins = 0, 0, 3, 0

    # Shop
    biggerRacket = False
    ballType = "gelb"

init_game_vars()

# Funktionen
def draw_menu():
    screen.fill((0,0,0))
    title = bigFont.render("RACKET GAME", True, (0,255,0))
    screen.blit(title, (250,100))
    for i, option in enumerate(menu_options):
        color = (255,255,0) if i==0 else (255,255,255)  # Default Highlight 1
        text = font.render(f"{i+1}. {option}", True, color)
        screen.blit(text, (250, 250+i*50))
    pygame.display.flip()

def draw_shop():
    overlay = pygame.Surface((x, y))
    overlay.set_alpha(200)
    overlay.fill((0,0,0))
    screen.blit(overlay, (0,0))

    title = bigFont.render("SHOP", True, (0,255,0))
    screen.blit(title, (330, 100))

    yOffset = 180
    for color, price in ballShop.items():
        text = font.render(f"{color.capitalize()} Ball = {price} Coins (Taste {color[0].upper()})", True, (255,255,255))
        screen.blit(text, (200, yOffset))
        yOffset += 40

    itemRacket = font.render(f"B = Bigger Racket ({racketUpgradeCost} Punkte)", True, (255,255,255))
    screen.blit(itemRacket, (200, yOffset))
    yOffset += 40

    coinsText = font.render(f"Coins: {coins}", True, (255,255,0))
    info = font.render("ESC = zurück zum Menü", True, (200,200,200))
    screen.blit(coinsText, (600,40))
    screen.blit(info, (250, yOffset))
    pygame.display.flip()

def moveRacket():
    global racketX
    racketX += speed
    if racketX < 0: racketX = 0
    if racketX > x - racketWidth: racketX = x - racketWidth

def moveBall():
    global ballX, ballY
    ballX += ballXSpeed
    ballY += ballYSpeed

def ballBlock():
    global ballXSpeed, ballYSpeed, score, coins
    global lives, highscore

    if ballY - ballRadius <=0: ballYSpeed *= -1
    if ballX - ballRadius <=0 or ballX+ballRadius>=x: ballXSpeed*=-1

    if (racketY <= ballY+ballRadius <= racketY+racketHeight and
        racketX <= ballX <= racketX+racketWidth):
        ballYSpeed*=-1
        score +=1
        coins +=1
        ballXSpeed += 0.3 if ballXSpeed>0 else -0.3
        ballYSpeed += 0.3 if ballYSpeed>0 else -0.3

    if ballY > y:
        loseLife()

def loseLife():
    global lives, highscore, score, coins
    lives -=1
    if score>highscore: highscore=score
    if lives<=0:
        lives=3
        score=0
        coins=0
    reset()

def reset():
    global ballX, ballY, ballXSpeed, ballYSpeed, racketX, speed
    racketX = 200
    speed = 0
    ballX = int(x/2)
    ballY = int(y/2)
    ballXSpeed = random.choice([-3,-2,2,3])
    ballYSpeed = -3
    pygame.time.wait(400)

# Hauptloop
running = True
while running:
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

        if event.type==pygame.KEYDOWN:

            # ESC öffnet oder schließt das Menü
            if event.key==pygame.K_ESCAPE:
                if game_running and not menu_active:
                    menu_active=True
                    shopOpen=False
                elif menu_active:
                    menu_active=False

            # Menü über Zahlen auswählen
            if menu_active:
                if event.key in menu_mapping:
                    choice = menu_options[menu_mapping[event.key]]
                    if choice=="Zurück zum Spiel":
                        menu_active=False
                    elif choice=="Shop":
                        shopOpen=True
                    elif choice=="Hauptmenü":
                        init_game_vars()
                        game_running=False
                        menu_active=True
                        shopOpen=False
                    elif choice=="Beenden":
                        running=False

            # Spielsteuerung
            if game_running and not menu_active and not shopOpen:
                if event.key==pygame.K_LEFT: speed=-5
                if event.key==pygame.K_RIGHT: speed=5

            # Shopsteuerung
            if shopOpen:
                if event.key==pygame.K_b and score>=racketUpgradeCost and not biggerRacket:
                    score-=racketUpgradeCost
                    biggerRacket=True
                for color, price in ballShop.items():
                    if event.key==ord(color[0].lower()) and coins>=price:
                        coins -= price
                        ballType=color

        if event.type==pygame.KEYUP:
            if game_running and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                speed=0

    # Updates
    if game_running and not menu_active and not shopOpen:
        if biggerRacket: racketWidth=160
        moveRacket()
        moveBall()
        ballBlock()

    # Zeichnen
    if menu_active and not shopOpen:
        draw_menu()
    elif shopOpen:
        draw_shop()
    elif game_running:
        screen.fill((0,0,0))
        pygame.draw.rect(screen, (255,40,0),(racketX,racketY,racketWidth,racketHeight))
        pygame.draw.circle(screen, colorMap[ballType],(ballX,ballY),ballRadius)
        # UI
        screen.blit(font.render(f"Score: {score}", True, (255,255,255)), (10,10))
        screen.blit(font.render(f"Lives: {lives}", True, (255,100,100)), (10,40))
        screen.blit(font.render(f"Highscore: {highscore}", True, (0,255,255)), (580,10))
        screen.blit(font.render(f"Coins: {coins}", True, (255,255,0)), (600,40))
        pygame.display.flip()

    clock.tick(60)

pygame.quit()
sys.exit()