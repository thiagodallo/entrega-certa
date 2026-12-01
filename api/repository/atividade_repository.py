# CAMADA: Repository
# RESPONSABILIDADE: ler e gravar atividades no banco. Só o Service chama esta classe.
# ROTAS ATENDIDAS: as de /atividades em docs/contrato-da-api.md, e POST /entregas,
#                  que busca a atividade pelo id.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config.banco import obter_sessao
from api.dto.atividade_filtro_dto import AtividadeFiltroDTO
from api.model.atividade import Atividade
from api.repository.paginacao import paginar


class AtividadeRepository:
    def __init__(self, sessao: Annotated[Session, Depends(obter_sessao)]):
        self.sessao = sessao

    def save(self, atividade: Atividade) -> Atividade:
        self.sessao.add(atividade)
        self.sessao.commit()
        return atividade

    def delete(self, atividade: Atividade) -> None:
        self.sessao.delete(atividade)
        self.sessao.commit()

    def find_by_id(self, atividade_id: int) -> Atividade | None:
        return self.sessao.get(Atividade, atividade_id)

    def find_page(self, filtro: AtividadeFiltroDTO) -> tuple[list[Atividade], int]:
        consulta = select(Atividade)
        if filtro.titulo:
            consulta = consulta.where(Atividade.titulo.icontains(filtro.titulo, autoescape=True))
        if filtro.turma_id:
            consulta = consulta.where(Atividade.turma_id == filtro.turma_id)
        if filtro.prazo_de:
            consulta = consulta.where(Atividade.prazo >= filtro.prazo_de)
        if filtro.prazo_ate:
            consulta = consulta.where(Atividade.prazo <= filtro.prazo_ate)
        colunas = {
            "id": Atividade.id,
            "titulo": Atividade.titulo,
            "prazo": Atividade.prazo,
            "notaMaxima": Atividade.nota_maxima,
        }
        return paginar(self.sessao, consulta, filtro, colunas)

    def find_all(self) -> list[Atividade]:
        return list(self.sessao.scalars(select(Atividade).order_by(Atividade.id)))
