# CAMADA: Service
# RESPONSABILIDADE: cadastrar, listar, buscar, atualizar e remover turmas.
# REGRAS: só o professor da turma atualiza ou remove, e turma com alunos ou
#         atividades não pode ser removida. Lança TurmaNaoEncontradaException
#         quando o id não existe.
# ROTAS ATENDIDAS: POST e GET /turmas, GET, PUT e DELETE /turmas/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends

from api.dto.pagina_response_dto import PaginaResponseDTO
from api.dto.turma_filtro_dto import TurmaFiltroDTO
from api.dto.turma_request_dto import TurmaRequestDTO
from api.dto.turma_response_dto import TurmaResponseDTO
from api.mapper.turma_mapper import TurmaMapper
from api.model.turma import Turma
from api.model.usuario import Usuario
from api.repository.turma_repository import TurmaRepository
from api.service.permissoes import exigir_professor, exigir_professor_da_turma
from api.service.regra_de_negocio_exception import RegraDeNegocioException
from api.service.turma_nao_encontrada_exception import TurmaNaoEncontradaException


class TurmaService:
    def __init__(
        self,
        repository: Annotated[TurmaRepository, Depends()],
        mapper: Annotated[TurmaMapper, Depends()],
    ):
        self.repository = repository
        self.mapper = mapper

    def criar(self, request: TurmaRequestDTO, usuario: Usuario) -> TurmaResponseDTO:
        exigir_professor(usuario)
        turma = self.repository.save(self.mapper.to_entity(request, usuario.id))
        return self.mapper.to_response(turma)

    def listar(self, filtro: TurmaFiltroDTO) -> PaginaResponseDTO[TurmaResponseDTO]:
        itens, total = self.repository.find_page(filtro)
        return PaginaResponseDTO[TurmaResponseDTO].montar(
            self.mapper.to_response_list(itens), total, filtro
        )

    def buscar_por_id(self, turma_id: int) -> TurmaResponseDTO:
        return self.mapper.to_response(self._buscar_turma(turma_id))

    def atualizar(
        self, turma_id: int, request: TurmaRequestDTO, usuario: Usuario
    ) -> TurmaResponseDTO:
        turma = self._buscar_turma(turma_id)
        exigir_professor_da_turma(usuario, turma)
        self.mapper.update_entity(turma, request)
        return self.mapper.to_response(self.repository.save(turma))

    def remover(self, turma_id: int, usuario: Usuario) -> None:
        turma = self._buscar_turma(turma_id)
        exigir_professor_da_turma(usuario, turma)
        if turma.alunos or turma.atividades:
            raise RegraDeNegocioException(
                "A turma tem alunos ou atividades e não pode ser removida"
            )
        self.repository.delete(turma)

    def _buscar_turma(self, turma_id: int) -> Turma:
        turma = self.repository.find_by_id(turma_id)
        if turma is None:
            raise TurmaNaoEncontradaException(turma_id)
        return turma
