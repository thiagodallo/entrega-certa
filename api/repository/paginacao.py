# CAMADA: Repository
# RESPONSABILIDADE: ordenar, contar e recortar uma consulta em páginas. O id desempata
#                   a ordem, para um item não repetir nem sumir entre as páginas.
# SITUAÇÃO: implementada.
from typing import TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.orm import InstrumentedAttribute, Session

from api.dto.paginacao_dto import PaginacaoDTO

Entidade = TypeVar("Entidade")


def paginar(
    sessao: Session,
    consulta: Select[tuple[Entidade]],
    paginacao: PaginacaoDTO,
    colunas: dict[str, InstrumentedAttribute],
) -> tuple[list[Entidade], int]:
    campo, direcao = paginacao.sort.split(",")
    coluna = colunas[campo]
    ordem = coluna.desc() if direcao == "desc" else coluna.asc()
    total = sessao.scalar(select(func.count()).select_from(consulta.subquery()))
    pagina = (
        consulta.order_by(ordem.nulls_last(), colunas["id"])
        .offset(paginacao.page * paginacao.size)
        .limit(paginacao.size)
    )
    return list(sessao.scalars(pagina)), total
