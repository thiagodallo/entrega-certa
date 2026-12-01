# CAMADA: Model
# RESPONSABILIDADE: entidade Turma, um grupo de alunos de uma disciplina.
#                   Representa a tabela turmas, criada em V1__criar_turmas.py. O
#                   professor dono da turma entrou em V5__criar_usuarios.py. É o
#                   lado "um" de duas relações: tem vários alunos e várias atividades.
# SITUAÇÃO: implementada.
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, ForeignKey, Identity, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.model.base import Base

if TYPE_CHECKING:
    from api.model.aluno import Aluno
    from api.model.atividade import Atividade


class Turma(Base):
    __tablename__ = "turmas"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    disciplina: Mapped[str] = mapped_column(String(100))
    professor_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))
    alunos: Mapped[list["Aluno"]] = relationship(back_populates="turma", passive_deletes="all")
    atividades: Mapped[list["Atividade"]] = relationship(
        back_populates="turma", passive_deletes="all"
    )
