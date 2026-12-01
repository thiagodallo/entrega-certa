# CAMADA: Repository
# RESPONSABILIDADE: ler e gravar turmas no banco. Só o Service chama esta classe.
# ROTAS ATENDIDAS: as de /turmas em docs/contrato-da-api.md.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.config.banco import obter_sessao
from api.dto.turma_filtro_dto import TurmaFiltroDTO
from api.model.turma import Turma
from api.repository.paginacao import paginar


class TurmaRepository:
    def __init__(self, sessao: Annotated[Session, Depends(obter_sessao)]):
        self.sessao = sessao

    def save(self, turma: Turma) -> Turma:
        self.sessao.add(turma)
        self.sessao.commit()
        return turma

    def delete(self, turma: Turma) -> None:
        self.sessao.delete(turma)
        self.sessao.commit()

    def find_by_id(self, turma_id: int) -> Turma | None:
        return self.sessao.get(Turma, turma_id)

    def find_page(self, filtro: TurmaFiltroDTO) -> tuple[list[Turma], int]:
        consulta = select(Turma)
        if filtro.nome:
            consulta = consulta.where(Turma.nome.icontains(filtro.nome, autoescape=True))
        if filtro.disciplina:
            consulta = consulta.where(
                Turma.disciplina.icontains(filtro.disciplina, autoescape=True)
            )
        if filtro.professor_id:
            consulta = consulta.where(Turma.professor_id == filtro.professor_id)
        colunas = {"id": Turma.id, "nome": Turma.nome, "disciplina": Turma.disciplina}
        return paginar(self.sessao, consulta, filtro, colunas)

    def find_all(self) -> list[Turma]:
        return list(self.sessao.scalars(select(Turma).order_by(Turma.id)))
