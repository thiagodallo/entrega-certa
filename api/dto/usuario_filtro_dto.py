# CAMADA: DTO
# RESPONSABILIDADE: filtros, ordenação e página da listagem de usuários.
# ROTAS ATENDIDAS: GET /usuarios.
# SITUAÇÃO: implementada.
from typing import Literal

from pydantic import Field

from api.dto.paginacao_dto import PaginacaoDTO, TextoDeFiltro


class UsuarioFiltroDTO(PaginacaoDTO):
    sort: str = Field(default="id,asc", pattern=r"^(id|nome|email),(asc|desc)$")
    nome: TextoDeFiltro | None = None
    email: TextoDeFiltro | None = None
    papel: Literal["PROFESSOR", "ALUNO"] | None = None
