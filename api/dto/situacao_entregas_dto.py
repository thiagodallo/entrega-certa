# CAMADA: DTO
# RESPONSABILIDADE: contagem das entregas esperadas. No prazo, atrasadas, pendentes
#                   (ainda dá para entregar) e perdidas (o prazo da R2 acabou) somam
#                   o total esperado.
# ROTAS ATENDIDAS: GET /turmas/{id}/estatisticas.
# SITUAÇÃO: implementada.
from pydantic import Field

from api.dto.base_dto import BaseDTO


class SituacaoEntregasDTO(BaseDTO):
    esperadas: int = Field(examples=[10])
    no_prazo: int = Field(examples=[5])
    atrasadas: int = Field(examples=[2])
    pendentes: int = Field(examples=[2])
    perdidas: int = Field(examples=[1])
    aguardando_correcao: int = Field(examples=[3])
    aproveitamento_medio: float | None = Field(
        description="Média de nota / nota máxima nas corrigidas, em %", examples=[78.5]
    )
