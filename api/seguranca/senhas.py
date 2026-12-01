# CAMADA: Segurança
# RESPONSABILIDADE: gerar e conferir o hash BCrypt das senhas.
# SITUAÇÃO: implementada.
import bcrypt

RODADAS = 12
HASH_FALSO = bcrypt.hashpw(b"conta inexistente", bcrypt.gensalt(RODADAS)).decode()


def gerar_hash(senha: str) -> str:
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt(RODADAS)).decode()


def senha_confere(senha: str, senha_hash: str | None) -> bool:
    confere = bcrypt.checkpw(senha.encode(), (senha_hash or HASH_FALSO).encode())
    return confere and senha_hash is not None
