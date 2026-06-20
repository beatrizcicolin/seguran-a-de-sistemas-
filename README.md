# SecureChain Audit

Plataforma de auditoria baseada em blockchain — projeto da disciplina **Segurança
de Sistemas com Blockchain, Criptografia e Auditoria de Eventos**.

## Visão geral

O sistema implementa:

- Controle de usuários no SO (administrador / analista / visitante) com
  segregação de funções e menor privilégio.
- Autenticação em Python com senhas em hash (bcrypt).
- Monitoramento de integridade de arquivos via SHA-256.
- Blockchain de auditoria (encadeamento de blocos via SHA-256).
- Backup automatizado, compactado (`tar.gz`) e criptografado (AES-256 via OpenSSL).
- Auditoria do sistema operacional (`who`, `last`, `ss -tulpn`, `ip a`).
- Validação de integridade da blockchain com detecção de adulteração.

## Estrutura de diretórios

```
securechain/
├── blockchain/
│   ├── blockchain.py        # blocos, encadeamento e validação
│   ├── blockchain_cli.py     # CLI usada pelo backup.sh
│   └── chain.json            # persistência da blockchain
├── auditoria/
│   ├── auditor.py            # coleta who/last/ss/ip a
│   ├── monitor.py            # monitoramento de integridade de arquivos
│   └── relatorios/           # relatórios gerados
├── backup/
│   └── backup.sh             # compactação + criptografia + log
├── logs/
├── documentos/                # arquivos monitorados
├── usuarios/
│   └── auth.py                # cadastro/login com bcrypt
├── setup_usuarios.sh          # criação de usuários do SO (RF01)
└── README.md
```

## Requisitos

- Debian 13 (VM)
- Python 3 + pip
- Pacotes Python: `bcrypt`
- `openssl` (geralmente já presente no Debian)

```bash
sudo apt update
sudo apt install -y python3 python3-pip openssl acl
pip3 install bcrypt
```

## Uso

### 1. Configurar usuários do sistema operacional

```bash
sudo bash setup_usuarios.sh
```

### 2. Cadastro e login de usuários da aplicação

```bash
cd usuarios
python3 auth.py
```

### 3. Inicializar e monitorar integridade de arquivos

```bash
cd auditoria
python3 monitor.py init     # grava hashes de referência
python3 monitor.py          # verifica uma vez
python3 monitor.py watch 30 # monitoramento contínuo (intervalo em segundos)
```

### 4. Gerar relatório de auditoria do sistema operacional

```bash
cd auditoria
python3 auditor.py
```

### 5. Executar backup seguro

```bash
cd backup
SECURECHAIN_BACKUP_PASS="minha-senha-forte" bash backup.sh
```

### 6. Validar a blockchain

```bash
cd blockchain
python3 blockchain_cli.py --validar
```

## Divisão de responsabilidades (preencher pela equipe)

| Integrante | Módulo(s) responsável(eis) |
|---|---|
| (nome) | Blockchain (blockchain.py, validação) |
| (nome) | Autenticação (auth.py) |
| (nome) | Monitoramento de integridade (monitor.py) |
| (nome) | Backup e auditoria do SO (backup.sh, auditor.py) |
| (nome) | Configuração da VM, usuários do SO, relatório técnico |

## Licença / Integridade acadêmica

Projeto desenvolvido para fins acadêmicos. Bibliotecas de terceiros (bcrypt,
hashlib, openssl) são utilizadas conforme permitido pelo enunciado; toda a
lógica de negócio (blockchain, monitoramento, integração entre módulos) é de
autoria da equipe.
