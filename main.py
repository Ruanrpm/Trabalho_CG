"""Procurando o Tesouro - Computacao Grafica / PyOpenGL + FreeGLUT.

Execucao: python main.py
Controles: W A S D (jogador), Q E (gira), Z X (zoom), R (reinicia), M (menu).
"""

import math
import random
import sys

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

from regras import Partida, TAMANHO, TOTAL_JOGADAS


# Cores dos jogadores (RGB); a cor marca tambem os quadros explorados.
CORES = [(0.22, 0.70, 0.98), (1.00, 0.57, 0.23),
         (0.75, 0.46, 1.00), (0.40, 0.94, 0.55)]
LARGURA, ALTURA = 1120, 720
ESPACO = 1.45
partida = None
tela = "menu"  # menu, ajuda, jogo, fim
angulo = 42.0
altura_camera = 48.0
distancia = 16.5
textura_chao = 0
textura_pedra = 0


def coordenadas(linha, coluna):
    """Converte coordenadas da matriz para posicoes no mundo 3D."""
    x = (coluna - (TAMANHO - 1) / 2) * ESPACO
    z = (linha - (TAMANHO - 1) / 2) * ESPACO
    return x, z


def cor(r, g, b, a=1.0):
    glColor4f(r, g, b, a)


def bloco(x, y, z, sx, sy, sz, rgb):
    """Desenha um paralelepipedo usando transformacao e cubo do GLUT."""
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(sx, sy, sz)
    cor(*rgb)
    glutSolidCube(1.0)
    glPopMatrix()


def cone_vertical(raio, altura):
    """O cone do GLUT aponta para Z; giramos para ficar de pe em Y."""
    glPushMatrix()
    glRotatef(-90, 1, 0, 0)
    glutSolidCone(raio, altura, 14, 4)
    glPopMatrix()

# =================================================
#                   Texturas

def textura_procedural(base, variacao, tamanho=64, semente=10):
    """Cria uma imagem RGB simples; nao precisa baixar arquivos externos."""
    sorteio = random.Random(semente)
    pixels = bytearray()
    for y in range(tamanho):
        for x in range(tamanho):
            ruido = sorteio.randint(-variacao, variacao)
            junta = -16 if (x % 16 == 0 or y % 16 == 0) else 0
            for canal in base:
                pixels.append(max(0, min(255, canal + ruido + junta)))

    identificador = glGenTextures(1)

    glBindTexture(GL_TEXTURE_2D, identificador)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR) # Como a textura vai ser apresentada (quando reduzida)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR) # (Quando ampliada)

    #  Comportamente da textura Horizontal e vertical
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    # Envia dados da imagem para o openGl
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, tamanho, tamanho,
                 0, GL_RGB, GL_UNSIGNED_BYTE, bytes(pixels))
    glBindTexture(GL_TEXTURE_2D, 0)
    return identificador

# ====================================================

def quadra_topo(x, z, meia_largura, y, rgb, textura, repeticoes=1):
    """Poligono plano com normal para a iluminacao e coords. de textura."""
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textura)
    cor(*rgb)
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glTexCoord2f(0, 0)
    glVertex3f(x - meia_largura, y, z - meia_largura)
    glTexCoord2f(repeticoes, 0)
    glVertex3f(x + meia_largura, y, z - meia_largura)
    glTexCoord2f(repeticoes, repeticoes)
    glVertex3f(x + meia_largura, y, z + meia_largura)
    glTexCoord2f(0, repeticoes)
    glVertex3f(x - meia_largura, y, z + meia_largura)
    glEnd()
    glBindTexture(GL_TEXTURE_2D, 0)
    glDisable(GL_TEXTURE_2D)


