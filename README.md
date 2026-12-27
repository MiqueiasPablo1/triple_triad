# Triple Triad (Tkinter)

```bash
python main.py
```
Precisa de Python 3 com Tkinter (no Linux: `sudo apt install python3-tk`). Não usa bibliotecas externas.

## Como jogar
Clique em **mostrar mão** e depois em uma casa livre. Com a regra Order, a primeira carta já vem selecionada.
A mão do adversário fica escondida. Azul = Jogador 1, verde = Jogador 2; borda amarela = carta selecionada ou recém-capturada.

## Regras extras
Swap, Order, Combo (toda carta capturada ataca as vizinhas) e Sudden Death.

## Arquivos
| Arquivo | Conteúdo |
| --- | --- |
| `modelo.py` | Carta, Jogador, Tabuleiro e captura (da Unidade 01) |
| `jogo.py` | Turnos e regras extras, sem entrada/saída |
| `interface.py` | Layout, desenho e tratamento de eventos |
| `cartas.py` | Leitura de `assets/cards/cards.csv` |
