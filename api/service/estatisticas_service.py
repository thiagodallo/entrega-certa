# CAMADA: Service
# RESPONSABILIDADE: calcular as estatísticas de entrega de uma turma (aplicação
#                   prática: Visualização de Dados).
# REGRAS: cada aluno deve uma entrega por atividade. Quem não entregou está pendente
#         enquanto a R2 ainda aceita entrega, e perdeu depois disso. O aproveitamento
#         compara a nota com a nota máxima, para juntar atividades de pesos diferentes.
#         Só o professor da turma vê as estatísticas dela.
# ROTAS ATENDIDAS: GET /turmas/{id}/estatisticas.
# SITUAÇÃO: implementada.
from collections import Counter
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Annotated

from fastapi import Depends

from api.dto.aluno_resumo_response_dto import AlunoResumoResponseDTO
from api.dto.estatisticas_response_dto import (
    AlunoEmRiscoDTO,
    EstatisticasAtividadeDTO,
    EstatisticasResponseDTO,
)
from api.dto.situacao_entregas_dto import SituacaoEntregasDTO
from api.mapper.turma_mapper import TurmaMapper
from api.model.aluno import Aluno
from api.model.atividade import Atividade
from api.model.entrega import Entrega
from api.model.usuario import Usuario
from api.repository.entrega_repository import EntregaRepository
from api.repository.turma_repository import TurmaRepository
from api.service.entrega_service import TOLERANCIA_DE_ATRASO
from api.service.permissoes import exigir_professor_da_turma
from api.service.turma_nao_encontrada_exception import TurmaNaoEncontradaException


class EstatisticasService:
    def __init__(
        self,
        turma_repository: Annotated[TurmaRepository, Depends()],
        entrega_repository: Annotated[EntregaRepository, Depends()],
        turma_mapper: Annotated[TurmaMapper, Depends()],
    ):
        self.turma_repository = turma_repository
        self.entrega_repository = entrega_repository
        self.turma_mapper = turma_mapper

    def calcular(self, turma_id: int, usuario: Usuario) -> EstatisticasResponseDTO:
        turma = self.turma_repository.find_by_id(turma_id)
        if turma is None:
            raise TurmaNaoEncontradaException(turma_id)
        exigir_professor_da_turma(usuario, turma)
        hoje = datetime.now().date()
        alunos = sorted(turma.alunos, key=lambda aluno: aluno.id)
        atividades = sorted(turma.atividades, key=lambda item: (item.prazo, item.id))
        entregas = self.entrega_repository.find_by_turma_id(turma_id)
        return EstatisticasResponseDTO(
            turma=self.turma_mapper.to_response(turma),
            total_alunos=len(alunos),
            total_atividades=len(atividades),
            entregas=self._resumir(atividades, entregas, len(alunos), hoje),
            atividades=[
                self._resumir_atividade(atividade, entregas, len(alunos), hoje)
                for atividade in atividades
            ],
            alunos_em_risco=self._listar_em_risco(alunos, atividades, entregas, hoje),
        )

    def _resumir_atividade(
        self, atividade: Atividade, entregas: list[Entrega], total_alunos: int, hoje: date
    ) -> EstatisticasAtividadeDTO:
        da_atividade = [item for item in entregas if item.atividade_id == atividade.id]
        return EstatisticasAtividadeDTO(
            id=atividade.id,
            titulo=atividade.titulo,
            prazo=atividade.prazo,
            entregas=self._resumir([atividade], da_atividade, total_alunos, hoje),
        )

    def _resumir(
        self,
        atividades: list[Atividade],
        entregas: list[Entrega],
        total_alunos: int,
        hoje: date,
    ) -> SituacaoEntregasDTO:
        recebidas = Counter(entrega.atividade_id for entrega in entregas)
        faltando = {item.id: total_alunos - recebidas[item.id] for item in atividades}
        perdidas = sum(faltando[item.id] for item in atividades if self._encerrou(item, hoje))
        atrasadas = sum(entrega.atrasada for entrega in entregas)
        return SituacaoEntregasDTO(
            esperadas=total_alunos * len(atividades),
            no_prazo=len(entregas) - atrasadas,
            atrasadas=atrasadas,
            pendentes=sum(faltando.values()) - perdidas,
            perdidas=perdidas,
            aguardando_correcao=sum(entrega.corrigida_em is None for entrega in entregas),
            aproveitamento_medio=self._calcular_aproveitamento(entregas),
        )

    def _listar_em_risco(
        self,
        alunos: list[Aluno],
        atividades: list[Atividade],
        entregas: list[Entrega],
        hoje: date,
    ) -> list[AlunoEmRiscoDTO]:
        encerradas = {item.id for item in atividades if self._encerrou(item, hoje)}
        feitas = Counter(item.aluno_id for item in entregas if item.atividade_id in encerradas)
        em_risco = [
            AlunoEmRiscoDTO(
                aluno=AlunoResumoResponseDTO(id=aluno.id, nome=aluno.nome),
                entregas_perdidas=len(encerradas) - feitas[aluno.id],
            )
            for aluno in alunos
            if feitas[aluno.id] < len(encerradas)
        ]
        return sorted(em_risco, key=lambda item: -item.entregas_perdidas)

    def _encerrou(self, atividade: Atividade, hoje: date) -> bool:
        return hoje > atividade.prazo + TOLERANCIA_DE_ATRASO

    def _calcular_aproveitamento(self, entregas: list[Entrega]) -> float | None:
        corrigidas = [item for item in entregas if item.nota is not None]
        if not corrigidas:
            return None
        soma = sum(item.nota / item.atividade.nota_maxima for item in corrigidas)
        media = soma / len(corrigidas) * 100
        return float(media.quantize(Decimal("0.01"), ROUND_HALF_UP))
