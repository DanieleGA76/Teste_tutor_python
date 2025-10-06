# -*- coding: utf-8 -*-
import pgzrun
import math
import random
from pygame import Rect

# --- Configurações Iniciais do Pgzero  ---

WIDTH = 800
HEIGHT = 600

# --- Variáveis Globais de Estado ---

GAME_STATE = 'MENU' #Estados: 'MENU', 'PLAYING', 'QUIZ_CHALLENGE',  'GAME_OVER'
MUSIC_ON = True
SOUND_ON = True

#Definições de Cores

COLOR_WHITE = (255,255,255)
COLOR_BLUE  = (50, 50, 200)
COLOR_RED = (200, 50, 50)
COLOR_GREEN = (50, 200, 50)
COLOR_YELLOW  = (255, 200, 0)

#  --- Dados do Jogo: O Tabuleiro (RogueLike Grid) ---
# As Coordenadas (x, y) de cada casa do tabuleiro.
BOARD_SPACES_POSITIONS = [ # Mudei o nome da variável para o correto (POSITIONS)
    (100, 500), (250, 500), (400, 500), (550, 500), # Linha de baixo
    (700, 500), # Curva
    (700, 350), (550, 350), (400, 350), (250, 350), # Linha do meio
    (100, 350), # Curva
    (100, 200), (250, 200), (400, 200), (550, 200), # Linha de cima
    (700, 200) # FIM (Esta é a última, não precisa de vírgula)
]

#------------------------------------------------------------------
#                   Funções de Áudio e Estado
#------------------------------------------------------------------

# Seu código atual...
COLOR_YELLOW = (255, 200, 0)

# --- BANCO DE PERGUNTAS DE LÓGICA DE PROGRAMAÇÃO ---
QUIZ_QUESTIONS = [
    {
        "question": "O que o código 'for i in range(3): print(i)' imprime?",
        "options": ["a) 1, 2, 3", "b) 0, 1, 2", "c) 3", "d) 0, 1, 2, 3"],
        "correct": "b",
        "feedback": "range(N) sempre começa em 0 e vai até N-1."
    },
    {
        "question": "Qual é o valor de 'x' após: x = 5; x = x + 1?",
        "options": ["a) 5", "b) 6", "c) 7", "d) Erro"],
        "correct": "b",
        "feedback": "A última atribuição sobrescreve o valor anterior: 5 + 1 = 6."
    },
    # ADICIONE MAIS PERGUNTAS AQUI!
]
# --- FIM DO BANCO DE PERGUNTAS ---


# --- Dados do Jogo: O Tabuleiro (RogueLike Grid) ---
# ...

def set_game_state(new_state):
    """Muda o estado global do jogo e gerencia a música."""
    global GAME_STATE
    GAME_STATE = new_state

    if new_state =='PLAYING' and MUSIC_ON:
        # Toca a música de fundo(requer arquivo 'background_track.ogg' na pasta  'music')
        music.play('background_track')
    elif new_state =='MENU':
        music.stop()

def toggle_audio():
    """Alterar os estados de Música e Sons e atualiza o botão."""
    global MUSIC_ON, SOUND_ON
    MUSIC_ON = not MUSIC_ON
    SOUND_ON = not SOUND_ON

    # Atualiza o textodo botão do menu
    if MUSIC_ON:
        button_audio.text = "MUSIC/SOUND ON"
        music.unpause()
    else:
        button_audio.text = "MUSIC/SOUND OFF"
        music.pause()

#-------------------------------------------------------------------------
#                   Classes Base (Requisitos)
#-------------------------------------------------------------------------

class MenuButton:
    """Classe para criar botões clicáveis no menu (Requisito:  Menu)."""
    def __init__(self, rect, text,  action):
        self.rect = rect
        self.text = text
        self.action = action
        self.is_hovered = False
    
    def draw(self):
        color = COLOR_BLUE
        if self.is_hovered:
            color = COLOR_GREEN
        
        screen.draw.filled_rect(self.rect, color)
        screen.draw.text(self.text, center=self.rect.center, color=COLOR_WHITE, fontsize=40)
    
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
    
