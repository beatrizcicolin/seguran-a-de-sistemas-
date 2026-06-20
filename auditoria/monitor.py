"""
SecureChain Audit - Monitoramento de Integridade de Arquivos
================================================================
Calcula e armazena hashes SHA-256 dos arquivos em /documentos, compara
periodicamente com os valores de referência e registra na blockchain
qualquer alteração, exclusão ou inclusão de arquivo.
"""

import hashlib
import json
import os
import sys
import time

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "blockchain"))
from blockchain import Blockchain  # noqa: E402

DOCUMENTOS_DIR = os.path.join(os.path.dirname(__file__), "..", "documentos")
REFERENCIA_FILE = os.path.join(os.path.dirname(__file__), "referencia_hashes.json")


def calcular_hash_arquivo(caminho):
    sha256 = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(8192), b""):
            sha256.update(bloco)
    return sha256.hexdigest()


def listar_arquivos():
    arquivos = {}
    for raiz, _dirs, nomes in os.walk(DOCUMENTOS_DIR):
        for nome in nomes:
            caminho = os.path.join(raiz, nome)
            rel = os.path.relpath(caminho, DOCUMENTOS_DIR)
            arquivos[rel] = calcular_hash_arquivo(caminho)
    return arquivos


def carregar_referencia():
    if os.path.exists(REFERENCIA_FILE):
        with open(REFERENCIA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def salvar_referencia(hashes):
    with open(REFERENCIA_FILE, "w", encoding="utf-8") as f:
        json.dump(hashes, f, indent=2, ensure_ascii=False)


def inicializar():
    """Calcula e grava os hashes de referência de todos os arquivos atuais."""
    hashes = listar_arquivos()
    salvar_referencia(hashes)
    chain = Blockchain()
    chain.adicionar_evento(f"Monitoramento inicializado: {len(hashes)} arquivo(s) catalogado(s)")
    print(f"Referência inicial gravada para {len(hashes)} arquivo(s).")


def verificar():
    """Compara o estado atual com a referência e registra divergências na blockchain."""
    referencia = carregar_referencia()
    atual = listar_arquivos()
    chain = Blockchain()
    alertas = []

    for arquivo, hash_ref in referencia.items():
        if arquivo not in atual:
            msg = f"ALERTA: arquivo excluído -> {arquivo}"
            alertas.append(msg)
            chain.adicionar_evento(f"Arquivo excluído: {arquivo}")
        elif atual[arquivo] != hash_ref:
            msg = f"ALERTA: arquivo alterado -> {arquivo}"
            alertas.append(msg)
            chain.adicionar_evento(f"Arquivo alterado: {arquivo} (hash divergente)")

    for arquivo in atual:
        if arquivo not in referencia:
            msg = f"ALERTA: arquivo novo incluído -> {arquivo}"
            alertas.append(msg)
            chain.adicionar_evento(f"Arquivo incluído: {arquivo}")

    salvar_referencia(atual)  # atualiza a referência após o ciclo de verificação

    if alertas:
        print(f"\n[{len(alertas)} alerta(s) detectado(s)]")
        for a in alertas:
            print(" -", a)
    else:
        print("Nenhuma alteração detectada. Integridade preservada.")

    return alertas


def monitorar_continuo(intervalo_segundos=30):
    print(f"Monitoramento contínuo iniciado (intervalo de {intervalo_segundos}s). Ctrl+C para interromper.")
    try:
        while True:
            verificar()
            time.sleep(intervalo_segundos)
    except KeyboardInterrupt:
        print("\nMonitoramento interrompido pelo usuário.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "init":
        inicializar()
    elif len(sys.argv) > 1 and sys.argv[1] == "watch":
        intervalo = int(sys.argv[2]) if len(sys.argv) > 2 else 30
        monitorar_continuo(intervalo)
    else:
        verificar()
