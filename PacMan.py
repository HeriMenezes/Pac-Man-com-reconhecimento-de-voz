import pygame
import math
import threading
import speech_recognition as sr
import time
import random
import sys

pygame.init()

LARGURA = 800
ALTURA = 600
FPS = 60

PRETO = (0, 0, 0)
AZUL = (0, 0, 255)
AMARELO = (255, 255, 0)
BRANCO = (255, 255, 255)
VERMELHO = (255, 0, 0)
ROSA = (255, 105, 180)
CIANO = (0, 255, 255)
LARANJA = (255, 165, 0)
VERDE = (0, 255, 0)

class VoiceRecognition:
    def __init__(self, game):
        self.game = game
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.listening = False
        self.thread = None
        
        try:
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
            print("Microfone inicializado com sucesso!")
        except Exception as e:
            print(f"Erro ao inicializar microfone: {e}")
            print("Tente: pip install pyaudio ou use controles do teclado")
    
    def start_listening(self):
        if not self.microphone:
            print("Microfone não disponível. Use os controles do teclado.")
            return
            
        if not self.listening:
            self.listening = True
            self.thread = threading.Thread(target=self._listen_continuously, daemon=True)
            self.thread.start()
            print("Reconhecimento de voz ativado!")
    
    def stop_listening(self):
        self.listening = False
        print("Reconhecimento de voz desativado!")
    
    def _listen_continuously(self):
        while self.listening:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                
                try:
                    comando = self.recognizer.recognize_google(audio, language='pt-BR').lower()
                    print(f"Comando reconhecido: '{comando}'")
                    self._processar_comando(comando)
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    print(f"Erro no serviço de reconhecimento: {e}")
                    
            except sr.WaitTimeoutError:
                pass
            except Exception as e:
                print(f"Erro no reconhecimento de voz: {e}")
                time.sleep(0.1)
    
    def _processar_comando(self, comando):
        if 'esquerda' in comando or 'left' in comando:
            self.game.pacman.próxima_direção = 'esquerda'
        elif 'direita' in comando or 'right' in comando:
            self.game.pacman.próxima_direção = 'direita'
        elif 'cima' in comando or 'up' in comando:
            self.game.pacman.próxima_direção = 'cima'
        elif 'baixo' in comando or 'down' in comando:
            self.game.pacman.próxima_direção = 'baixo'
        elif 'parar' in comando or 'stop' in comando:
            self.game.pacman.próxima_direção = None

class Pacman:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tamanho = 15
        self.velocidade = 3
        self.direção = 'direita'
        self.próxima_direção = 'direita'
        self.boca_aberta = True
        self.contador_boca = 0
        
    def update(self, labirinto):
        self.contador_boca += 1
        if self.contador_boca > 10:
            self.boca_aberta = not self.boca_aberta
            self.contador_boca = 0
        
        if self.próxima_direção:
            próx_x, próx_y = self._calcular_próxima_posição(self.próxima_direção)
            if labirinto.pode_mover_para(próx_x, próx_y):
                self.direção = self.próxima_direção
        
        if self.direção:
            próx_x, próx_y = self._calcular_próxima_posição(self.direção)
            if labirinto.pode_mover_para(próx_x, próx_y):
                self.x, self.y = próx_x, próx_y
    
    def _calcular_próxima_posição(self, direção):
        x, y = self.x, self.y
        if direção == 'esquerda':
            x -= self.velocidade
        elif direção == 'direita':
            x += self.velocidade
        elif direção == 'cima':
            y -= self.velocidade
        elif direção == 'baixo':
            y += self.velocidade
        return x, y
    
    def draw(self, tela):
        if self.boca_aberta:
            if self.direção == 'direita':
                start_angle = 0.25 * math.pi
                end_angle = 1.75 * math.pi
            elif self.direção == 'esquerda':
                start_angle = -0.75 * math.pi
                end_angle = 0.75 * math.pi
            elif self.direção == 'cima': 
                start_angle = -0.25 * math.pi
                end_angle = 1.25 * math.pi
            elif self.direção == 'baixo': 
                start_angle = 0.75 * math.pi
                end_angle = 2.25 * math.pi
            else:
                start_angle = 0
                end_angle = 2 * math.pi
            
            pontos = [(self.x, self.y)]
            num_pontos = 20
            
            while end_angle <= start_angle:
                end_angle += 2 * math.pi
                
            for i in range(num_pontos + 1):
                angle = start_angle + i * (end_angle - start_angle) / num_pontos
                x = self.x + self.tamanho * math.cos(angle)
                y = self.y + self.tamanho * math.sin(angle)
                pontos.append((x, y))
            
            pygame.draw.polygon(tela, AMARELO, pontos)
        else:
            pygame.draw.circle(tela, AMARELO, (int(self.x), int(self.y)), self.tamanho)