def desenhar_cenario():
    """Chao de pedra e rochas decorativas em torno da mina."""
    quadra_topo(0, 0, 13.0, -0.33, (0.70, 0.65, 0.55),
                textura_chao, repeticoes=13)
    # Muretas na borda do tabuleiro e entrada da mina ao fundo.
    madeira = (0.33, 0.22, 0.13)
    bloco(0, -0.09, -4.60, 9.5, 0.35, 0.30, madeira)
    bloco(0, -0.09, 4.60, 9.5, 0.35, 0.30, madeira)
    bloco(-4.60, -0.09, 0, 0.30, 0.35, 9.5, madeira)
    bloco(4.60, -0.09, 0, 0.30, 0.35, 9.5, madeira)

    # Rochedos que circundam o mapa: vao alem da grade, sem atrapalhar.
    sorteio = random.Random(6)
    for i in range(30):
        a = i * math.tau / 30
        raio = 7.1 + sorteio.random() * 1.8
        x, z = math.sin(a) * raio, math.cos(a) * raio
        glPushMatrix()
        glTranslatef(x, 0.20, z)
        glRotatef(sorteio.randrange(360), 0, 1, 0)
        glScalef(0.9 + sorteio.random(), 1.0 + sorteio.random() * 2.1,
                 0.9 + sorteio.random())
        cor(0.27, 0.29, 0.31)
        glutSolidOctahedron()
        glPopMatrix()

    # Portico de madeira na extremidade da mina.
    bloco(-1.8, 1.3, -7.2, 0.45, 2.9, 0.45, madeira)
    bloco(1.8, 1.3, -7.2, 0.45, 2.9, 0.45, madeira)
    bloco(0, 2.8, -7.2, 4.2, 0.4, 0.45, madeira)
    bloco(0, 1.15, -7.42, 3.0, 2.4, 0.18, (0.035, 0.040, 0.05))
    # Duas tochas: esfera amarela sobre uma haste.
    for x in (-2.55, 2.55):
        bloco(x, 1.0, -7.0, 0.13, 1.4, 0.13, madeira)
        glPushMatrix()
        glTranslatef(x, 1.78, -7.0)
        cor(1.0, 0.48, 0.13)
        glutSolidSphere(0.24, 12, 10)
        glPopMatrix()


def diamante(escala=1.0):
    """Um diamante 3D com duas piramides de base quadrada."""
    glPushMatrix()
    glScalef(escala, escala, escala)
    pontas = [(0.32, 0.02, 0), (0, 0.02, 0.32),
              (-0.32, 0.02, 0), (0, 0.02, -0.32)]
    for i in range(4):
        atual, proxima = pontas[i], pontas[(i + 1) % 4]
        cor(*( (0.28, 0.94, 1.0) if i % 2 == 0 else (0.07, 0.57, 0.90)))
        glBegin(GL_TRIANGLES)
        glNormal3f(0, 1, 0)
        glVertex3f(0, 0.48, 0)
        glVertex3fv(atual)
        glVertex3fv(proxima)
        glEnd()
        cor(*( (0.12, 0.42, 0.75) if i % 2 == 0 else (0.16, 0.69, 0.91)))
        glBegin(GL_TRIANGLES)
        glNormal3f(0, -1, 0)
        glVertex3f(0, -0.40, 0)
        glVertex3fv(proxima)
        glVertex3fv(atual)
        glEnd()
    glPopMatrix()


def desenhar_item(tipo, quilates, x, z):
    """Itens distintos em 3D; so desenhados apos descobrir a casa."""
    glPushMatrix()
    glTranslatef(x - 0.30, 0.37, z - 0.26)
    if tipo == "diamante":
        diamante(0.60 + quilates * 0.016)
    elif tipo == "pista":
        cor(0.25, 0.95, 0.40)
        cone_vertical(0.21, 0.62)
        glTranslatef(0, 0.65, 0)
        cor(0.90, 1.0, 0.30)
        glutSolidSphere(0.14, 10, 10)
    elif tipo == "tunel":
        cor(0.93, 0.18, 0.13)
        cone_vertical(0.30, 0.64)
    elif tipo == "esconderijo":
        cor(0.68, 0.25, 0.82)
        glutSolidTorus(0.07, 0.26, 10, 18)
        glTranslatef(0, 0.09, 0)
        cor(0.98, 0.43, 1.0)
        glutSolidSphere(0.13, 12, 10)
    glPopMatrix()


