#!/bin/bash
###############################################################################
# SecureChain Audit - Backup Seguro Automatizado
#
# Compacta o diretório /documentos, criptografa o arquivo com AES-256 (openssl)
# e registra o evento de backup na blockchain (via blockchain_cli.py) e em log
# local com data, tamanho do arquivo e status da operação.
###############################################################################

set -euo pipefail

# Resolve o diretório do projeto independentemente de onde o script é chamado
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOCUMENTOS_DIR="$PROJECT_ROOT/documentos"
BACKUP_DIR="$PROJECT_ROOT/backup"
LOG_FILE="$BACKUP_DIR/backup.log"
DATA_HORA="$(date +%Y-%m-%d_%H-%M-%S)"
ARQUIVO_TAR="$BACKUP_DIR/backup_${DATA_HORA}.tar.gz"
ARQUIVO_CRIPTO="${ARQUIVO_TAR}.enc"

# Senha de criptografia: pode ser definida via variável de ambiente
# SECURECHAIN_BACKUP_PASS; caso ausente, solicita interativamente.
SENHA="${SECURECHAIN_BACKUP_PASS:-}"

registrar_log() {
    echo "$(date -Iseconds) | $1" >> "$LOG_FILE"
}

registrar_blockchain() {
    python3 "$PROJECT_ROOT/blockchain/blockchain_cli.py" "$1" || \
        registrar_log "AVISO: falha ao registrar evento na blockchain"
}

echo "=== SecureChain Audit - Backup Seguro ==="

if [ ! -d "$DOCUMENTOS_DIR" ]; then
    echo "Diretório de documentos não encontrado: $DOCUMENTOS_DIR" >&2
    registrar_log "ERRO: diretório de documentos inexistente"
    exit 1
fi

# 1) Compactação
echo "[1/3] Compactando $DOCUMENTOS_DIR ..."
tar -czf "$ARQUIVO_TAR" -C "$PROJECT_ROOT" "documentos"

# 2) Criptografia simétrica (AES-256-CBC via OpenSSL)
echo "[2/3] Criptografando backup com AES-256 ..."
if [ -z "$SENHA" ]; then
    read -rsp "Senha para criptografia do backup: " SENHA
    echo
fi

openssl enc -aes-256-cbc -salt -pbkdf2 -in "$ARQUIVO_TAR" -out "$ARQUIVO_CRIPTO" -pass pass:"$SENHA"
rm -f "$ARQUIVO_TAR"  # remove o tar.gz não criptografado

TAMANHO=$(du -h "$ARQUIVO_CRIPTO" | cut -f1)

# 3) Log e registro na blockchain
echo "[3/3] Registrando evento ..."
registrar_log "BACKUP OK | arquivo=$(basename "$ARQUIVO_CRIPTO") | tamanho=$TAMANHO"
registrar_blockchain "Backup executado: $(basename "$ARQUIVO_CRIPTO") (tamanho=$TAMANHO, AES-256-CBC)"

echo "Backup concluído: $ARQUIVO_CRIPTO ($TAMANHO)"
echo "Log: $LOG_FILE"