class Fantasma:
    def __init__(self, x, y, cor):
        self.x = x
        self.y = y
        self.cor = cor
        self.velocidade = 1.5
        self.dx = random.choice([-1, 1])
        self.dy = random.choice([-1, 1])
        self.tamanho = 12
        
    def update(self, labirinto):
        próx_x = self.x + self.dx * self.velocidade
        próx_y = self.y + self.dy * self.velocidade
        
        if not labirinto.pode_mover_para(próx_x, próx_y) or random.random() < 0.02:
            direções = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            direções_válidas = []
            
            for dx, dy in direções:
                test_x = self.x + dx * self.velocidade
                test_y = self.y + dy * self.velocidade
                if labirinto.pode_mover_para(test_x, test_y):
                    direções_válidas.append((dx, dy))
            
            if direções_válidas:
                self.dx, self.dy = random.choice(direções_válidas)
            else: 
                self.dx *= -1
                self.dy *= -1
        else:
            self.x, self.y = próx_x, próx_y
    
    def draw(self, tela):
        pygame.draw.circle(tela, self.cor, (int(self.x), int(self.y)), self.tamanho)
        
        pygame.draw.circle(tela, BRANCO, (int(self.x - 5), int(self.y - 3)), 3)
        pygame.draw.circle(tela, BRANCO, (int(self.x + 5), int(self.y - 3)), 3)
        pygame.draw.circle(tela, PRETO, (int(self.x - 5), int(self.y - 3)), 1)
        pygame.draw.circle(tela, PRETO, (int(self.x + 5), int(self.y - 3)), 1)

class Labirinto:
    def __init__(self):
        self.paredes = [
            pygame.Rect(0, 0, LARGURA, 20),
            pygame.Rect(0, 0, 20, ALTURA),
            pygame.Rect(LARGURA-20, 0, 20, ALTURA),
            pygame.Rect(0, ALTURA-20, LARGURA, 20),
            
            pygame.Rect(100, 80, 20, 120),
            pygame.Rect(200, 80, 20, 120),
            pygame.Rect(300, 80, 20, 120),
            pygame.Rect(400, 80, 20, 120),
            pygame.Rect(500, 80, 20, 120),
            pygame.Rect(600, 80, 20, 120),
            
            pygame.Rect(100, 400, 20, 120),
            pygame.Rect(200, 400, 20, 120),
            pygame.Rect(300, 400, 20, 120),
            pygame.Rect(400, 400, 20, 120),
            pygame.Rect(500, 400, 20, 120),
            pygame.Rect(600, 400, 20, 120),
            
            pygame.Rect(80, 250, 120, 20),
            pygame.Rect(300, 250, 120, 20),
            pygame.Rect(500, 250, 120, 20),
            
            pygame.Rect(150, 300, 80, 20),
            pygame.Rect(450, 300, 80, 20),
        ]
        
        self.pontos = []
        self._criar_pontos()
    
    def _criar_pontos(self):
        for x in range(40, LARGURA-40, 40):
            for y in range(40, ALTURA-40, 40):
                if self.pode_mover_para(x, y) and not self._muito_perto_pacman(x, y):
                    self.pontos.append({'x': x, 'y': y, 'coletado': False})
    
    def _muito_perto_pacman(self, x, y):
        distância = math.sqrt((x - 60) ** 2 + (y - 60) ** 2)
        return distância < 80
    
    def pode_mover_para(self, x, y):
        ponto = pygame.Rect(x-10, y-10, 20, 20)
        for parede in self.paredes:
            if ponto.colliderect(parede):
                return False
        return True
    
    def coletar_pontos(self, pacman_x, pacman_y):
        pontos_coletados = 0
        for ponto in self.pontos:
            if not ponto['coletado']:
                distância = math.sqrt((pacman_x - ponto['x']) ** 2 + (pacman_y - ponto['y']) ** 2)
                if distância < 25:
                    ponto['coletado'] = True
                    pontos_coletados += 1
        return pontos_coletados * 10
    
    def todos_pontos_coletados(self):
        return all(ponto['coletado'] for ponto in self.pontos)
    
    def draw(self, tela):
        for parede in self.paredes:
            pygame.draw.rect(tela, AZUL, parede)
        
        for ponto in self.pontos:
            if not ponto['coletado']:
                pygame.draw.circle(tela, AMARELO, (ponto['x'], ponto['y']), 4)

