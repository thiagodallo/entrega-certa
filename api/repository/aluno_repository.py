# CAMADA: Repository
# RESPONSABILIDADE: ler e gravar alunos no banco. Só o Service chama esta classe.
# ROTAS ATENDIDAS: as de /alunos em docs/contrato-da-api.md, e POST /entregas,
#                  que busca o aluno pelo id.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends
from sqlalchemy import delete, exists, select
from sqlalchemy.orm import Session

from api.config.banco import obter_sessao
from api.dto.aluno_filtro_dto import AlunoFiltroDTO
from api.model.aluno import Aluno
from api.model.usuario import Usuario
from api.repository.paginacao import paginar


class AlunoRepository:
    def __init__(self, sessao: Annotated[Session, Depends(obter_sessao)]):
        self.sessao = sessao

    def save(self, aluno: Aluno) -> Aluno:
        self.sessao.add(aluno)
        self.sessao.commit()
        return aluno

    def delete_com_acesso(self, aluno: Aluno) -> None:
        self.sessao.execute(delete(Usuario).where(Usuario.aluno_id == aluno.id))
        self.sessao.delete(aluno)
        self.sessao.commit()

    def find_by_id(self, aluno_id: int) -> Aluno | None:
        return self.sessao.get(Aluno, aluno_id)

    def find_page(self, filtro: AlunoFiltroDTO) -> tuple[list[Aluno], int]:
        consulta = select(Aluno)
        if filtro.nome:
            consulta = consulta.where(Aluno.nome.icontains(filtro.nome, autoescape=True))
        if filtro.email:
            consulta = consulta.where(Aluno.email.icontains(filtro.email, autoescape=True))
        if filtro.turma_id:
            consulta = consulta.where(Aluno.turma_id == filtro.turma_id)
        colunas = {"id": Aluno.id, "nome": Aluno.nome, "email": Aluno.email}
        return paginar(self.sessao, consulta, filtro, colunas)

    def find_all(self) -> list[Aluno]:
        return list(self.sessao.scalars(select(Aluno).order_by(Aluno.id)))

    def exists_by_email(self, email: str) -> bool:
        return bool(self.sessao.scalar(select(exists().where(Aluno.email == email))))
