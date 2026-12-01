# CAMADA: DTO
# RESPONSABILIDADE: a senha inicial que o professor define para o aluno.
# ROTAS ATENDIDAS: POST /alunos/{id}/acesso.
# SITUAÇÃO: implementada.
from api.dto.base_dto import BaseDTO
from api.dto.senha_dto import SenhaNova


class AcessoRequestDTO(BaseDTO):
    senha: SenhaNova
