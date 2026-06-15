import pygame
import random

pygame.init()

# Tela
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jogo Educativo de Matemática")

# Cores Base
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
GREEN = (0, 200, 100)
RED = (230, 50, 50)

# Cores do Degradê
COLOR_TOP = (25, 42, 86)
COLOR_BOTTOM = (0, 120, 255)

# Fontes (Usando None para evitar erros de falta de fonte no sistema)
font_big = pygame.font.SysFont(None, 60)
font = pygame.font.SysFont(None, 36)
font_small = pygame.font.SysFont(None, 24)

# Estados do jogo
MENU = 0
GAME = 1
state = MENU

# Dificuldade atual
difficulty = 1
max_number = 10

def play_sound(path):
    try:
        pygame.mixer.Sound(path).play()
    except:
        pass

# --- NOVA FUNÇÃO DE DEGRADÊ OTIMIZADA ---
def create_gradient_surface(color_top, color_bottom, width, height):
    """Cria uma superfície pequena com o degradê e depois estica, poupando processamento"""
    # Cria uma superfície de apenas 2 pixels de largura por 'height' de altura
    grad_surface = pygame.Surface((2, height))
    for y in range(height):
        # Calcula a cor de cada linha horizontal
        r = color_top[0] + (color_bottom[0] - color_top[0]) * y // height
        g = color_top[1] + (color_bottom[1] - color_top[1]) * y // height
        b = color_top[2] + (color_bottom[2] - color_top[2]) * y // height
        pygame.draw.line(grad_surface, (r, g, b), (0, y), (1, y))
    
    # Redimensiona (estica) a superfície para a largura total da tela do jogo
    return pygame.transform.scale(grad_surface, (width, height))

# Cria o fundo em degradê UMA VEZ antes do loop principal
gradient_background = create_gradient_surface(COLOR_TOP, COLOR_BOTTOM, WIDTH, HEIGHT)


def generate_question():
    if difficulty == 1:
        op = random.choice(['+', '-'])
    elif difficulty == 2:
        op = random.choice(['+', '-', '*'])
    else:
        op = random.choice(['+', '-', '*', '/'])

    if op == '+':
        a = random.randint(1, max_number)
        b = random.randint(1, max_number)
        answer = a + b
        return f"{a} + {b} = ?", answer

    elif op == '-':
        a = random.randint(1, max_number)
        b = random.randint(1, max_number)
        if difficulty < 3 and b > a:
            a, b = b, a
        answer = a - b
        return f"{a} - {b} = ?", answer

    elif op == '*':
        limit = 10 if difficulty == 2 else 15
        a = random.randint(1, limit)
        b = random.randint(1, limit)
        answer = a * b
        return f"{a} x {b} = ?", answer

    elif op == '/':
        b = random.randint(1, 10)
        answer = random.randint(1, 10)
        a = b * answer
        return f"{a} ÷ {b} = ?", answer

# Variáveis
question, correct_answer = "", 0
user_answer = ""
score = 0
message = ""
message_color = WHITE

clock = pygame.time.Clock()
running = True

while running:
    # Desenha o fundo pré-renderizado (Super rápido, sem travar!)
    screen.blit(gradient_background, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if state == MENU:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    difficulty = 1
                    max_number = 10
                    state = GAME
                elif event.key == pygame.K_2:
                    difficulty = 2
                    max_number = 20
                    state = GAME
                elif event.key == pygame.K_3:
                    difficulty = 3
                    max_number = 50
                    state = GAME

                if state == GAME:
                    question, correct_answer = generate_question()
                    score = 0
                    user_answer = ""
                    message = ""

        elif state == GAME:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if user_answer != "" and user_answer != "-":
                        if int(user_answer) == correct_answer:
                            score += 1
                            message = "Correto!"
                            message_color = GREEN
                            play_sound("correct.wav")
                        else:
                            message = f"Errado! Resposta: {correct_answer}"
                            message_color = RED
                            play_sound("wrong.wav")

                        user_answer = ""
                        question, correct_answer = generate_question()

                elif event.key == pygame.K_BACKSPACE:
                    user_answer = user_answer[:-1]

                elif event.key == pygame.K_ESCAPE:
                    state = MENU

                else:
                    if event.unicode.isdigit():
                        user_answer += event.unicode
                    elif event.unicode == "-" and len(user_answer) == 0:
                        user_answer += event.unicode

    # --- RENDERIZAÇÃO DO MENU ---
    if state == MENU:
        # Título com sombra simples para destacar
        title_shadow = font_big.render("Jogo de Matematica", True, (10, 20, 40))
        title = font_big.render("Jogo de Matematica", True, WHITE)
        screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 83))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

        options = [
            ("1 - Facil (+, -)", 240),
            ("2 - Medio (+, -, x)", 320),
            ("3 - Dificil (+, -, x,  , Negativos)", 400)
        ]

        for text, y_pos in options:
            text_surface = font.render(text, True, BLACK)
            rect_width = text_surface.get_width() + 40
            rect_height = 60
            rect_x = WIDTH // 2 - rect_width // 2
            
            # Sombra do card e fundo branco
            pygame.draw.rect(screen, (10, 20, 40), (rect_x + 2, y_pos + 2, rect_width, rect_height), border_radius=12)
            pygame.draw.rect(screen, WHITE, (rect_x, y_pos, rect_width, rect_height), border_radius=12)
            
            screen.blit(text_surface, (WIDTH // 2 - text_surface.get_width() // 2, y_pos + 12))

    # --- RENDERIZAÇÃO DO JOGO ---
    elif state == GAME:
        # Caixa branca central para destacar as perguntas
        pygame.draw.rect(screen, WHITE, (150, 100, 500, 350), border_radius=20)

        q_text = font_big.render(question, True, BLACK)
        a_text = font_big.render(user_answer, True, COLOR_BOTTOM)
        s_text = font.render(f"Pontos: {score}", True, WHITE)
        m_text = font.render(message, True, message_color)
        esc_text = font_small.render("Pressione ESC para voltar ao menu", True, WHITE)

        screen.blit(q_text, (WIDTH // 2 - q_text.get_width() // 2, 160))
        pygame.draw.line(screen, BLACK, (300, 320), (500, 320), 4)
        screen.blit(a_text, (WIDTH // 2 - a_text.get_width() // 2, 260))
        
        screen.blit(s_text, (20, 20))
        screen.blit(m_text, (WIDTH // 2 - m_text.get_width() // 2, 480))
        screen.blit(esc_text, (WIDTH // 2 - esc_text.get_width() // 2, 550))

    pygame.display.update()
    clock.tick(60)

pygame.quit()