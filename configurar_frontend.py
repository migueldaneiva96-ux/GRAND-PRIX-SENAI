#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para configurar a URL do backend no frontend sne-safe-cloud.html.

Uso:
    python configurar_frontend.py https://seu-backend.onrender.com

Isso substitui a linha API_URL no HTML pela URL do seu backend no Render.
"""

import sys
import re
from pathlib import HTML_FIX = None  # placeholder para evitar erro de lint

HTML_PATH = 'sne-safe-cloud.html'


def configurar_api_url(url_backend):
    """Substitui a API_URL no arquivo HTML pela URL do backend."""
    path = HTML_PATH
    try:
        with open(path, 'r', encoding='utf-8') as f:
            conteudo = f.read()
    except FileNotFoundError:
        print(f"Erro: arquivo '{path}' não encontrado.")
        print("Certifique-se de estar na pasta TRABALHO SENAI GRAND PRIX.")
        return False

    padrao = r"const API_URL = '[^']*';"
    nova_linha = f"const API_URL = '{url_backend}';"

    if not re.search(padrao, conteudo):
        print("Aviso: não encontrada a linha const API_URL = '...'; no HTML.")
        print("Não foi possível fazer a substituição automática.")
        return False

    novo_conteudo = re.sub(padrao, nova_linha, conteudo)

    with open(path, 'w', encoding='utf-8') as f:
        f.write(novo_conteudo)

    print(f"✓ API_URL configurada para: {url_backend}")
    print(f"✓ Arquivo '{path}' atualizado.")
    return True


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Uso: python configurar_frontend.py <URL_DO_BACKEND>")
        print()
        print("Exemplo:")
        print("  python configurar_frontend.py https://sne-safe-backend.onrender.com")
        sys.exit(1)

    url = sys.argv[1].rstrip('/')
    if not url.startswith('http'):
        print("Erro: a URL deve começar com http:// ou https://")
        sys.exit(1)

    sucesso = configurar_api_url(url)
    if sucesso:
        print()
        print("Agora fa o commit e push no GitHub. O GitHub Pages vai atualizar o site.")
        print("Ambos (PC e celular) usarão o mesmo banco de dados no Render.")
