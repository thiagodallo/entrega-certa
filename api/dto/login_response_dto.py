# CAMADA: DTO
# RESPONSABILIDADE: o token devolvido no login, com o tipo e a validade.
# ROTAS ATENDIDAS: POST /auth/login.
# SITUAÇÃO: implementada.
from datetime import datetime

from api.dto.base_dto import BaseDTO


class LoginResponseDTO(BaseDTO):
    token: str
    tipo: str
    expira_em: datetime
