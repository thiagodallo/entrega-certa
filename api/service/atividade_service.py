# CAMADA: Service
# RESPONSABILIDADE: cadastrar, listar, buscar, atualizar e remover atividades.
# REGRAS: nenhuma regra numerada. Garante que a turma existe (404). O prazo e a
#         nota máxima gravados aqui são a base de R2 e R4 em EntregaService, por
#         isso não mudam depois da primeira entrega. A turma também não muda, e
#         a atividade não pode ser removida.
# ROTAS ATENDIDAS: POST e GET /atividades, GET, PUT e DELETE /atividades/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends

from api.dto.atividade_filtro_dto import AtividadeFiltroDTO
from api.dto.atividade_request_dto import AtividadeRequestDTO
from api.dto.atividade_response_dto import AtividadeResponseDTO
from api.dto.pagina_response_dto import PaginaResponseDTO
from api.mapper.atividade_mapper import AtividadeMapper
from api.model.atividade import Atividade
from api.model.turma import Turma
from api.model.usuario import Usuario
from api.repository.atividade_repository import AtividadeRepository
from api.repository.entrega_repository import EntregaRepository
from api.repository.turma_repository import TurmaRepository
from api.service.atividade_nao_encontrada_exception import AtividadeNaoEncontradaException
from api.service.permissoes import exigir_professor_da_turma
from api.service.regra_de_negocio_exception import RegraDeNegocioException
from api.service.turma_nao_encontrada_exception import TurmaNaoEncontradaException


class AtividadeService:
    def __init__(
        self,
        repository: Annotated[AtividadeRepository, Depends()],
        turma_repository: Annotated[TurmaRepository, Depends()],
        entrega_repository: Annotated[EntregaRepository, Depends()],
        mapper: Annotated[AtividadeMapper, Depends()],
    ):
        self.repository = repository
        self.turma_repository = turma_repository
        self.entrega_repository = entrega_repository
        self.mapper = mapper

    def criar(self, request: AtividadeRequestDTO, usuario: Usuario) -> AtividadeResponseDTO:
        turma = self._buscar_turma(request.turma_id)
        exigir_professor_da_turma(usuario, turma)
        atividade = self.repository.save(self.mapper.to_entity(request, turma))
        return self.mapper.to_response(atividade)

    def listar(self, filtro: AtividadeFiltroDTO) -> PaginaResponseDTO[AtividadeResponseDTO]:
        itens, total = self.repository.find_page(filtro)
        return PaginaResponseDTO[AtividadeResponseDTO].montar(
            self.mapper.to_response_list(itens), total, filtro
        )

    def buscar_por_id(self, atividade_id: int) -> AtividadeResponseDTO:
        return self.mapper.to_response(self._buscar_atividade(atividade_id))

    def atualizar(
        self, atividade_id: int, request: AtividadeRequestDTO, usuario: Usuario
    ) -> AtividadeResponseDTO:
        atividade = self._buscar_atividade(atividade_id)
        exigir_professor_da_turma(usuario, atividade.turma)
        turma = self._buscar_turma(request.turma_id)
        exigir_professor_da_turma(usuario, turma)
        tem_entregas = self.entrega_repository.exists_by_atividade_id(atividade_id)
        if tem_entregas and self._muda_avaliacao(atividade, request):
            raise RegraDeNegocioException(
                "A atividade já tem entregas: prazo, nota máxima e turma não podem mudar"
            )
        self.mapper.update_entity(atividade, request, turma)
        return self.mapper.to_response(self.repository.save(atividade))

    def remover(self, atividade_id: int, usuario: Usuario) -> None:
        atividade = self._buscar_atividade(atividade_id)
        exigir_professor_da_turma(usuario, atividade.turma)
        if self.entrega_repository.exists_by_atividade_id(atividade_id):
            raise RegraDeNegocioException("A atividade tem entregas e não pode ser removida")
        self.repository.delete(atividade)

    def _muda_avaliacao(self, atividade: Atividade, request: AtividadeRequestDTO) -> bool:
        atual = (atividade.prazo, atividade.nota_maxima, atividade.turma_id)
        return atual != (request.prazo, request.nota_maxima, request.turma_id)

    def _buscar_atividade(self, atividade_id: int) -> Atividade:
        atividade = self.repository.find_by_id(atividade_id)
        if atividade is None:
            raise AtividadeNaoEncontradaException(atividade_id)
        return atividade

    def _buscar_turma(self, turma_id: int) -> Turma:
        turma = self.turma_repository.find_by_id(turma_id)
        if turma is None:
            raise TurmaNaoEncontradaException(turma_id)
        return turma