class Character:
    # ... (métodos __init__ e draw)
    
    def update_animation(self, dt):
        """Atualiza a animação cíclica do sprite."""
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.animation_timer = 0
            self.current_frame = (self.current_frame + 1) % self.frame_count
            # Atualiza o sprite (requer 'hero_idle_1.png', 'hero_idle_2.png', etc.)
            self.actor.image = f'{self.image_prefix}_{self.current_frame + 1}'

    def draw(self):
        self.actor.draw()

#---------------------------------------------------------------------------------------
#                               Classes do jogo
#---------------------------------------------------------------------------------------

class Hero(Character):
    """
    Herói que se move suavemente entre as casa do tabuleiro (Roguelike/Aventura).
    """
    def __init__(self, board_positions):
        start_x, start_y = board_positions[0]
        # Herói com 4 frames para 'idle' e 'walk' (Definir sprites!)
        super().__init__('hero_idle', (start_x, start_y), 4, 400)

        self.board_positions = board_positions
        self.current_space_index = 0
        self.target_space_index = 0
        self.is_moving = False
        self.path = [] 
        self.health = 3 # Exemplo de vida
        self.can_roll = True # Só pode rolar quando não está se movendo e não está no quiz

    def roll_dice(self):
        """Simula o dado e inicia o movimento."""
        if self.is_moving or GAME_STATE != 'PLAYING' or not self.can_roll:
            return 0
        
        dice_result = random.randint(1, 4)
        new_target_index = min(len(self.board_positions) - 1, self.current_space_index + dice_result)
        
        self.start_smooth_move(new_target_index)
        self.can_roll = False # Impede novo rolamento até o movimento e quiz terminarem
        
        return dice_result

    def start_smooth_move(self, new_target_index):
        """Calcula o caminho (path) para o movimento suave."""
        if new_target_index == self.current_space_index:
            self.is_moving = False
            return

        # Ajusta o alvo e define o caminho de casas intermediárias
        self.target_space_index = new_target_index
        self.is_moving = True
        
        start = self.current_space_index
        end = self.target_space_index
        step = 1 if end > start else -1 # Define a direção do movimento
        
        self.path = []
        for i in range(start + step, end + step, step):
             self.path.append(self.board_positions[i])
            
        # Muda para sprite de caminhada
        self.image_prefix = 'hero_walk'
        self.frame_count = 4 

    def move_to_next_point(self, dt):
        """Move o herói suavemente em direção ao próximo ponto no path."""
        if not self.path:
            # Chegou ao destino final
            self.is_moving = False
            self.current_space_index = self.target_space_index
            self.image_prefix = 'hero_idle' # Volta para sprite parado
            self.frame_count = 4
            
            # --- PONTO CHAVE: ATIVA O QUIZ AQUI ---
            if self.current_space_index < len(self.board_positions) - 1:
                set_game_state('QUIZ_CHALLENGE')
            
            return

        target_pos = self.path[0]
        # ... (Lógica de movimento vetorial)
        dx = target_pos[0] - self.actor.x
        dy = target_pos[1] - self.actor.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 5:
            direction_x = dx / distance
            direction_y = dy / distance
            move_amount = self.speed * dt
            self.actor.x += direction_x * move_amount
            self.actor.y += direction_y * move_amount
        else:
            # Chegou ao ponto intermediário, remove do path
            self.actor.pos = self.path.pop(0)

    def update(self, dt):
        self.update_animation(dt) 
        
        if self.is_moving:
            self.move_to_next_point(dt)

        if self.health <= 0:
            set_game_state('GAME_OVER')


