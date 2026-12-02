# CAMADA: DTO
# RESPONSABILIDADE: o que o próprio usuário envia para mudar a conta. A senha atual
#                   é sempre exigida; a nova é opcional.
# ROTAS ATENDIDAS: PUT /usuarios/{id}.
# SITUAÇÃO: implementada.
from pydantic import Field

from api.dto.aluno_request_dto import FORMATO_DE_EMAIL
from api.dto.base_dto import BaseDTO
from api.dto.senha_dto import Senha, SenhaNova


class UsuarioUpdateRequestDTO(BaseDTO):
    nome: str = Field(min_length=1, max_length=255, examples=["Carla Lima"])
    email: str = Field(max_length=255, pattern=FORMATO_DE_EMAIL, examples=["carla@email.com"])
    senha_atual: Senha
    senha_nova: SenhaNova | None = None
