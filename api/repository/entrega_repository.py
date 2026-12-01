# CAMADA: Repository
# RESPONSABILIDADE: ler e gravar entregas no banco. Só o Service chama esta classe.
#                   A consulta por atividade e aluno é a que sustenta a R3.
# ROTAS ATENDIDAS: as de /entregas em docs/contrato-da-api.md.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from api.config.banco import obter_sessao
from api.dto.entrega_filtro_dto import EntregaFiltroDTO
from api.model.atividade import Atividade
from api.model.entrega import Entrega
from api.repository.paginacao import paginar


class EntregaRepository:
    def __init__(self, sessao: Annotated[Session, Depends(obter_sessao)]):
        self.sessao = sessao

    def save(self, entrega: Entrega) -> Entrega:
        self.sessao.add(entrega)
        self.sessao.commit()
        return entrega

    def delete(self, entrega: Entrega) -> None:
        self.sessao.delete(entrega)
        self.sessao.commit()

    def exists_by_aluno_id(self, aluno_id: int) -> bool:
        return bool(self.sessao.scalar(select(exists().where(Entrega.aluno_id == aluno_id))))

    def exists_by_atividade_id(self, atividade_id: int) -> bool:
        consulta = select(exists().where(Entrega.atividade_id == atividade_id))
        return bool(self.sessao.scalar(consulta))

    def find_by_id(self, entrega_id: int) -> Entrega | None:
        return self.sessao.get(Entrega, entrega_id)

    def find_page(self, filtro: EntregaFiltroDTO) -> tuple[list[Entrega], int]:
        consulta = select(Entrega)
        if filtro.atividade_id:
            consulta = consulta.where(Entrega.atividade_id == filtro.atividade_id)
        if filtro.aluno_id:
            consulta = consulta.where(Entrega.aluno_id == filtro.aluno_id)
        if filtro.turma_id:
            consulta = consulta.join(Entrega.atividade).where(
                Atividade.turma_id == filtro.turma_id
            )
        if filtro.atrasada is not None:
            consulta = consulta.where(Entrega.atrasada.is_(filtro.atrasada))
        if filtro.corrigida is not None:
            consulta = consulta.where(Entrega.corrigida_em.is_not(None) == filtro.corrigida)
        colunas = {"id": Entrega.id, "entregueEm": Entrega.entregue_em, "nota": Entrega.nota}
        return paginar(self.sessao, consulta, filtro, colunas)

    def find_by_turma_id(self, turma_id: int) -> list[Entrega]:
        consulta = select(Entrega).join(Entrega.atividade).where(Atividade.turma_id == turma_id)
        return list(self.sessao.scalars(consulta))

    def exists_by_atividade_id_and_aluno_id(self, atividade_id: int, aluno_id: int) -> bool:
        consulta = select(
            exists().where(Entrega.atividade_id == atividade_id, Entrega.aluno_id == aluno_id)
        )
        return bool(self.sessao.scalar(consulta))