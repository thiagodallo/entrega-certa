# CAMADA: DTO
# RESPONSABILIDADE: o que a API devolve sobre um usuário. Nunca inclui a senha.
# ROTAS ATENDIDAS: POST /auth/cadastro e POST /alunos/{id}/acesso.
# SITUAÇÃO: implementada.
from api.dto.base_dto import BaseDTO


class UsuarioResponseDTO(BaseDTO):
    id: int
    nome: str
    email: str
    papel: str
    aluno_id: int | None
