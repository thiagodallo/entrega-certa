# CAMADA: Repository
# RESPONSABILIDADE: ler e gravar usuários no banco.
# ROTAS ATENDIDAS: as de /auth e /usuarios, POST /alunos/{id}/acesso e toda rota
#                  que exige login.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from api.config.banco import obter_sessao
from api.dto.usuario_filtro_dto import UsuarioFiltroDTO
from api.model.turma import Turma
from api.model.usuario import Usuario
from api.repository.paginacao import paginar


class UsuarioRepository:
    def __init__(self, sessao: Annotated[Session, Depends(obter_sessao)]):
        self.sessao = sessao

    def save(self, usuario: Usuario) -> Usuario:
        self.sessao.add(usuario)
        self.sessao.commit()
        return usuario

    def delete(self, usuario: Usuario) -> None:
        self.sessao.delete(usuario)
        self.sessao.commit()

    def find_page(self, filtro: UsuarioFiltroDTO) -> tuple[list[Usuario], int]:
        consulta = select(Usuario)
        if filtro.nome:
            consulta = consulta.where(Usuario.nome.icontains(filtro.nome, autoescape=True))
        if filtro.email:
            consulta = consulta.where(Usuario.email.icontains(filtro.email, autoescape=True))
        if filtro.papel:
            consulta = consulta.where(Usuario.papel == filtro.papel)
        colunas = {"id": Usuario.id, "nome": Usuario.nome, "email": Usuario.email}
        return paginar(self.sessao, consulta, filtro, colunas)

    def tem_turmas(self, usuario_id: int) -> bool:
        return bool(self.sessao.scalar(select(exists().where(Turma.professor_id == usuario_id))))

    def find_by_id(self, usuario_id: int) -> Usuario | None:
        return self.sessao.get(Usuario, usuario_id)

    def find_by_email(self, email: str) -> Usuario | None:
        return self.sessao.scalar(select(Usuario).where(Usuario.email == email))

    def find_by_aluno_id(self, aluno_id: int) -> Usuario | None:
        return self.sessao.scalar(select(Usuario).where(Usuario.aluno_id == aluno_id))

    def exists_by_aluno_id(self, aluno_id: int) -> bool:
        return bool(self.sessao.scalar(select(exists().where(Usuario.aluno_id == aluno_id))))
