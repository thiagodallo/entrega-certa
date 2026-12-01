# CAMADA: Service
# RESPONSABILIDADE: criar contas e fazer login.
# REGRAS: professor se cadastra com código de convite e a conta do aluno é criada
#         pelo professor da turma dele. E-mail sem conta e senha errada dão o mesmo 401.
# ROTAS ATENDIDAS: POST /auth/cadastro, POST /auth/login e POST /alunos/{id}/acesso.
# SITUAÇÃO: implementada.
import secrets
from typing import Annotated

from fastapi import Depends

from api.config.ambiente import CODIGO_DE_CONVITE
from api.dto.acesso_request_dto import AcessoRequestDTO
from api.dto.cadastro_request_dto import CadastroRequestDTO
from api.dto.login_request_dto import LoginRequestDTO
from api.dto.login_response_dto import LoginResponseDTO
from api.dto.usuario_response_dto import UsuarioResponseDTO
from api.mapper.usuario_mapper import UsuarioMapper
from api.model.usuario import ALUNO, PROFESSOR, Usuario
from api.repository.aluno_repository import AlunoRepository
from api.repository.usuario_repository import UsuarioRepository
from api.seguranca.senhas import gerar_hash, senha_confere
from api.seguranca.tokens import emitir_token
from api.service.acesso_negado_exception import AcessoNegadoException
from api.service.aluno_nao_encontrado_exception import AlunoNaoEncontradoException
from api.service.nao_autenticado_exception import NaoAutenticadoException
from api.service.permissoes import exigir_professor_da_turma
from api.service.regra_de_negocio_exception import RegraDeNegocioException


class AutenticacaoService:
    def __init__(
        self,
        repository: Annotated[UsuarioRepository, Depends()],
        aluno_repository: Annotated[AlunoRepository, Depends()],
        mapper: Annotated[UsuarioMapper, Depends()],
    ):
        self.repository = repository
        self.aluno_repository = aluno_repository
        self.mapper = mapper

    def cadastrar_professor(self, request: CadastroRequestDTO) -> UsuarioResponseDTO:
        convite = request.codigo_convite.encode()
        if not secrets.compare_digest(convite, CODIGO_DE_CONVITE.encode()):
            raise AcessoNegadoException("Código de convite inválido")
        return self._criar(request.nome, request.email, request.senha, PROFESSOR)

    def criar_acesso_do_aluno(
        self, aluno_id: int, request: AcessoRequestDTO, usuario: Usuario
    ) -> UsuarioResponseDTO:
        aluno = self.aluno_repository.find_by_id(aluno_id)
        if aluno is None:
            raise AlunoNaoEncontradoException(aluno_id)
        exigir_professor_da_turma(usuario, aluno.turma)
        if self.repository.exists_by_aluno_id(aluno_id):
            raise RegraDeNegocioException("Este aluno já tem acesso")
        return self._criar(aluno.nome, aluno.email, request.senha, ALUNO, aluno_id)

    def entrar(self, request: LoginRequestDTO) -> LoginResponseDTO:
        usuario = self.repository.find_by_email(request.email.lower())
        if not senha_confere(request.senha, usuario.senha_hash if usuario else None):
            raise NaoAutenticadoException("E-mail ou senha inválidos")
        token, expira_em = emitir_token(usuario.id)
        return LoginResponseDTO(token=token, tipo="Bearer", expira_em=expira_em)

    def _criar(
        self, nome: str, email: str, senha: str, papel: str, aluno_id: int | None = None
    ) -> UsuarioResponseDTO:
        if self.repository.find_by_email(email.lower()) is not None:
            raise RegraDeNegocioException("Já existe uma conta com este e-mail")
        usuario = Usuario(
            nome=nome,
            email=email.lower(),
            senha_hash=gerar_hash(senha),
            papel=papel,
            aluno_id=aluno_id,
        )
        return self.mapper.to_response(self.repository.save(usuario))
