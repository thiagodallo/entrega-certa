# CAMADA: Controller
# RESPONSABILIDADE: receber os cadastros e o login e repassar ao AutenticacaoService.
# ROTAS ATENDIDAS: POST /auth/cadastro, POST /auth/login e POST /alunos/{id}/acesso.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import APIRouter, Depends, status

from api.dto.acesso_request_dto import AcessoRequestDTO
from api.dto.cadastro_request_dto import CadastroRequestDTO
from api.dto.erro_dto import ErroDTO
from api.dto.login_request_dto import LoginRequestDTO
from api.dto.login_response_dto import LoginResponseDTO
from api.dto.usuario_response_dto import UsuarioResponseDTO
from api.seguranca.guardiao import UsuarioLogado
from api.service.autenticacao_service import AutenticacaoService

router = APIRouter(tags=["Autenticação"])


@router.post(
    "/auth/cadastro",
    status_code=status.HTTP_201_CREATED,
    summary="Cadastra um professor, com código de convite",
    responses={403: {"model": ErroDTO, "description": "Código de convite inválido"}},
)
def cadastrar(
    request: CadastroRequestDTO,
    service: Annotated[AutenticacaoService, Depends()],
) -> UsuarioResponseDTO:
    return service.cadastrar_professor(request)


@router.post(
    "/auth/login",
    summary="Devolve um token JWT válido por 30 minutos",
    responses={401: {"model": ErroDTO, "description": "E-mail ou senha inválidos"}},
)
def entrar(
    request: LoginRequestDTO,
    service: Annotated[AutenticacaoService, Depends()],
) -> LoginResponseDTO:
    return service.entrar(request)


@router.post(
    "/alunos/{id}/acesso",
    status_code=status.HTTP_201_CREATED,
    summary="Cria a conta de login de um aluno da turma",
    responses={
        401: {"model": ErroDTO, "description": "Sem token válido"},
        403: {"model": ErroDTO, "description": "Não é o professor da turma"},
        404: {"model": ErroDTO, "description": "Aluno não encontrado"},
    },
)
def criar_acesso(
    id: int,
    request: AcessoRequestDTO,
    usuario: UsuarioLogado,
    service: Annotated[AutenticacaoService, Depends()],
) -> UsuarioResponseDTO:
    return service.criar_acesso_do_aluno(id, request, usuario)
