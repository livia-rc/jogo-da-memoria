import os
import pygame 
import random 

pasta = r'C:\Users\livia\OneDrive\Anexos\AssistivaProjeto1\imagens'

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_GRAY = (211, 211, 211)
BLUE = (200, 220, 255)

pygame.init()
info = pygame.display.Info()
WINDOW_LARGURA = info.current_w
WINDOW_ALTURA = info.current_h

tela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption('Jogo da Memória')


class Grade(pygame.sprite.Sprite):
    def __init__(self, nome_arquivo, x, y, tamanho):
        super().__init__()

        self.nome = nome_arquivo.split('.')[0]
        self.tamanho = tamanho

        self.imagem_original = pygame.image.load(os.path.join(pasta, nome_arquivo))
        self.imagem_original = pygame.transform.scale(self.imagem_original, (tamanho, tamanho))

        self.imagem_traseira = pygame.Surface((tamanho, tamanho))
        self.imagem_traseira.fill(BLACK)

        self.imagem = self.imagem_traseira
        self.rect = self.imagem.get_rect(topleft=(x, y))
        self.mostrar = False
        self.encontrada = False

    def update(self):
        self.imagem = self.imagem_original if self.mostrar or self.encontrada else self.imagem_traseira

    def mostra(self):
        if not self.encontrada:
            self.mostrar = True

    def esconde(self):
        if not self.encontrada:
            self.mostrar = False


