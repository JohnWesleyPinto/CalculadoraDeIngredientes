#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Launcher para a interface gráfica (GUI) da Calculadora de Otimização de Pizzas.
Inicia um servidor web local seguro e abre automaticamente a GUI responsiva
no navegador padrão do usuário. Não requer nenhuma biblioteca de terceiros.
"""

import http.server
import os
import socketserver
import sys
import threading
import webbrowser

PORTA = 8000
if len(sys.argv) > 1:
    try:
        PORTA = int(sys.argv[1])
    except ValueError:
        print(f"[!] Porta fornecida inválida: {sys.argv[1]}. Usando a padrão: 8000")

DIRETORIO_ATUAL = os.path.dirname(os.path.abspath(__file__))


class GerenciadorRequisicaoCustomizado(http.server.SimpleHTTPRequestHandler):
    """
    Handler customizado para servir arquivos estáticos a partir do diretório
    correto do projeto, desativando o cache do navegador para facilitar os testes.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRETORIO_ATUAL, **kwargs)

    def end_headers(self) -> None:
        # Desativa cache de desenvolvimento no navegador
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def abrir_navegador() -> None:
    """
    Abre o navegador padrão apontando para o servidor local após o arranque.
    """
    url_gui = f"http://localhost:{PORTA}"
    print(f"\n[+] Abrindo a interface gráfica no seu navegador padrão: {url_gui}")
    webbrowser.open(url_gui)


def main() -> None:
    # Registra uma thread de timer para abrir o navegador 1 segundo após o servidor iniciar
    threading.Timer(1.0, abrir_navegador).start()

    # Configura e inicia o servidor TCP
    socketserver.TCPServer.allow_reuse_address = True
    try:
        with socketserver.TCPServer(("", PORTA), GerenciadorRequisicaoCustomizado) as servidor:
            print("=" * 70)
            print(f"      SERVIDOR WEB LOCAL DA CALCULADORA DE OTIMIZAÇÃO DE PIZZAS")
            print("=" * 70)
            print(f" Servidor rodando em: http://localhost:{PORTA}")
            print(" Servindo arquivos de:", DIRETORIO_ATUAL)
            print("\n >> Pressione Ctrl+C para encerrar o servidor local a qualquer momento.")
            print("=" * 70)
            
            servidor.serve_forever()
            
    except KeyboardInterrupt:
        print("\n[!] Encerrando o servidor local por interrupção do usuário. Até mais!")
    except Exception as erro:
        print(f"\n[!] Ocorreu um erro ao iniciar o servidor: {erro}")


if __name__ == "__main__":
    main()
