# CAMADA: DTO
# RESPONSABILIDADE: o que se envia para criar a conta de um professor.
# ROTAS ATENDIDAS: POST /auth/cadastro.
# SITUAÇÃO: implementada.
from pydantic import Field

from api.dto.aluno_request_dto import FORMATO_DE_EMAIL
from api.dto.base_dto import BaseDTO
from api.dto.senha_dto import SenhaNova


class CadastroRequestDTO(BaseDTO):
    nome: str = Field(min_length=1, max_length=255, examples=["Carla Lima"])
    email: str = Field(max_length=255, pattern=FORMATO_DE_EMAIL, examples=["carla@email.com"])
    senha: SenhaNova
    codigo_convite: str = Field(min_length=1, max_length=100)
