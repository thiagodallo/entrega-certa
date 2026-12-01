# CAMADA: DTO
# RESPONSABILIDADE: estatísticas de uma turma: o geral, cada atividade e os alunos que
#                   perderam pelo menos uma entrega.
# ROTAS ATENDIDAS: GET /turmas/{id}/estatisticas.
# SITUAÇÃO: implementada.
from datetime import date

from api.dto.aluno_resumo_response_dto import AlunoResumoResponseDTO
from api.dto.base_dto import BaseDTO
from api.dto.situacao_entregas_dto import SituacaoEntregasDTO
from api.dto.turma_response_dto import TurmaResponseDTO


class EstatisticasAtividadeDTO(BaseDTO):
    id: int
    titulo: str
    prazo: date
    entregas: SituacaoEntregasDTO


class AlunoEmRiscoDTO(BaseDTO):
    aluno: AlunoResumoResponseDTO
    entregas_perdidas: int


class EstatisticasResponseDTO(BaseDTO):
    turma: TurmaResponseDTO
    total_alunos: int
    total_atividades: int
    entregas: SituacaoEntregasDTO
    atividades: list[EstatisticasAtividadeDTO]
    alunos_em_risco: list[AlunoEmRiscoDTO]