def desenhar_tabuleiro():
    for linha in range(TAMANHO):
        for coluna in range(TAMANHO):
            x, z = coordenadas(linha, coluna)
            dono = None if partida is None else partida.dono[linha][coluna]
            # A cor da casa explorada indica quem passou por ultimo nela.
            tom = (0.80, 0.78, 0.72) if dono is None else CORES[dono]
            bloco(x, -0.13, z, 1.36, 0.25, 1.36, (0.30, 0.25, 0.20))
            quadra_topo(x, z, 0.675, 0.005, tom, textura_pedra)

            if partida and partida.revelado[linha][coluna]:
                item = partida.mina[linha][coluna]
                desenhar_item(item["tipo"], item["quilates"], x, z)


def desenhar_jogadores():
    if partida is None:
        return
    for i, jogador in enumerate(partida.jogadores):
        # O esconderijo realmente oculta o avatar ate a proxima jogada.
        if jogador["invisivel"]:
            continue
        linha, coluna = jogador["posicao"]
        x, z = coordenadas(linha, coluna)
        # Pequeno deslocamento fixo evita sobreposicao de avatares na mesma casa.
        x += 0.17 if i % 2 else -0.17
        z += 0.17 if i >= 2 else -0.17
        glPushMatrix()
        glTranslatef(x, 0.18, z)
        cor(*CORES[i])
        cone_vertical(0.24, 0.53)
        glTranslatef(0, 0.61, 0)
        cor(0.95, 0.82, 0.61)
        glutSolidSphere(0.19, 14, 10)
        glTranslatef(0, 0.20, 0)
        cor(*CORES[i])
        cone_vertical(0.24, 0.23)
        glPopMatrix()

        if tela == "jogo" and i == partida.vez:
            # Indicador do personagem que esta com a vez.
            glPushMatrix()
            glTranslatef(x, 1.54, z)
            cor(1.0, 0.90, 0.27)
            glutSolidSphere(0.10, 12, 8)
            glPopMatrix()


# ======================================================
#               Desenha mundo e controla câmera
def desenhar_mundo():
    largura_mundo = max(420, int(LARGURA * 0.75))
    glViewport(0, 0, largura_mundo, ALTURA)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    # Perspectiva
    gluPerspective(48, largura_mundo / max(1, ALTURA), 0.2, 80)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    horizontal = math.radians(angulo)
    vertical = math.radians(altura_camera)
    # posição 
    cx = distancia * math.sin(horizontal) * math.cos(vertical)
    cy = distancia * math.sin(vertical)
    cz = distancia * math.cos(horizontal) * math.cos(vertical)
    # Posição e orientação da câmera
    gluLookAt(cx, cy, cz, 0, 0, 0, 0, 1, 0)
    glLightfv(GL_LIGHT0, GL_POSITION, (6, 10, 7, 1))
    glLightfv(GL_LIGHT1, GL_POSITION, (-6, 5, -6, 1))
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    desenhar_cenario()
    desenhar_tabuleiro()
    desenhar_jogadores()


def retangulo(x, y, w, h, rgb, alpha=1.0):
    cor(rgb[0], rgb[1], rgb[2], alpha)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()


def texto(x, y, conteudo, tamanho="normal", rgb=(0.93, 0.94, 0.94)):
    fonte = GLUT_BITMAP_HELVETICA_18 if tamanho == "normal" else GLUT_BITMAP_HELVETICA_12
    cor(*rgb)
    glRasterPos2f(x, y)
    for caractere in str(conteudo):
        glutBitmapCharacter(fonte, ord(caractere))


def iniciar_2d():
    glViewport(0, 0, LARGURA, ALTURA)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, LARGURA, 0, ALTURA)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)


