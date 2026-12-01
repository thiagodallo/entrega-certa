# CAMADA: Model
# RESPONSABILIDADE: entidade Usuario, quem faz login. O papel diz se é professor
#                   ou aluno, e aluno_id liga a conta ao cadastro do aluno.
# SITUAÇÃO: implementada.
from sqlalchemy import BigInteger, Identity, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.schema import ForeignKey

from api.model.base import Base

PROFESSOR = "PROFESSOR"
ALUNO = "ALUNO"


class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = (
        UniqueConstraint("email", name="uk_usuarios_email"),
        UniqueConstraint("aluno_id", name="uk_usuarios_aluno"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    nome: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    senha_hash: Mapped[str] = mapped_column(String(60))
    papel: Mapped[str] = mapped_column(String(20))
    aluno_id: Mapped[int | None] = mapped_column(
        ForeignKey("alunos.id", use_alter=True, name="usuarios_aluno_id_fkey")
    )
