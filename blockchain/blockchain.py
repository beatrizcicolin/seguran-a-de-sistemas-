"""
SecureChain Audit - Módulo de Blockchain de Auditoria
========================================================
Implementa uma blockchain simplificada para registro imutável de eventos
de auditoria (logins, alterações de arquivos, backups, criação de usuários, etc).

Cada bloco contém:
    - id              : identificador sequencial único
    - timestamp        : data/hora em ISO 8601
    - evento           : descrição textual do evento
    - hash_anterior     : hash SHA-256 do bloco anterior (encadeamento)
    - hash_atual        : hash SHA-256 calculado sobre os campos do bloco
"""

import hashlib
import json
import os
from datetime import datetime, timezone

CHAIN_FILE = os.path.join(os.path.dirname(__file__), "chain.json")


class Bloco:
    def __init__(self, id_bloco, evento, hash_anterior, timestamp=None):
        self.id = id_bloco
        self.timestamp = timestamp or datetime.now(timezone.utc).isoformat()
        self.evento = evento
        self.hash_anterior = hash_anterior
        self.hash_atual = self.calcular_hash()

    def calcular_hash(self):
        """Calcula o SHA-256 sobre os campos determinísticos do bloco."""
        conteudo = f"{self.id}{self.timestamp}{self.evento}{self.hash_anterior}"
        return hashlib.sha256(conteudo.encode("utf-8")).hexdigest()

    def to_dict(self):
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "evento": self.evento,
            "hash_anterior": self.hash_anterior,
            "hash_atual": self.hash_atual,
        }

    @staticmethod
    def from_dict(d):
        b = Bloco(d["id"], d["evento"], d["hash_anterior"], d["timestamp"])
        # Preserva o hash gravado (para permitir detecção de adulteração)
        b.hash_atual = d["hash_atual"]
        return b


class Blockchain:
    def __init__(self, caminho=CHAIN_FILE):
        self.caminho = caminho
        self.blocos = []
        self._carregar_ou_inicializar()

    # ----------------------------------------------------------------- #
    # Persistência
    # ----------------------------------------------------------------- #
    def _carregar_ou_inicializar(self):
        if os.path.exists(self.caminho):
            with open(self.caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
            self.blocos = [Bloco.from_dict(b) for b in dados]
        else:
            self._criar_bloco_genesis()

    def _salvar(self):
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in self.blocos], f, indent=2, ensure_ascii=False)

    def _criar_bloco_genesis(self):
        genesis = Bloco(0, "GENESIS - inicialização da blockchain SecureChain Audit", "0" * 64)
        self.blocos = [genesis]
        self._salvar()

    # ----------------------------------------------------------------- #
    # Operações principais
    # ----------------------------------------------------------------- #
    def adicionar_evento(self, evento: str) -> Bloco:
        """Cria e adiciona um novo bloco com o evento informado."""
        ultimo = self.blocos[-1]
        novo = Bloco(ultimo.id + 1, evento, ultimo.hash_atual)
        self.blocos.append(novo)
        self._salvar()
        return novo

    def validar_cadeia(self):
        """
        Percorre toda a cadeia verificando:
          1) hash_atual recalculado == hash_atual armazenado (adulteração direta)
          2) hash_atual do bloco N == hash_anterior do bloco N+1 (quebra de encadeamento)
        Retorna (bool_valida, lista_de_problemas)
        """
        problemas = []
        for i, bloco in enumerate(self.blocos):
            hash_recalculado = bloco.calcular_hash()
            if hash_recalculado != bloco.hash_atual:
                problemas.append(
                    f"Bloco {bloco.id}: hash armazenado não corresponde ao conteúdo "
                    f"(possível adulteração). Esperado={hash_recalculado[:16]}... "
                    f"Encontrado={bloco.hash_atual[:16]}..."
                )
            if i > 0:
                anterior = self.blocos[i - 1]
                if bloco.hash_anterior != anterior.hash_atual:
                    problemas.append(
                        f"Bloco {bloco.id}: quebra de encadeamento com bloco {anterior.id}."
                    )
        return (len(problemas) == 0, problemas)

    def imprimir_cadeia(self):
        for b in self.blocos:
            print(f"[{b.id}] {b.timestamp} | {b.evento}")
            print(f"    hash_anterior: {b.hash_anterior}")
            print(f"    hash_atual   : {b.hash_atual}\n")


# ----------------------------------------------------------------------- #
# Execução direta para testes manuais
# ----------------------------------------------------------------------- #
if __name__ == "__main__":
    chain = Blockchain()
    chain.adicionar_evento("Teste manual: execução direta de blockchain.py")
    chain.imprimir_cadeia()
    valida, problemas = chain.validar_cadeia()
    print("Cadeia válida?", valida)
    for p in problemas:
        print(" -", p)