def terminar_2d():
    glDisable(GL_BLEND)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def botao(x, y, w, h, rotulo, rgb=(0.21, 0.40, 0.44)):
    retangulo(x, y, w, h, (0.06, 0.08, 0.10), 0.9)
    retangulo(x + 2, y + 2, w - 4, h - 4, rgb, 0.94)
    texto(x + 18, y + h / 2 - 5, rotulo)
    return (x, y, w, h)


def botoes_menu():
    x = LARGURA / 2 - 165
    y = ALTURA / 2 + 32
    return [
        (x, y - i * 58, 330, 46, f"JOGAR COM {n} JOGADORES", n)
        for i, n in enumerate((2, 3, 4))
    ]


# ==================================================
#               Parte grafica da tela

def desenhar_menu():
    retangulo(0, 0, LARGURA, ALTURA, (0.02, 0.035, 0.045), 0.83)
    retangulo(LARGURA / 2 - 223, ALTURA / 2 - 225,
              446, 480, (0.075, 0.105, 0.12), 0.96)
    texto(LARGURA / 2 - 153, ALTURA / 2 + 204, "PROCURANDO O TESOURO")
    texto(LARGURA / 2 - 125, ALTURA / 2 + 174, "Explore a mina de diamantes")
    for x, y, w, h, rotulo, _ in botoes_menu():
        botao(x, y, w, h, rotulo)
    botao(LARGURA / 2 - 165, ALTURA / 2 - 154, 330, 46,
          "COMO JOGAR", (0.36, 0.29, 0.21))
    texto(LARGURA / 2 - 177, ALTURA / 2 - 201,
          "OpenGL  |  Textura  |  Luz  |  Camera", "pequeno")


def desenhar_ajuda():
    retangulo(0, 0, LARGURA, ALTURA, (0.02, 0.03, 0.04), 0.90)
    x, y = LARGURA / 2 - 280, ALTURA / 2 + 175
    texto(x, y, "COMO JOGAR")
    linhas = [
        "W / A / S / D  -  mover o jogador da vez (1 casa)",
        "Q / E  -  girar a camera",
        "Z / X  -  aproximar / distanciar a camera",
        "Setas cima/baixo  -  inclinar a camera",
        "R  -  reiniciar a partida   |   M  -  menu",
        "O item so aparece quando voce entra na casa.",
        "Diamante: +1 a +10   |   Pista: +3",
        "Tunel: -10   |   Esconderijo: rivais -5",
        "Cada casa da premio apenas na primeira descoberta.",
        "Sao 36 jogadas, divididas igualmente entre os jogadores.",
    ]
    for i, linha in enumerate(linhas):
        texto(x, y - 42 - 31 * i, linha)
    botao(LARGURA / 2 - 115, ALTURA / 2 - 230, 230, 45,
          "VOLTAR AO MENU")


def desenhar_placar():
    x = LARGURA * 0.75
    retangulo(x, 0, LARGURA - x, ALTURA, (0.05, 0.075, 0.09), 0.98)
    texto(x + 22, ALTURA - 43, "MINA DE DIAMANTES")
    texto(x + 22, ALTURA - 77,
          f"Jogada {partida.jogadas} / {TOTAL_JOGADAS}")
    texto(x + 22, ALTURA - 108,
          f"Vez do jogador {partida.vez + 1}", rgb=CORES[partida.vez])
    texto(x + 22, ALTURA - 153, "RANKING")
    for posicao, i in enumerate(partida.ranking()):
        jogador = partida.jogadores[i]
        y = ALTURA - 194 - posicao * 66
        retangulo(x + 18, y - 13, LARGURA - x - 35, 55,
                  (0.11, 0.15, 0.16), 1.0)
        retangulo(x + 18, y - 13, 6, 55, CORES[i])
        texto(x + 32, y + 18, f"{posicao + 1}. Jogador {i + 1}", rgb=CORES[i])
        texto(x + 32, y - 4, f"{jogador['pontos']} quilates", "pequeno")
        if jogador["invisivel"]:
            texto(x + 139, y - 4, "INVISIVEL", "pequeno", (0.96, 0.61, 1.0))

    texto(x + 22, 203, "CONTROLES")
    texto(x + 22, 175, "W A S D: andar", "pequeno")
    texto(x + 22, 154, "Q / E: girar a camera", "pequeno")
    texto(x + 22, 133, "Z / X: zoom", "pequeno")
    texto(x + 22, 112, "Setas: inclinar a camera", "pequeno")
    texto(x + 22, 91, "R: reiniciar  |  M: menu", "pequeno")

    retangulo(0, 0, x, 68, (0.04, 0.065, 0.075), 0.97)
    texto(23, 43, "ULTIMA DESCOBERTA", "pequeno", (0.76, 0.80, 0.83))
    texto(23, 20, partida.mensagem, "normal", (0.96, 0.85, 0.50))


