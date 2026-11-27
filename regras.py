"""Regras do jogo Procurando o Tesouro (independentes do OpenGL)."""

import random


TAMANHO = 6
TOTAL_JOGADAS = TAMANHO * TAMANHO
INICIOS = [(0, 0), (5, 5), (0, 5), (5, 0)]


class Partida:
    """Controla o tabuleiro, as pontuacoes e a vez dos jogadores."""

    def __init__(self, quantidade, semente=None):
        if quantidade not in (2, 3, 4):
            raise ValueError("A partida precisa de 2, 3 ou 4 jogadores.")

        self.quantidade = quantidade
        self.jogadas = 0
        self.vez = 0
        self.terminou = False
        self.mensagem = "Jogador 1: use W, A, S, D para andar."
        self.jogadores = [
            {"posicao": INICIOS[i], "pontos": 0, "invisivel": False}
            for i in range(quantidade)
        ]
        self.revelado = [[False] * TAMANHO for _ in range(TAMANHO)]
        self.dono = [[None] * TAMANHO for _ in range(TAMANHO)]

        # Arredondamento dos percentuais de 36 casas:
        # 5% -> 2 pistas; 10% -> 4 armadilhas (2 de cada tipo).
        # Das 30 casas restantes, 24 tem diamante e 6 estao vazias.
        itens = (
            ["pista"] * 2
            + ["tunel"] * 2
            + ["esconderijo"] * 2
            + ["diamante"] * 24
            + ["vazio"] * 6
        )
        sorteio = random.Random(semente)
        sorteio.shuffle(itens)
        self.mina = []
        for linha in range(TAMANHO):
            linha_itens = []
            for coluna in range(TAMANHO):
                tipo = itens[linha * TAMANHO + coluna]
                quilates = sorteio.randint(1, 10) if tipo == "diamante" else 0
                linha_itens.append({"tipo": tipo, "quilates": quilates})
            self.mina.append(linha_itens)

    def mover(self, delta_linha, delta_coluna):
        """Move um quadro na vertical/horizontal. Retorna True se foi valido."""
        if self.terminou:
            return False
        if abs(delta_linha) + abs(delta_coluna) != 1:
            return False

        jogador = self.jogadores[self.vez]
        linha, coluna = jogador["posicao"]
        nova_linha = linha + delta_linha
        nova_coluna = coluna + delta_coluna
        if not (0 <= nova_linha < TAMANHO and 0 <= nova_coluna < TAMANHO):
            self.mensagem = "Movimento invalido: limite do tabuleiro."
            return False

        numero = self.vez + 1
        jogador["invisivel"] = False  # Volta a aparecer na proxima jogada.
        jogador["posicao"] = (nova_linha, nova_coluna)
        self.dono[nova_linha][nova_coluna] = self.vez

        if self.revelado[nova_linha][nova_coluna]:
            self.mensagem = f"Jogador {numero}: quadro ja explorado (sem novo premio)."
        else:
            self.revelado[nova_linha][nova_coluna] = True
            item = self.mina[nova_linha][nova_coluna]
            tipo = item["tipo"]

            if tipo == "diamante":
                jogador["pontos"] += item["quilates"]
                self.mensagem = f"Jogador {numero} achou {item['quilates']} quilates!"
            elif tipo == "pista":
                jogador["pontos"] += 3
                self.mensagem = f"Jogador {numero}: pista! +3 quilates."
            elif tipo == "tunel":
                jogador["pontos"] = max(0, jogador["pontos"] - 10)
                self.mensagem = f"Jogador {numero}: tunel sem saida! -10 quilates."
            elif tipo == "esconderijo":
                jogador["invisivel"] = True
                for outro in self.jogadores:
                    if outro is not jogador:
                        outro["pontos"] = max(0, outro["pontos"] - 5)
                self.mensagem = (
                    f"Jogador {numero}: esconderijo! Invisivel; rivais perdem 5."
                )
            else:
                self.mensagem = f"Jogador {numero}: quadro vazio."

        self.jogadas += 1
        if self.jogadas == TOTAL_JOGADAS:
            self.terminou = True
        else:
            self.vez = (self.vez + 1) % self.quantidade
        return True

    def ranking(self):
        """Indices dos jogadores, do maior para o menor numero de pontos."""
        return sorted(
            range(self.quantidade),
            key=lambda i: (-self.jogadores[i]["pontos"], i),
        )

    def vencedores(self):
        maior = max(j["pontos"] for j in self.jogadores)
        return [i + 1 for i, j in enumerate(self.jogadores) if j["pontos"] == maior]
