"""Interface gráfica em Tkinter (paradigma orientado a eventos)."""
import tkinter as tk
from tkinter import messagebox

from cartas import PASTA
from jogo import REGRAS, Jogo

COR = {1: "#2f6fd6", 2: "#2e9e55"}  # Jogador 1 = azul, Jogador 2 = verde
FUNDO, VAZIA, DESTAQUE = "#1d1f27", "#3a3d4a", "#ffd23f"
LADO = 104  # tamanho da carta em pixels


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Triple Triad")
        self.configure(bg=FUNDO)
        self.resizable(False, False)
        self.imagens = {}

        # layout: topo (placar), esquerda e direita (mãos), centro (tabuleiro), base (avisos)
        topo = tk.Frame(self, bg=FUNDO)
        topo.pack(side="top", fill="x", pady=4)
        self.placar = self._rotulo(topo, 18)
        self.turno = self._rotulo(topo, 13)
        base = tk.Frame(self, bg=FUNDO)
        base.pack(side="bottom", fill="x", pady=4)
        self.aviso = self._rotulo(base, 11)
        tk.Button(base, text="Nova partida", command=self.nova_partida).pack()

        self.maos = []
        for lado in ("left", "right"):
            quadro = tk.Frame(self, bg=FUNDO)
            quadro.pack(side=lado, padx=10, anchor="n")
            cartas = [self._canvas(quadro) for _ in range(5)]
            for i, c in enumerate(cartas):
                c.grid(row=i, column=0, pady=1)
                c.bind("<Button-1>", lambda e, j=len(self.maos), i=i: self.clicar_mao(j, i))
            self.maos.append(cartas)

        centro = tk.Frame(self, bg=FUNDO)
        centro.pack(expand=True, padx=10)
        self.casas = []
        for pos in range(9):
            c = self._canvas(centro)
            c.grid(row=pos // 3, column=pos % 3, padx=3, pady=3)
            c.bind("<Button-1>", lambda e, p=pos: self.clicar_casa(p))
            self.casas.append(c)
        self.botao_vez = tk.Button(centro, font=("Arial", 12, "bold"), command=self.revelar)
        self.nova_partida()

    def _rotulo(self, pai, tamanho):
        rotulo = tk.Label(pai, bg=FUNDO, fg="white", font=("Arial", tamanho, "bold"))
        rotulo.pack()
        return rotulo

    def _canvas(self, pai):
        return tk.Canvas(pai, width=LADO, height=LADO, highlightthickness=3,
                         highlightbackground=FUNDO, bg=VAZIA)

    def imagem(self, numero):
        if numero not in self.imagens:
            original = tk.PhotoImage(file=str(PASTA / f"{numero:03}.png"))
            self.imagens[numero] = original.zoom(3).subsample(8)  # 256 px -> 96 px
        return self.imagens[numero]

    def desenhar(self, canvas, carta, oculta=False, destaque=False, apagada=False):
        canvas.delete("all")
        canvas.configure(highlightbackground=DESTAQUE if destaque else FUNDO)
        if carta is None:
            canvas.configure(bg=VAZIA)
            return
        canvas.configure(bg=COR[carta.dono.numero])
        meio = LADO // 2 + 3  # +3 compensa a borda de destaque
        if oculta:
            canvas.create_text(meio, meio, text="?", fill="white", font=("Arial", 36, "bold"))
            return
        canvas.create_image(meio, meio, image=self.imagem(carta.numero))
        canvas.create_rectangle(5, 5, 47, 49, fill="black", stipple="gray75", outline="")
        cima, direita, baixo, esquerda = ["A" if v == 10 else v for v in carta.lados]
        for x, y, valor in ((26, 14, cima), (38, 27, direita), (26, 40, baixo), (14, 27, esquerda)):
            canvas.create_text(x, y, text=valor, fill="white", font=("Arial", 11, "bold"))
        canvas.create_rectangle(3, LADO - 13, LADO + 3, LADO + 3, fill=COR[carta.dono.numero], outline="")
        canvas.create_text(meio, LADO - 5, text=carta.nome, fill="white", font=("Arial", 8))
        if apagada:  # carta bloqueada pela regra Order
            canvas.create_rectangle(0, 0, LADO + 6, LADO + 6, fill="black", stipple="gray50", outline="")

    def atualizar(self, capturadas=()):
        jogo = self.jogo
        j1, j2 = jogo.jogadores
        self.placar.config(text=f"{j1.nome} (azul)  {j1.pontos} x {j2.pontos}  {j2.nome} (verde)")
        fim = jogo.terminou()
        self.turno.config(text="Fim da partida" if fim else f"Vez do {jogo.jogador.nome}",
                          fg="white" if fim else COR[jogo.jogador.numero])
        for p, canvas in enumerate(self.casas):
            self.desenhar(canvas, jogo.tab.celulas[p], destaque=p in capturadas)
        for j, (jogador, cartas) in enumerate(zip(jogo.jogadores, self.maos)):
            visivel = j == jogo.atual and self.revelada
            for i, canvas in enumerate(cartas):
                carta = jogador.mao[i] if i < len(jogador.mao) else None
                self.desenhar(canvas, carta, oculta=not visivel,
                              destaque=visivel and i == self.escolhida,
                              apagada=visivel and not jogo.pode_escolher(i))

    def preparar_vez(self):
        """Esconde as mãos até o próximo jogador confirmar."""
        self.revelada, self.escolhida = False, None
        self.botao_vez.config(text=f"{self.jogo.jogador.nome}: mostrar mão", fg=COR[self.jogo.jogador.numero])
        self.botao_vez.place(relx=0.5, rely=0.5, anchor="center")

    # ---------- tratadores de eventos ----------
    def nova_partida(self):
        self.jogo = Jogo()
        self.preparar_vez()
        regras = ", ".join(sorted(REGRAS))
        self.aviso.config(text=f"Regras: {regras}\n{self.jogo.aviso_swap}")
        self.atualizar()

    def revelar(self):
        self.botao_vez.place_forget()
        self.revelada = True
        self.escolhida = 0 if "Order" in REGRAS else None
        self.atualizar()

    def clicar_mao(self, j, i):
        jogo = self.jogo
        if self.revelada and j == jogo.atual and i < len(jogo.jogador.mao) and jogo.pode_escolher(i):
            self.escolhida = i
            self.atualizar()

    def clicar_casa(self, pos):
        if not self.revelada or self.jogo.terminou():
            return
        if self.escolhida is None:
            self.aviso.config(text="Escolha primeiro uma carta da sua mão.")
            return
        jogada = self.jogo.jogar(self.escolhida, pos)
        if jogada is None:
            self.aviso.config(text="Casa ocupada! Escolha outra.")
            return
        texto, capturadas = jogada
        self.aviso.config(text=texto)
        if self.jogo.terminou():
            self.revelada = False
            self.atualizar(capturadas)
            self.after(600, self.encerrar)
        else:
            self.preparar_vez()
            self.atualizar(capturadas)

    def encerrar(self):
        if not self.jogo.terminou():
            return  # o jogador já começou outra partida
        vencedor = self.jogo.vencedor()
        if vencedor:
            messagebox.showinfo("Resultado", f"{vencedor.nome} venceu!")
        elif "Sudden Death" in REGRAS:
            messagebox.showinfo("Sudden Death", "Empate! Nova rodada com as cartas de cada um.")
            self.jogo.morte_subita()
            self.preparar_vez()
            self.aviso.config(text="Sudden Death!")
            self.atualizar()
        else:
            messagebox.showinfo("Resultado", "Empate!")
