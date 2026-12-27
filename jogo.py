"""Fluxo da partida e regras extras, sem nenhuma entrada ou saída (a interface só chama estes métodos)."""
import random

from cartas import CARTAS
from modelo import Carta, Jogador, Tabuleiro

REGRAS = {"Swap", "Order", "Combo", "Sudden Death"}


class Jogo:
    def __init__(self):
        self.jogadores = [Jogador(1), Jogador(2)]
        sorteadas = random.sample(CARTAS, 10)
        for k, jogador in enumerate(self.jogadores):
            for numero, *dados in sorteadas[5 * k:5 * k + 5]:
                carta = Carta(*dados)
                carta.numero = numero  # usado para achar a imagem
                jogador.receber(carta)
        self.aviso_swap = self._trocar() if "Swap" in REGRAS else ""
        self._nova_rodada()

    def _trocar(self):
        j1, j2 = self.jogadores
        de_j1 = j1.mao.pop(random.randrange(len(j1.mao)))
        de_j2 = j2.mao.pop(random.randrange(len(j2.mao)))
        j1.receber(de_j2)
        j2.receber(de_j1)
        return f"Swap: {j1.nome} entregou {de_j1.nome} e recebeu {de_j2.nome}."

    def _nova_rodada(self):
        self.tab = Tabuleiro()
        self.atual = random.randrange(2)

    @property
    def jogador(self):
        return self.jogadores[self.atual]

    def pode_escolher(self, i):
        return "Order" not in REGRAS or i == 0

    def terminou(self):
        return not self.tab.livres()

    def jogar(self, i, pos):
        """Aplica a jogada. Devolve (texto, posições capturadas) ou None se for inválida."""
        if pos not in self.tab.livres() or not self.pode_escolher(i):
            return None
        jogador = self.jogador
        donos = {p: c.dono for p, c in enumerate(self.tab.celulas) if c}
        carta = jogador.mao.pop(i)
        diretas, cadeia = self.tab.colocar(carta, pos, combo="Combo" in REGRAS)
        capturadas = {p for p, dono in donos.items() if self.tab.celulas[p].dono is not dono}
        texto = f"{jogador.nome} jogou {carta.nome} e capturou {diretas} carta(s)"
        if cadeia:
            texto += f" + {cadeia} em COMBO"
        self.atual = 1 - self.atual
        return texto + ".", capturadas

    def vencedor(self):
        j1, j2 = self.jogadores
        if j1.pontos == j2.pontos:
            return None
        return j1 if j1.pontos > j2.pontos else j2

    def morte_subita(self):
        for jogador in self.jogadores:
            jogador.mao = [c for c in self.tab.celulas if c.dono is jogador] + jogador.mao
            jogador.pontos = 5
        self._nova_rodada()
