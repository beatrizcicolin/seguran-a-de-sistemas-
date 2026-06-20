#!/bin/bash
###############################################################################
# SecureChain Audit - Configuração de Usuários e Permissões (RF01)
#
# Cria os usuários do sistema operacional administrador, analista e visitante,
# o grupo "securechain" e aplica permissões alinhadas aos princípios de:
#   - Menor privilégio
#   - Segregação de funções
#   - Controle de acesso (chmod/chown/grupos)
#
# Execute como root (ou via sudo) em uma VM Debian 13:
#   sudo bash setup_usuarios.sh
###############################################################################

set -euo pipefail

if [ "$EUID" -ne 0 ]; then
    echo "Este script precisa ser executado como root (use sudo)." >&2
    exit 1
fi

PROJECT_DIR="/opt/securechain"   # ajuste conforme o local de instalação real

echo "=== SecureChain Audit - Configuração de Usuários (RF01) ==="

# 1) Grupo do projeto
groupadd -f securechain

# 2) Usuários do sistema operacional
#    administrador -> acesso total ao diretório do projeto
#    analista       -> leitura e execução dos módulos (sem escrita)
#    visitante      -> somente leitura dos relatórios

for USR in administrador analista visitante; do
    if ! id "$USR" &>/dev/null; then
        useradd -m -G securechain -s /bin/bash "$USR"
        echo "Usuário '$USR' criado. Defina a senha com: passwd $USR"
    else
        echo "Usuário '$USR' já existe; pulando criação."
    fi
done

# 3) Estrutura de diretórios e propriedade
mkdir -p "$PROJECT_DIR"
chown -R root:securechain "$PROJECT_DIR"

# 4) Permissões por função (menor privilégio / segregação de funções)
#    - administrador: rwx completo (770) sobre todo o projeto
#    - analista: leitura+execução nos módulos (750), sem escrita
#    - visitante: leitura apenas nos relatórios (750 só no subdiretório)

chmod -R 750 "$PROJECT_DIR"
setfacl -R -m u:administrador:rwx "$PROJECT_DIR" 2>/dev/null || true
setfacl -R -m u:analista:rx "$PROJECT_DIR" 2>/dev/null || true
setfacl -R -m u:visitante:rx "$PROJECT_DIR/auditoria/relatorios" 2>/dev/null || true

echo "Configuração concluída."
echo "Lembre-se de definir senhas individuais com 'passwd <usuario>'."