def desenhar_fim():
    retangulo(0, 0, LARGURA, ALTURA, (0.025, 0.035, 0.045), 0.86)
    x = LARGURA / 2 - 235
    retangulo(x, ALTURA / 2 - 225, 470, 460, (0.07, 0.10, 0.11), 0.98)
    texto(x + 143, ALTURA / 2 + 189, "FIM DA PARTIDA")
    ganhadores = partida.vencedores()
    legenda = (f"Vencedor: Jogador {ganhadores[0]}" if len(ganhadores) == 1
               else "Empate: " + ", ".join(f"J{n}" for n in ganhadores))
    texto(x + 70, ALTURA / 2 + 151, legenda, rgb=(1, 0.83, 0.36))
    for posicao, i in enumerate(partida.ranking()):
        texto(x + 95, ALTURA / 2 + 99 - posicao * 40,
              f"{posicao + 1}. Jogador {i + 1}: {partida.jogadores[i]['pontos']} quilates",
              rgb=CORES[i])
    botao(x + 75, ALTURA / 2 - 126, 320, 46,
          "JOGAR NOVAMENTE")
    botao(x + 75, ALTURA / 2 - 185, 320, 46,
          "VOLTAR AO MENU", (0.33, 0.28, 0.22))

# ===============
# Desenho da tela
def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    desenhar_mundo()
    iniciar_2d()
    if tela == "menu":
        desenhar_menu()
    elif tela == "ajuda":
        desenhar_ajuda()
    elif tela == "jogo":
        desenhar_placar()
    elif tela == "fim":
        desenhar_fim()
    terminar_2d()
    glutSwapBuffers()

# =================================================


def iniciar_partida(quantidade):
    global partida, tela, angulo, altura_camera, distancia
    partida = Partida(quantidade)
    tela = "jogo"
    angulo, altura_camera, distancia = 42.0, 48.0, 16.5
    glutPostRedisplay()


def teclado(tecla, x, y):
    global tela, angulo, distancia
    chave = tecla.decode("utf-8", errors="ignore").lower()
    if chave == "\x1b":
        tela = "menu"
    elif tela == "menu":
        if chave in ("2", "3", "4"):
            iniciar_partida(int(chave))
        elif chave == "h":
            tela = "ajuda"
    elif tela == "ajuda":
        if chave in ("m", "\r", " "):
            tela = "menu"
    elif tela == "fim":
        if chave == "r":
            iniciar_partida(partida.quantidade)
        elif chave == "m":
            tela = "menu"
    elif tela == "jogo":
        movimentos = {"w": (-1, 0), "s": (1, 0),
                      "a": (0, -1), "d": (0, 1)}
        if chave in movimentos:
            partida.mover(*movimentos[chave])
            if partida.terminou:
                tela = "fim"
        elif chave == "q":
            angulo -= 10
        elif chave == "e":
            angulo += 10
        elif chave == "z":
            distancia = max(9.0, distancia - 1.0)
        elif chave == "x":
            distancia = min(28.0, distancia + 1.0)
        elif chave == "r":
            iniciar_partida(partida.quantidade)
        elif chave == "m":
            tela = "menu"
    glutPostRedisplay()


