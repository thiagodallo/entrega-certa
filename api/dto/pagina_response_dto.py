# CAMADA: DTO
# RESPONSABILIDADE: uma página de resultados, com os nomes do Page do Spring Data.
# ROTAS ATENDIDAS: as listagens de /turmas, /alunos, /atividades e /entregas.
# SITUAÇÃO: implementada.
from typing import Generic, TypeVar

from pydantic import Field

from api.dto.base_dto import BaseDTO
from api.dto.paginacao_dto import PaginacaoDTO

Item = TypeVar("Item")


class PaginaResponseDTO(BaseDTO, Generic[Item]):
    content: list[Item]
    page: int = Field(examples=[0])
    size: int = Field(examples=[20])
    total_elements: int = Field(examples=[1])
    total_pages: int = Field(examples=[1])

    @classmethod
    def montar(
        cls, itens: list[Item], total: int, paginacao: PaginacaoDTO
    ) -> "PaginaResponseDTO[Item]":
        return cls(
            content=itens,
            page=paginacao.page,
            size=paginacao.size,
            total_elements=total,
            total_pages=(total + paginacao.size - 1) // paginacao.size,
        )
