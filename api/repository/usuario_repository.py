# CAMADA: Repository
# RESPONSABILIDADE: ler e gravar usuários no banco.
# ROTAS ATENDIDAS: as de /auth, POST /alunos/{id}/acesso e toda rota de escrita.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from api.config.banco import obter_sessao
from api.model.usuario import Usuario


class UsuarioRepository:
    def __init__(self, sessao: Annotated[Session, Depends(obter_sessao)]):
        self.sessao = sessao

    def save(self, usuario: Usuario) -> Usuario:
        self.sessao.add(usuario)
        self.sessao.commit()
        return usuario

    def find_by_id(self, usuario_id: int) -> Usuario | None:
        return self.sessao.get(Usuario, usuario_id)

    def find_by_email(self, email: str) -> Usuario | None:
        return self.sessao.scalar(select(Usuario).where(Usuario.email == email))

    def find_by_aluno_id(self, aluno_id: int) -> Usuario | None:
        return self.sessao.scalar(select(Usuario).where(Usuario.aluno_id == aluno_id))

    def exists_by_aluno_id(self, aluno_id: int) -> bool:
        return bool(self.sessao.scalar(select(exists().where(Usuario.aluno_id == aluno_id))))