def setas(tecla, x, y):
    global altura_camera, angulo
    if tela == "jogo":
        if tecla == GLUT_KEY_UP:
            altura_camera = min(78.0, altura_camera + 5)
        elif tecla == GLUT_KEY_DOWN:
            altura_camera = max(20.0, altura_camera - 5)
        elif tecla == GLUT_KEY_LEFT:
            angulo -= 10
        elif tecla == GLUT_KEY_RIGHT:
            angulo += 10
        glutPostRedisplay()


def dentro(px, py, caixa):
    x, y, w, h = caixa
    return x <= px <= x + w and y <= py <= y + h


def mouse(botao_mouse, estado, x, y):
    global tela
    if botao_mouse != GLUT_LEFT_BUTTON or estado != GLUT_DOWN:
        return
    py = ALTURA - y
    if tela == "menu":
        for bx, by, bw, bh, _, quantidade in botoes_menu():
            if dentro(x, py, (bx, by, bw, bh)):
                iniciar_partida(quantidade)
                return
        if dentro(x, py, (LARGURA / 2 - 165, ALTURA / 2 - 154, 330, 46)):
            tela = "ajuda"
    elif tela == "ajuda":
        if dentro(x, py, (LARGURA / 2 - 115, ALTURA / 2 - 230, 230, 45)):
            tela = "menu"
    elif tela == "fim":
        bx = LARGURA / 2 - 235 + 75
        if dentro(x, py, (bx, ALTURA / 2 - 126, 320, 46)):
            iniciar_partida(partida.quantidade)
            return
        if dentro(x, py, (bx, ALTURA / 2 - 185, 320, 46)):
            tela = "menu"
    glutPostRedisplay()


def redimensionar(largura, altura):
    global LARGURA, ALTURA
    LARGURA, ALTURA = max(600, largura), max(500, altura)
    glViewport(0, 0, LARGURA, ALTURA)
    glutPostRedisplay()

# ===============================================================
#                  Iluminação e profundidade
def inicializar_opengl():
    global textura_chao, textura_pedra
    glClearColor(0.045, 0.055, 0.067, 1)
    
    glEnable(GL_DEPTH_TEST)  # Z-buffer, visto nas aulas. (Quem esta na frente)
    glEnable(GL_NORMALIZE) # Vetores para a iluminação
    glEnable(GL_COLOR_MATERIAL) # Cores dos objetos
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    glShadeModel(GL_SMOOTH) # Suaviza a variação das cores

    # Iluminação
    glLightModelfv(GL_LIGHT_MODEL_AMBIENT, (0.22, 0.22, 0.24, 1)) # Iluminação aombiente global

    # Primeira fonte de luz
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 0.96, 0.86, 1))
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1, 1, 1, 1)) # Reflexão especular da luz

    # Segunda fonte de luz
    glEnable(GL_LIGHT1)
    glLightfv(GL_LIGHT1, GL_DIFFUSE, (0.35, 0.42, 0.62, 1))

    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (0.48, 0.48, 0.48, 1))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 38)
    textura_chao = textura_procedural((92, 78, 66), 29, semente=5)
    textura_pedra = textura_procedural((168, 165, 150), 20, semente=8)


def main():
    # Quando acontece um evento executa a função
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGBA | GLUT_DEPTH)
    glutInitWindowSize(LARGURA, ALTURA)
    glutCreateWindow(b"Procurando o Tesouro - Computacao Grafica")
    inicializar_opengl()
    glutDisplayFunc(display)
    glutReshapeFunc(redimensionar)
    glutKeyboardFunc(teclado)
    glutSpecialFunc(setas)
    glutMouseFunc(mouse)
    glutMainLoop()


if __name__ == "__main__":
    main()
