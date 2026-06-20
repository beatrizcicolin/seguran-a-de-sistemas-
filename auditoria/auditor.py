"""
SecureChain Audit - Auditoria do Sistema Operacional
========================================================
Coleta dados do sistema (who, last, ss -tulpn, ip a) e salva em
relatório datado no diretório auditoria/relatorios/, registrando
o evento na blockchain.
"""

import os
import subprocess
import sys
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "blockchain"))
from blockchain import Blockchain  # noqa: E402

RELATORIOS_DIR = os.path.join(os.path.dirname(__file__), "relatorios")

COMANDOS = {
    "Usuários conectados (who)": ["who"],
    "Histórico de logins (last)": ["last"],
    "Portas e serviços em escuta (ss -tulpn)": ["ss", "-tulpn"],
    "Interfaces de rede (ip a)": ["ip", "a"],
}


def executar_comando(args):
    try:
        resultado = subprocess.run(args, capture_output=True, text=True, timeout=15)
        saida = resultado.stdout.strip()
        if resultado.returncode != 0:
            saida += f"\n[stderr] {resultado.stderr.strip()}"
        return saida or "(sem saída)"
    except FileNotFoundError:
        return f"[Comando não encontrado: {' '.join(args)}]"
    except Exception as e:
        return f"[Erro ao executar: {e}]"


def gerar_relatorio():
    os.makedirs(RELATORIOS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    caminho = os.path.join(RELATORIOS_DIR, f"auditoria_{timestamp}.txt")

    linhas = [f"SecureChain Audit - Relatório de Auditoria do SO", f"Gerado em: {datetime.now().isoformat()}", "=" * 60]
    for titulo, args in COMANDOS.items():
        linhas.append(f"\n## {titulo}\n")
        linhas.append(executar_comando(args))

    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas))

    chain = Blockchain()
    chain.adicionar_evento(f"Relatório de auditoria do SO gerado: {os.path.basename(caminho)}")

    print(f"Relatório gerado em: {caminho}")
    return caminho


if __name__ == "__main__":
    gerar_relatorio()
