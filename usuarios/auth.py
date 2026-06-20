"""
SecureChain Audit - Módulo de Autenticação
=============================================
Cadastro e login de usuários com perfis (admin / analista / visitante),
armazenamento de senhas com hash (bcrypt) e registro de eventos na blockchain.

Princípios aplicados:
  - Zero Trust: toda ação exige verificação de identidade e perfil ativo.
  - Menor privilégio: cada perfil só pode chamar funções compatíveis com seu papel.
"""

import json
import os
import sys

try:
    import bcrypt
except ImportError:
    print("Dependência 'bcrypt' não encontrada. Instale com: pip3 install bcrypt")
    sys.exit(1)

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "blockchain"))
from blockchain import Blockchain  # noqa: E402

USUARIOS_FILE = os.path.join(os.path.dirname(__file__), "..", "usuarios", "usuarios.json")
PERFIS_VALIDOS = {"admin", "analista", "visitante"}


class GerenciadorAutenticacao:
    def __init__(self):
        self.chain = Blockchain()
        self.usuarios = self._carregar_usuarios()
        self.sessao_ativa = None  # {"usuario": str, "perfil": str}

    # ----------------------------------------------------------------- #
    def _carregar_usuarios(self):
        if os.path.exists(USUARIOS_FILE):
            with open(USUARIOS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _salvar_usuarios(self):
        os.makedirs(os.path.dirname(USUARIOS_FILE), exist_ok=True)
        with open(USUARIOS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.usuarios, f, indent=2, ensure_ascii=False)

    # ----------------------------------------------------------------- #
    # Cadastro
    # ----------------------------------------------------------------- #
    def cadastrar_usuario(self, nome: str, senha: str, perfil: str) -> bool:
        if perfil not in PERFIS_VALIDOS:
            print(f"Perfil inválido. Use um de: {PERFIS_VALIDOS}")
            return False
        if nome in self.usuarios:
            print("Usuário já existe.")
            return False
        if not nome or not senha:
            print("Nome e senha não podem ser vazios (validação de entrada).")
            return False

        hash_senha = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt())
        self.usuarios[nome] = {
            "senha_hash": hash_senha.decode("utf-8"),
            "perfil": perfil,
        }
        self._salvar_usuarios()
        self.chain.adicionar_evento(f"Usuário criado: '{nome}' (perfil={perfil})")
        print(f"Usuário '{nome}' cadastrado com perfil '{perfil}'.")
        return True

    # ----------------------------------------------------------------- #
    # Login
    # ----------------------------------------------------------------- #
    def login(self, nome: str, senha: str) -> bool:
        usuario = self.usuarios.get(nome)
        if not usuario:
            self.chain.adicionar_evento(f"Tentativa de acesso negada: usuário '{nome}' inexistente")
            print("Usuário ou senha inválidos.")
            return False

        senha_ok = bcrypt.checkpw(senha.encode("utf-8"), usuario["senha_hash"].encode("utf-8"))
        if not senha_ok:
            self.chain.adicionar_evento(f"Tentativa de acesso negada para usuário '{nome}' (senha incorreta)")
            print("Usuário ou senha inválidos.")
            return False

        self.sessao_ativa = {"usuario": nome, "perfil": usuario["perfil"]}
        self.chain.adicionar_evento(f"Login realizado: usuário '{nome}' (perfil={usuario['perfil']})")
        print(f"Login bem-sucedido. Bem-vindo, {nome} ({usuario['perfil']}).")
        return True

    def logout(self):
        if self.sessao_ativa:
            self.chain.adicionar_evento(f"Logout: usuário '{self.sessao_ativa['usuario']}'")
            self.sessao_ativa = None

    # ----------------------------------------------------------------- #
    # Controle de acesso (menor privilégio)
    # ----------------------------------------------------------------- #
    def exige_perfil(self, perfis_permitidos):
        if not self.sessao_ativa:
            print("Acesso negado: nenhuma sessão ativa.")
            return False
        if self.sessao_ativa["perfil"] not in perfis_permitidos:
            self.chain.adicionar_evento(
                f"Acesso negado: usuário '{self.sessao_ativa['usuario']}' "
                f"(perfil={self.sessao_ativa['perfil']}) tentou ação restrita."
            )
            print("Acesso negado: perfil sem permissão para esta ação.")
            return False
        return True


def menu():
    gerenciador = GerenciadorAutenticacao()
    while True:
        print("\n=== SecureChain Audit - Autenticação ===")
        print("1. Cadastrar usuário")
        print("2. Login")
        print("3. Logout")
        print("4. Sair")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            nome = input("Nome de usuário: ").strip()
            senha = input("Senha: ").strip()
            perfil = input("Perfil (admin/analista/visitante): ").strip()
            gerenciador.cadastrar_usuario(nome, senha, perfil)
        elif opcao == "2":
            nome = input("Nome de usuário: ").strip()
            senha = input("Senha: ").strip()
            gerenciador.login(nome, senha)
        elif opcao == "3":
            gerenciador.logout()
            print("Sessão encerrada.")
        elif opcao == "4":
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()
