"""
SecureChain Audit - CLI utilitária de blockchain
====================================================
Permite que scripts Bash (como backup.sh) registrem eventos na blockchain
sem precisar de um interpretador Python interativo.

Uso:
    python3 blockchain_cli.py "descrição do evento"
    python3 blockchain_cli.py --validar
"""

import sys
from blockchain import Blockchain


def main():
    chain = Blockchain()

    if len(sys.argv) < 2:
        print("Uso: python3 blockchain_cli.py \"evento\"  |  --validar")
        sys.exit(1)

    if sys.argv[1] == "--validar":
        valido, problemas = chain.validar_cadeia()
        print("Cadeia válida?", valido)
        for p in problemas:
            print(" -", p)
        sys.exit(0 if valido else 2)

    evento = " ".join(sys.argv[1:])
    bloco = chain.adicionar_evento(evento)
    print(f"Evento registrado no bloco {bloco.id}: {evento}")


if __name__ == "__main__":
    main()