class Enemy(Character):
    """
    Inimigo que patrulha casas específicas do tabuleiro (Requisito: Inimigos).
    """
    def __init__(self, board_positions, path_indices):
        self.board_positions = board_positions
        self.path_indices = path_indices
        start_x, start_y = board_positions[path_indices[0]]
        # Inimigo com 3 frames para 'fly' (Definir sprites!)
        super().__init__('enemy_fly', (start_x, start_y), 3, 100) 
        
        self.current_path_index = 0
        self.target_pos = self.board_positions[self.path_indices[1]]
        
    def update(self, dt):
        self.update_animation(dt)
        
        # Lógica de movimento de patrulha (igual ao exemplo anterior)
        dx = self.target_pos[0] - self.actor.x
        dy = self.target_pos[1] - self.actor.y
        distance = math.sqrt(dx**2 + dy**2)
        
        if distance > 5:
            # ... (Movimento suave)
            direction_x = dx / distance
            direction_y = dy / distance
            move_amount = self.speed * dt
            self.actor.x += direction_x * move_amount
            self.actor.y += direction_y * move_amount
        else:
            # Chegou ao ponto, define o próximo alvo
            self.current_path_index = (self.current_path_index + 1) % len(self.path_indices)
            next_space_index = self.path_indices[self.current_path_index]
            self.target_pos = self.board_positions[next_space_index]

# Adicione esta classe ao seu game.py (abaixo das outras classes, mas antes da inicialização)

