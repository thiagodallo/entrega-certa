# CAMADA: Segurança
# RESPONSABILIDADE: emitir e conferir o token JWT (assinatura, validade e emissor).
# SITUAÇÃO: implementada.
from datetime import UTC, datetime, timedelta

import jwt

from api.config.ambiente import JWT_SEGREDO

ALGORITMO = "HS256"
EMISSOR = "entrega-certa"
VALIDADE = timedelta(minutes=30)


def emitir_token(usuario_id: int) -> tuple[str, datetime]:
    agora = datetime.now(UTC).replace(microsecond=0)
    expira_em = agora + VALIDADE
    conteudo = {"iss": EMISSOR, "sub": str(usuario_id), "iat": agora, "exp": expira_em}
    return jwt.encode(conteudo, JWT_SEGREDO, algorithm=ALGORITMO), expira_em


def ler_usuario_id(token: str) -> int | None:
    try:
        conteudo = jwt.decode(
            token,
            JWT_SEGREDO,
            algorithms=[ALGORITMO],
            issuer=EMISSOR,
            options={"require": ["exp", "sub", "iss"]},
        )
        return int(conteudo["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None