class Game:
    def __init__(self):
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        pygame.display.set_caption("Pac-Man")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.font_pequena = pygame.font.Font(None, 24)
        
        self.pacman = Pacman(60, 60)
        self.labirinto = Labirinto()
        self.fantasmas = [
            Fantasma(700, 500, VERMELHO),
            Fantasma(600, 300, ROSA),
            Fantasma(150, 150, CIANO), 
            Fantasma(650, 450, LARANJA) 
        ]
        
        self.pontuação = 0
        self.jogo_ativo = True
        self.game_over = False
        self.vitória = False
        
        self.voice_recognition = VoiceRecognition(self)
        
    def iniciar_reconhecimento_voz(self):
        try:
            self.voice_recognition.start_listening()
        except Exception as e:
            print(f"Erro ao iniciar reconhecimento de voz: {e}")
            print("Certifique-se de ter um microfone conectado e as permissões necessárias.")
    
    def parar_reconhecimento_voz(self):
        self.voice_recognition.stop_listening()
    
    def verificar_colisões(self):
        for fantasma in self.fantasmas:
            distância = math.sqrt((self.pacman.x - fantasma.x) ** 2 + (self.pacman.y - fantasma.y) ** 2)
            if distância < 25:
                self.game_over = True
                self.jogo_ativo = False
                return
        
        pontos_ganhos = self.labirinto.coletar_pontos(self.pacman.x, self.pacman.y)
        self.pontuação += pontos_ganhos
        
        if self.labirinto.todos_pontos_coletados():
            self.vitória = True
            self.jogo_ativo = False
    
    def processar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE and not self.jogo_ativo:
                    self.reiniciar_jogo()
                elif evento.key == pygame.K_v:
                    if self.voice_recognition.listening:
                        self.parar_reconhecimento_voz()
                    else:
                        self.iniciar_reconhecimento_voz()
                elif self.jogo_ativo:
                    if evento.key == pygame.K_LEFT:
                        self.pacman.próxima_direção = 'esquerda'
                    elif evento.key == pygame.K_RIGHT:
                        self.pacman.próxima_direção = 'direita'
                    elif evento.key == pygame.K_UP:
                        self.pacman.próxima_direção = 'cima'
                    elif evento.key == pygame.K_DOWN:
                        self.pacman.próxima_direção = 'baixo'
        return True
    
    def reiniciar_jogo(self):
        self.pacman = Pacman(60, 60)
        self.labirinto = Labirinto()
        self.fantasmas = [
            Fantasma(700, 500, VERMELHO),
            Fantasma(600, 300, ROSA),
            Fantasma(150, 150, CIANO),
            Fantasma(650, 450, LARANJA)
        ]
        self.pontuação = 0
        self.jogo_ativo = True
        self.game_over = False
        self.vitória = False
    
    def update(self):
        if self.jogo_ativo:
            self.pacman.update(self.labirinto)
            for fantasma in self.fantasmas:
                fantasma.update(self.labirinto)
            self.verificar_colisões()
    
    def draw(self):
        self.tela.fill(PRETO)
        
        self.labirinto.draw(self.tela)
        self.pacman.draw(self.tela)
        for fantasma in self.fantasmas:
            fantasma.draw(self.tela)
        
        texto_pontuação = self.font.render(f"Pontuação: {self.pontuação}", True, BRANCO)
        self.tela.blit(texto_pontuação, (10, 10))
        
        status_voz = "ATIVO" if self.voice_recognition.listening else "INATIVO"
        cor_status = VERDE if self.voice_recognition.listening else VERMELHO
        texto_voz = self.font_pequena.render(f"Voz: {status_voz}", True, cor_status)
        self.tela.blit(texto_voz, (10, 50))
        
        if self.jogo_ativo:
            instrucoes = [
                "Comandos de voz: 'esquerda', 'direita', 'cima', 'baixo'",
            ]
            for i, instrucao in enumerate(instrucoes):
                texto = self.font_pequena.render(instrucao, True, BRANCO)
                self.tela.blit(texto, (10, ALTURA - 60 + i * 25))
        
        if self.game_over:
            overlay = pygame.Surface((LARGURA, ALTURA))
            overlay.set_alpha(180)
            overlay.fill(VERMELHO)
            self.tela.blit(overlay, (0, 0))
            
            texto_game_over = self.font.render("GAME OVER", True, BRANCO)
            texto_reiniciar = self.font_pequena.render("Pressione ESPAÇO para reiniciar", True, BRANCO)
            
            self.tela.blit(texto_game_over, (LARGURA//2 - texto_game_over.get_width()//2, ALTURA//2 - 50))
            self.tela.blit(texto_reiniciar, (LARGURA//2 - texto_reiniciar.get_width()//2, ALTURA//2))
        
        elif self.vitória:
            overlay = pygame.Surface((LARGURA, ALTURA))
            overlay.set_alpha(180)
            overlay.fill(VERDE)
            self.tela.blit(overlay, (0, 0))
            
            texto_vitoria = self.font.render("VITÓRIA!", True, BRANCO)
            texto_pontuacao_final = self.font_pequena.render(f"Pontuação Final: {self.pontuação}", True, BRANCO)
            texto_reiniciar = self.font_pequena.render("Pressione ESPAÇO para jogar novamente", True, BRANCO)
            
            self.tela.blit(texto_vitoria, (LARGURA//2 - texto_vitoria.get_width()//2, ALTURA//2 - 75))
            self.tela.blit(texto_pontuacao_final, (LARGURA//2 - texto_pontuacao_final.get_width()//2, ALTURA//2 - 25))
            self.tela.blit(texto_reiniciar, (LARGURA//2 - texto_reiniciar.get_width()//2, ALTURA//2 + 25))
        
        pygame.display.flip()
    
    def executar(self):
        print("Pac-Man iniciado!")
        print("Comandos de voz: 'esquerda', 'direita', 'cima', 'baixo', 'parar'")
        print("Controles do teclado: Setas para mover, V para ativar/desativar voz")
        print("Pressione V para ativar o reconhecimento de voz")
        
        rodando = True
        while rodando:
            rodando = self.processar_eventos()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        self.parar_reconhecimento_voz()
        pygame.quit()

if __name__ == "__main__":
    print("Pac-Man")
    print("=" * 40)
    
    try:
        jogo = Game()
        jogo.executar()
    except Exception as e:
        print(f"Erro ao executar o jogo: {e}")