class QuizManager:
    """Gerencia a exibição e a lógica das perguntas de programação."""
    def __init__(self, questions):
        self.questions = questions
        self.current_question = None
        self.answer_buttons = [] # Botões de resposta (A, B, C, D)
        self.active_rects = []   # Retângulos clicáveis para as respostas
        self.answered = False

    def activate_quiz(self):
        """Seleciona uma pergunta e prepara os botões."""
        # Se for a primeira vez, reinicia as perguntas
        if not self.questions:
             # Opcional: recarregar o banco de perguntas para evitar que acabe
             self.questions = QUIZ_QUESTIONS[:] 
             
        if not self.questions: return # Sem perguntas
            
        # Escolhe uma pergunta aleatória
        self.current_question = random.choice(self.questions)
        self.questions.remove(self.current_question) # Remove para não repetir
        self.answered = False
        
        # Define os retângulos para as opções de resposta
        self.active_rects = []
        for i, option in enumerate(self.current_question["options"]):
            # Posicionamento simples para 4 opções
            rect = Rect(150 + (i % 2) * 250, 300 + (i // 2) * 80, 200, 60)
            self.active_rects.append(rect)

    def check_answer(self, choice_index, hero_instance):
        """Verifica se a resposta está correta e aplica a consequência."""
        if self.answered:
            return
            
        self.answered = True
        
        user_choice = ['a', 'b', 'c', 'd'][choice_index]
        correct_answer = self.current_question["correct"]
        
        if user_choice == correct_answer:
            # ACERTOU: Permanece na casa e permite rolar novamente
            if SOUND_ON: sounds.answer_correct.play()
            hero_instance.can_roll = True
            
            # Adicione um delay ou tela de 'Acertou!' e volte ao estado PLAYING
            clock.schedule_unique(lambda: set_game_state('PLAYING'), 2.0)
            
        else:
            # ERROU: Volta duas casas
            if SOUND_ON: sounds.hit_sound.play() # Som de erro/penalidade
            
            # Recuo de 2 casas
            new_index = max(0, hero_instance.current_space_index - 2)
            hero_instance.start_smooth_move(new_index) 
            
            # O herói terminará o movimento de recuo e permitirá rolar
            hero_instance.can_roll = True 
            set_game_state('PLAYING') # Volta para a exploração/movimento
            
    def draw_quiz(self):
        """Desenha a pergunta e as opções na tela."""
        if not self.current_question:
            return

        # Fundo escuro para destacar o quiz
        screen.draw.filled_rect(Rect(50, 100, 700, 450), (0, 0, 0, 200))

        # Desenha a Pergunta
        screen.draw.text(self.current_question["question"], 
                         (80, 130), color=COLOR_YELLOW, fontsize=35, width=650)

        # Desenha as Opções como botões clicáveis
        for i, rect in enumerate(self.active_rects):
            option_text = self.current_question["options"][i]
            
            # Cor dos botões (pode ser cinza, mas mude se o mouse estiver sobre)
            color = COLOR_BLUE
            
            screen.draw.filled_rect(rect, color)
            screen.draw.text(option_text, center=rect.center, color=COLOR_WHITE, fontsize=30)
            
            if self.answered:
                # Se respondeu, destaca a resposta correta
                is_correct = ['a', 'b', 'c', 'd'][i] == self.current_question["correct"]
                if is_correct:
                    screen.draw.rect(rect, COLOR_GREEN)
                    screen.draw.text("CORRETO!", center=(WIDTH // 2, 80), color=COLOR_GREEN, fontsize=50)
                else:
                    screen.draw.text(self.current_question["feedback"], center=(WIDTH // 2, HEIGHT - 50), color=COLOR_RED, fontsize=30)


# ----------------------------------------------------------------------
#                             ATUALIZAÇÃO DO SETUP
# ----------------------------------------------------------------------

# Inicialize o QuizManager após a lista de perguntas e antes do pgzrun.go()
quiz_manager = QuizManager(QUIZ_QUESTIONS[:]) # Passa uma cópia da lista

# Função on_mouse_down (Precisa ser ajustada para o Quiz)
def on_mouse_down(pos):
    # ... (código existente para MENU e PLAYING)
    
    if GAME_STATE == 'QUIZ_CHALLENGE':
        if not quiz_manager.answered:
            for i, rect in enumerate(quiz_manager.active_rects):
                if rect.collidepoint(pos):
                    quiz_manager.check_answer(i, hero)
                    if SOUND_ON: sounds.button_click.play()
                    return

# Função draw (Precisa ser ajustada para o Quiz)
def draw():
    # ... (código existente para MENU e PLAYING)
    
    if GAME_STATE == 'QUIZ_CHALLENGE':
        # ... (Desenho do tabuleiro, herói e inimigos - já estão lá)
        quiz_manager.draw_quiz()


# ATUALIZE o método move_to_next_point da classe Hero:
# (Substitua o comentário AQUI: Ativa o Quiz ou a Interação da Casa)
# No game.py original, a linha deve ser:
# 
# if self.current_space_index < len(self.board_positions) - 1:
#     quiz_manager.activate_quiz() # Ativa o quiz aqui
#     set_game_state('QUIZ_CHALLENGE')

# --- Inicialização ---
hero = Hero(BOARD_SPACES_POSITIONS)
enemies = [
    Enemy(BOARD_SPACES_POSITIONS, [4, 5, 4]),
    Enemy(BOARD_SPACES_POSITIONS, [9, 10, 9]),
]

# Inicialização dos botões do menu
button_start = MenuButton(
    Rect(WIDTH // 2 - 150, 200, 300, 70), "START GAME", lambda: set_game_state('PLAYING')
)
button_audio = MenuButton(
    Rect(WIDTH // 2 - 150, 300, 300, 70), "MUSIC/SOUND ON", lambda: toggle_audio()
)
button_exit = MenuButton(
    Rect(WIDTH // 2 - 150, 400, 300, 70), "EXIT", lambda: exit()
)
menu_buttons = [button_start, button_audio, button_exit]


# ----------------------------------------------------------------------
#                             Loop Principal
# ----------------------------------------------------------------------

def draw():
    """Função de desenho do PgZero, executada a cada frame."""
    screen.clear()
    
    if GAME_STATE == 'MENU':
        # Desenho do Menu Principal
        screen.draw.text("CONHECIMENTO ADVENTURE", center=(WIDTH // 2, 100), color=COLOR_YELLOW, fontsize=60)
        for button in menu_buttons:
            button.draw()
            
    elif GAME_STATE == 'PLAYING' or GAME_STATE == 'QUIZ_CHALLENGE':
        # 1. Desenha o tabuleiro
        for i, pos in enumerate(BOARD_SPACES_POSITIONS):
            color = COLOR_BLUE if i != hero.current_space_index else COLOR_YELLOW
            screen.draw.circle(pos, 20, color)
            screen.draw.text(str(i), center=pos, color=COLOR_WHITE, fontsize=20)
        
        for i in range(len(BOARD_SPACES_POSITIONS) - 1):
            p1 = BOARD_SPACES_POSITIONS[i]
            p2 = BOARD_SPACES_POSITIONS[i+1]
            screen.draw.line(p1, p2, (100, 100, 100))
        
        # 2. Desenha os personagens
        for enemy in enemies:
            enemy.draw()
        hero.draw()
        
        # 3. Desenha o botão "Rolar Dado"
        if not hero.is_moving and GAME_STATE == 'PLAYING':
             screen.draw.filled_rect(Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 60), COLOR_GREEN)
             screen.draw.text("ROLL DICE", center=(WIDTH // 2, HEIGHT - 50), color=COLOR_WHITE, fontsize=40)
        
        # 4. Desenha a Interface do Quiz (Se estiver no estado QUIZ_CHALLENGE)
        if GAME_STATE == 'QUIZ_CHALLENGE':
            # --- Implemente a interface do QuizManager aqui ---
            screen.draw.filled_rect(Rect(100, 150, 600, 300), (0, 0, 0, 180)) # Fundo escuro
            screen.draw.text("QUESTÃO ATIVADA!", center=(WIDTH // 2, 200), color=COLOR_WHITE, fontsize=50)


    elif GAME_STATE == 'GAME_OVER':
        screen.draw.text("GAME OVER", center=(WIDTH // 2, HEIGHT // 2), color=COLOR_RED, fontsize=100)


def update(dt):
    """Função de atualização do PgZero, executada a cada frame."""
    
    if GAME_STATE == 'PLAYING':
        hero.update(dt)
        for enemy in enemies:
            enemy.update(dt)
            
        # Lógica de colisão/penalidade por inimigo (Se o herói parar na casa de um inimigo)
        if not hero.is_moving and hero.can_roll:
             # Este é o momento ideal para checar se a casa atual tem um inimigo
             for enemy in enemies:
                 if hero.current_space_index in enemy.path_indices:
                     # Penalidade: volta 1 casa e perde 1 vida
                     hero.health -= 1
                     if SOUND_ON: sounds.hit_sound.play() # Som de acerto/dano conceitual
                     new_index = max(0, hero.current_space_index - 1)
                     hero.start_smooth_move(new_index) # Movimento de volta
                     hero.can_roll = False # Impede novo rolamento até o movimento de volta terminar
                     break


    elif GAME_STATE == 'QUIZ_CHALLENGE':
        # Nenhuma atualização de movimento, apenas espera pela resposta do usuário
        pass
        

def on_mouse_move(pos):
    """Chamado quando o mouse se move."""
    if GAME_STATE == 'MENU':
        for button in menu_buttons:
            button.check_hover(pos)

def on_mouse_down(pos):
    """Chamado quando um botão do mouse é pressionado."""
    
    if GAME_STATE == 'MENU':
        for button in menu_buttons:
            if button.is_clicked(pos):
                button.action()
                if SOUND_ON: sounds.button_click.play()
                return

    elif GAME_STATE == 'PLAYING':
        # Clique no botão "Roll Dice"
        dice_button_rect = Rect(WIDTH // 2 - 100, HEIGHT - 80, 200, 60)
        if dice_button_rect.collidepoint(pos):
            result = hero.roll_dice()
            if result > 0 and SOUND_ON:
                sounds.dice_roll.play()
                
    elif GAME_STATE == 'QUIZ_CHALLENGE':
        # --- Implemente a lógica de clique para respostas do quiz aqui ---
        # Exemplo: Se clicar no centro da tela, ele retorna para PLAYING e permite rolar
        if Rect(300, 300, 200, 100).collidepoint(pos):
            hero.can_roll = True # Permite rolar novamente
            set_game_state('PLAYING')
            if SOUND_ON: sounds.answer_correct.play() # Conceitual


pgzrun.go()