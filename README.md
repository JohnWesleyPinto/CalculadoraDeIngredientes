# John's Pizzaria - Otimizador de Produção 🍕

Projeto desenvolvido para a disciplina de **Sistemas de Apoio à Gestão**.

## 🎯 Propósito
Este projeto utiliza Programação Linear para calcular a combinação ideal de produção de pizzas (Muçarela e Calabresa) a fim de maximizar o lucro, respeitando os limites dos ingredientes em estoque.

## 📦 Conteúdo do Projeto
- `index.html`: Interface gráfica interativa (GUI) com cálculos e relatórios de consumo em tempo real.
- `otimizar_pizzaria.py`: Executável de linha de comando (CLI) para exibir comparativos tabulares no terminal.
- `otimizar_pizzaria_gui.py`: Servidor local para abrir a interface gráfica automaticamente no navegador.

## 🛠️ Stack Utilizada
- **Frontend**: HTML5, CSS3 e JavaScript.
- **Backend / CLI**: Python 3.

## ⚙️ Como Executar

### Interface Gráfica (Navegador)
Dê um duplo clique no arquivo `index.html` ou inicie o servidor local no terminal:
```bash
python3 otimizar_pizzaria_gui.py
```

### Linha de Comando (Terminal)
```bash
# Executar em kg (padrão)
python3 otimizar_pizzaria.py

# Executar em gramas (g)
python3 otimizar_pizzaria.py -u g
```
