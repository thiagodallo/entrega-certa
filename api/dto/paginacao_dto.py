# CAMADA: DTO
# RESPONSABILIDADE: parâmetros de paginação comuns às listagens e os tipos usados
#                   nos filtros. Cada listagem herda daqui e define o próprio sort.
# SITUAÇÃO: implementada.
from typing import Annotated

from pydantic import Field

from api.dto.base_dto import BaseDTO

MAIOR_BIGINT = 9223372036854775807

TextoDeFiltro = Annotated[str, Field(max_length=255, pattern=r"^[^\x00]*$")]
IdDeFiltro = Annotated[int, Field(gt=0, le=MAIOR_BIGINT)]


class PaginacaoDTO(BaseDTO):
    page: int = Field(default=0, ge=0, le=1_000_000, description="Página, a partir de 0")
    size: int = Field(default=20, ge=1, le=100, description="Itens por página")
    sort: str
