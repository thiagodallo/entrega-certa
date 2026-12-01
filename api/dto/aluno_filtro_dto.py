# CAMADA: DTO
# RESPONSABILIDADE: filtros, ordenação e página da listagem de alunos.
# ROTAS ATENDIDAS: GET /alunos.
# SITUAÇÃO: implementada.
from pydantic import Field

from api.dto.paginacao_dto import IdDeFiltro, PaginacaoDTO, TextoDeFiltro


class AlunoFiltroDTO(PaginacaoDTO):
    sort: str = Field(default="id,asc", pattern=r"^(id|nome|email),(asc|desc)$")
    nome: TextoDeFiltro | None = None
    email: TextoDeFiltro | None = None
    turma_id: IdDeFiltro | None = None
