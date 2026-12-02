# CAMADA: Service
# RESPONSABILIDADE: listar, buscar, atualizar e remover contas de login. A criação
#                   fica no AutenticacaoService (cadastro de professor e acesso do aluno).
# REGRAS: só professor lista contas; cada um vê a própria. Só o dono muda a conta,
#         confirmando a senha atual. Nome e e-mail do aluno mudam por PUT /alunos.
#         A conta some pelo próprio dono ou, se for de aluno, pelo professor da
#         turma. Professor com turmas não pode ser removido.
# ROTAS ATENDIDAS: GET /usuarios, GET, PUT e DELETE /usuarios/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends

from api.dto.pagina_response_dto import PaginaResponseDTO
from api.dto.usuario_filtro_dto import UsuarioFiltroDTO
from api.dto.usuario_response_dto import UsuarioResponseDTO
from api.dto.usuario_update_request_dto import UsuarioUpdateRequestDTO
from api.mapper.usuario_mapper import UsuarioMapper
from api.model.usuario import ALUNO, PROFESSOR, Usuario
from api.repository.aluno_repository import AlunoRepository
from api.repository.usuario_repository import UsuarioRepository
from api.seguranca.senhas import gerar_hash, senha_confere
from api.service.acesso_negado_exception import AcessoNegadoException
from api.service.permissoes import exigir_professor, exigir_professor_da_turma
from api.service.regra_de_negocio_exception import RegraDeNegocioException
from api.service.usuario_nao_encontrado_exception import UsuarioNaoEncontradoException


class UsuarioService:
    def __init__(
        self,
        repository: Annotated[UsuarioRepository, Depends()],
        aluno_repository: Annotated[AlunoRepository, Depends()],
        mapper: Annotated[UsuarioMapper, Depends()],
    ):
        self.repository = repository
        self.aluno_repository = aluno_repository
        self.mapper = mapper

    def listar(
        self, filtro: UsuarioFiltroDTO, usuario: Usuario
    ) -> PaginaResponseDTO[UsuarioResponseDTO]:
        exigir_professor(usuario)
        itens, total = self.repository.find_page(filtro)
        return PaginaResponseDTO[UsuarioResponseDTO].montar(
            self.mapper.to_response_list(itens), total, filtro
        )

    def buscar_por_id(self, usuario_id: int, usuario: Usuario) -> UsuarioResponseDTO:
        if usuario.papel != PROFESSOR and usuario.id != usuario_id:
            raise AcessoNegadoException("Aluno só vê a própria conta")
        return self.mapper.to_response(self._buscar(usuario_id))

    def atualizar(
        self, usuario_id: int, request: UsuarioUpdateRequestDTO, usuario: Usuario
    ) -> UsuarioResponseDTO:
        conta = self._buscar(usuario_id)
        if conta.id != usuario.id:
            raise AcessoNegadoException("Só o dono da conta pode alterá-la")
        if not senha_confere(request.senha_atual, conta.senha_hash):
            raise RegraDeNegocioException("A senha atual não confere")
        self._exigir_dados_do_aluno_iguais(conta, request)
        self._exigir_email_livre(conta, request.email)
        self.mapper.update_entity(conta, request)
        if request.senha_nova is not None:
            conta.senha_hash = gerar_hash(request.senha_nova)
        return self.mapper.to_response(self.repository.save(conta))

    def remover(self, usuario_id: int, usuario: Usuario) -> None:
        conta = self._buscar(usuario_id)
        if conta.id != usuario.id:
            self._exigir_professor_do_aluno(conta, usuario)
        if self.repository.tem_turmas(conta.id):
            raise RegraDeNegocioException("O professor tem turmas e não pode ser removido")
        self.repository.delete(conta)

    def _exigir_dados_do_aluno_iguais(
        self, conta: Usuario, request: UsuarioUpdateRequestDTO
    ) -> None:
        if conta.papel != ALUNO:
            return
        if request.nome != conta.nome or request.email.lower() != conta.email:
            raise RegraDeNegocioException(
                "Nome e e-mail do aluno mudam pelo professor, em PUT /alunos/{id}"
            )

    def _exigir_email_livre(self, conta: Usuario, email: str) -> None:
        dono = self.repository.find_by_email(email.lower())
        if dono is not None and dono.id != conta.id:
            raise RegraDeNegocioException("Já existe uma conta com este e-mail")

    def _exigir_professor_do_aluno(self, conta: Usuario, usuario: Usuario) -> None:
        if conta.papel != ALUNO:
            raise AcessoNegadoException("Só o dono da conta pode removê-la")
        aluno = self.aluno_repository.find_by_id(conta.aluno_id)
        exigir_professor_da_turma(usuario, aluno.turma)

    def _buscar(self, usuario_id: int) -> Usuario:
        usuario = self.repository.find_by_id(usuario_id)
        if usuario is None:
            raise UsuarioNaoEncontradoException(usuario_id)
        return usuario
