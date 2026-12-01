# CAMADA: DTO
# RESPONSABILIDADE: regra de senha. O BCrypt só aceita 72 bytes, e letra
#                   acentuada ocupa mais de um. Espaços fazem parte da senha.
# SITUAÇÃO: implementada.
from typing import Annotated

from pydantic import AfterValidator, Field, StringConstraints
from pydantic_core import PydanticCustomError

LIMITE_DE_BYTES = 72


def conferir_bytes(senha: str) -> str:
    if len(senha.encode()) > LIMITE_DE_BYTES:
        raise PydanticCustomError("senha_longa", "A senha passa de 72 bytes")
    if "\0" in senha:
        raise PydanticCustomError("senha_invalida", "A senha tem um caractere inválido")
    return senha


Senha = Annotated[str, StringConstraints(strip_whitespace=False), AfterValidator(conferir_bytes)]
SenhaNova = Annotated[Senha, Field(min_length=8)]
