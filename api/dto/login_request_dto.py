# CAMADA: DTO
# RESPONSABILIDADE: e-mail e senha de quem faz login.
# ROTAS ATENDIDAS: POST /auth/login.
# SITUAÇÃO: implementada.
from pydantic import Field

from api.dto.base_dto import BaseDTO
from api.dto.senha_dto import Senha


class LoginRequestDTO(BaseDTO):
    email: str = Field(max_length=255, examples=["carla@email.com"])
    senha: Senha