class Menu:
    def __init__(self, tela, largura, altura):
        self.tela = tela
        self.largura = largura
        self.altura = altura

        self.fonte_titulo = pygame.font.Font(None, 80)
        self.fonte_botao = pygame.font.Font(None, 60)

        y_base = altura - 200 

        self.botao_jogar = pygame.Rect(largura // 2 - 150, y_base, 300, 80)
        self.botao_sair  = pygame.Rect(largura // 2 - 150, y_base + 110, 300, 80)


    def draw(self):
        self.tela.fill((200, 220, 255))

        titulo = self.fonte_titulo.render("JOGO DA MEMÓRIA", True, BLACK)
        titulo_rect = titulo.get_rect(center=(self.largura//2, 150))
        self.tela.blit(titulo, titulo_rect)

        pygame.draw.rect(self.tela, (0, 150, 255), self.botao_jogar)
        texto_jogar = self.fonte_botao.render("JOGAR", True, WHITE)
        self.tela.blit(texto_jogar, texto_jogar.get_rect(center=self.botao_jogar.center))

        pygame.draw.rect(self.tela, (255, 50, 50), self.botao_sair)
        texto_sair = self.fonte_botao.render("SAIR", True, WHITE)
        self.tela.blit(texto_sair, texto_sair.get_rect(center=self.botao_sair.center))

        pygame.display.update()

    def verificar_clique(self, pos):
        if self.botao_jogar.collidepoint(pos):
            return "jogar"
        if self.botao_sair.collidepoint(pos):
            return "sair"
        return None


# =====================================================================
#   JOGO
# =====================================================================
class Jogo:
    def __init__(self):
        self.nivel = 1
        self.nivel_completo = False

        self.todas_imagens = [
            f for f in os.listdir(pasta)
            if os.path.isfile(os.path.join(pasta, f))
        ]

        self.espacamento = 20
        self.distancia_topo_carta = 160

        self.grade_grupo = pygame.sprite.Group()
        self.flipped = []
        self.block = False

        self.gerar_nivel(self.nivel)

    def gerar_nivel(self, nivel):

        # ------------------------------
        # TAMANHO DINÂMICO DAS CARTAS
        # ------------------------------
        if nivel < 4:
            self.imagem_largura = self.imagem_altura = 128
        elif nivel < 7:
            self.imagem_largura = self.imagem_altura = 100
        else:
            self.imagem_largura = self.imagem_altura = 80

        self.nivel_completo = False
        self.linhas = nivel + 1
                # Número total de cartas que serão colocadas na grade
        self.oceano = self.selecionar_aleatoriamente_oceano(nivel)
        total_cartas = len(self.oceano)

        if nivel < 4:
            # comportamento antigo para níveis 1, 2 e 3
            self.linhas = nivel + 1
            self.colunas = 4

        else:
            # -----------------------------
            # A partir do nível 4:
            # linhas fixas, colunas aumentam.
            # -----------------------------

            self.linhas = 4   # <<< FIXA o número de linhas como quiseres

        # cálculo automático de colunas necessárias
        self.colunas = total_cartas // self.linhas
        if total_cartas % self.linhas != 0:
            self.colunas += 1


        self.oceano = self.selecionar_aleatoriamente_oceano(nivel)
        self.gerar_grade(self.oceano)

    def gerar_grade(self, oceano):
        self.grade_grupo.empty()
        self.flipped = []
        self.block = False

        largura_total = (self.colunas * (self.imagem_largura + self.espacamento))
        inicio_x = (WINDOW_LARGURA - largura_total) // 2
        inicio_y = self.distancia_topo_carta

        indice = 0
        for linha in range(self.linhas):
            for coluna in range(self.colunas):
                if indice >= len(oceano):
                    break

                x = inicio_x + coluna * (self.imagem_largura + self.espacamento)
                y = inicio_y + linha * (self.imagem_altura + self.espacamento)

                carta = Grade(oceano[indice], x, y, self.imagem_largura)
                self.grade_grupo.add(carta)
                indice += 1

    def selecionar_aleatoriamente_oceano(self, nivel):
        quantidade = nivel * 2 + 2
        if quantidade > len(self.todas_imagens):
            quantidade = len(self.todas_imagens) // 2

        oceano = random.sample(self.todas_imagens, quantidade)
        copia = oceano.copy()
        oceano.extend(copia)
        random.shuffle(oceano)
        return oceano

    def verifica_clique(self, pos):
        for carta in self.grade_grupo:
            if carta.rect.collidepoint(pos) and not carta.mostrar and not carta.encontrada:
                carta.mostra()
                self.flipped.append(carta)

                if len(self.flipped) == 2:
                    self.block = True
                    pygame.time.set_timer(pygame.USEREVENT, 1000)
                break

    def processa_pares(self):
        if len(self.flipped) == 2:
            c1, c2 = self.flipped

            if c1.nome == c2.nome:
                c1.encontrada = True
                c2.encontrada = True
            else:
                c1.esconde()
                c2.esconde()

            self.flipped = []
            self.block = False
            pygame.time.set_timer(pygame.USEREVENT, 0)

            if all(c.encontrada for c in self.grade_grupo):
                self.nivel_completo = True

    def update(self, event_list):
        for event in event_list:
            if event.type == pygame.MOUSEBUTTONDOWN and not self.block:
                self.verifica_clique(event.pos)

            elif event.type == pygame.KEYDOWN and self.nivel_completo:
                if event.key == pygame.K_RETURN:
                    self.nivel += 1
                    if self.nivel > 5:
                        self.nivel = 1
                    self.gerar_nivel(self.nivel)

            elif event.type == pygame.USEREVENT:
                self.processa_pares()

        self.grade_grupo.update()
        self.draw()

    def draw(self):
        tela.fill(BLUE)

        titulo = pygame.font.Font(None, 64).render('JOGO DA MEMÓRIA', True, BLACK)
        tela.blit(titulo, titulo.get_rect(midtop=(WINDOW_LARGURA // 2, 20)))

        nivel_txt = pygame.font.Font(None, 44).render(f'NÍVEL: {self.nivel}', True, BLACK)
        tela.blit(nivel_txt, nivel_txt.get_rect(midtop=(WINDOW_LARGURA // 2, 80)))

        info_txt = pygame.font.Font(None, 44).render('Encontre os pares!', True, BLACK)
        tela.blit(info_txt, info_txt.get_rect(midtop=(WINDOW_LARGURA // 2, 120)))

        if self.nivel_completo:
            msg = pygame.font.Font(None, 44).render(
                "NÍVEL COMPLETO! Aperte ENTER para avançar de nível ou ESC para sair do jogo" if self.nivel < 6 else "PARABÉNS, VOCÊ VENCEU!",
                True, BLACK
            )
            tela.blit(msg, msg.get_rect(midbottom=(WINDOW_LARGURA // 2, WINDOW_ALTURA - 20)))

        for carta in self.grade_grupo:
            tela.blit(carta.imagem, carta.rect)


# =====================================================================
#   LOOP PRINCIPAL
# =====================================================================
menu = Menu(tela, WINDOW_LARGURA, WINDOW_ALTURA)
estado = "menu"
jogo = Jogo()
clock = pygame.time.Clock()
running = True

while running:
    eventos = pygame.event.get()

    for event in eventos:
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

        if estado == "menu" and event.type == pygame.MOUSEBUTTONDOWN:
            opcao = menu.verificar_clique(event.pos)
            if opcao == "jogar":
                estado = "jogo"
            elif opcao == "sair":
                running = False

    if estado == "menu":
        menu.draw()

    elif estado == "jogo":
        jogo.update(eventos)
        pygame.display.update()

    clock.tick(60)

pygame.quit()
