# CAMADA: Service
# RESPONSABILIDADE: cadastrar, listar, buscar, atualizar e remover alunos.
# REGRAS: nenhuma regra numerada. Garante que a turma existe (404) e que o
#         e-mail não está em uso por outro aluno (400). Aluno com entregas não
#         muda de turma, para não quebrar a R1, e não pode ser removido. O login
#         do aluno acompanha o nome e o e-mail, e some junto com ele.
# ROTAS ATENDIDAS: POST e GET /alunos, GET, PUT e DELETE /alunos/{id}.
# SITUAÇÃO: implementada.
from typing import Annotated

from fastapi import Depends

from api.dto.aluno_filtro_dto import AlunoFiltroDTO
from api.dto.aluno_request_dto import AlunoRequestDTO
from api.dto.aluno_response_dto import AlunoResponseDTO
from api.dto.pagina_response_dto import PaginaResponseDTO
from api.mapper.aluno_mapper import AlunoMapper
from api.model.aluno import Aluno
from api.model.turma import Turma
from api.model.usuario import Usuario
from api.repository.aluno_repository import AlunoRepository
from api.repository.entrega_repository import EntregaRepository
from api.repository.turma_repository import TurmaRepository
from api.repository.usuario_repository import UsuarioRepository
from api.service.aluno_nao_encontrado_exception import AlunoNaoEncontradoException
from api.service.permissoes import exigir_professor_da_turma
from api.service.regra_de_negocio_exception import RegraDeNegocioException
from api.service.turma_nao_encontrada_exception import TurmaNaoEncontradaException


class AlunoService:
    def __init__(
        self,
        repository: Annotated[AlunoRepository, Depends()],
        turma_repository: Annotated[TurmaRepository, Depends()],
        entrega_repository: Annotated[EntregaRepository, Depends()],
        usuario_repository: Annotated[UsuarioRepository, Depends()],
        mapper: Annotated[AlunoMapper, Depends()],
    ):
        self.repository = repository
        self.turma_repository = turma_repository
        self.entrega_repository = entrega_repository
        self.usuario_repository = usuario_repository
        self.mapper = mapper

    def criar(self, request: AlunoRequestDTO, usuario: Usuario) -> AlunoResponseDTO:
        turma = self._buscar_turma(request.turma_id)
        exigir_professor_da_turma(usuario, turma)
        self._exigir_email_livre(request.email)
        aluno = self.repository.save(self.mapper.to_entity(request, turma))
        return self.mapper.to_response(aluno)

    def listar(self, filtro: AlunoFiltroDTO) -> PaginaResponseDTO[AlunoResponseDTO]:
        itens, total = self.repository.find_page(filtro)
        return PaginaResponseDTO[AlunoResponseDTO].montar(
            self.mapper.to_response_list(itens), total, filtro
        )

    def buscar_por_id(self, aluno_id: int) -> AlunoResponseDTO:
        return self.mapper.to_response(self._buscar_aluno(aluno_id))

    def atualizar(
        self, aluno_id: int, request: AlunoRequestDTO, usuario: Usuario
    ) -> AlunoResponseDTO:
        aluno = self._buscar_aluno(aluno_id)
        exigir_professor_da_turma(usuario, aluno.turma)
        turma = self._buscar_turma(request.turma_id)
        exigir_professor_da_turma(usuario, turma)
        mudou_de_turma = turma.id != aluno.turma_id
        if mudou_de_turma and self.entrega_repository.exists_by_aluno_id(aluno_id):
            raise RegraDeNegocioException("O aluno tem entregas e não pode mudar de turma")
        if request.email != aluno.email:
            self._exigir_email_livre(request.email)
        self._atualizar_acesso(aluno_id, request)
        self.mapper.update_entity(aluno, request, turma)
        return self.mapper.to_response(self.repository.save(aluno))

    def remover(self, aluno_id: int, usuario: Usuario) -> None:
        aluno = self._buscar_aluno(aluno_id)
        exigir_professor_da_turma(usuario, aluno.turma)
        if self.entrega_repository.exists_by_aluno_id(aluno_id):
            raise RegraDeNegocioException("O aluno tem entregas e não pode ser removido")
        self.repository.delete_com_acesso(aluno)

    def _atualizar_acesso(self, aluno_id: int, request: AlunoRequestDTO) -> None:
        acesso = self.usuario_repository.find_by_aluno_id(aluno_id)
        if acesso is None:
            return
        dono_do_email = self.usuario_repository.find_by_email(request.email.lower())
        if dono_do_email is not None and dono_do_email.id != acesso.id:
            raise RegraDeNegocioException("Já existe uma conta com este e-mail")
        acesso.nome = request.nome
        acesso.email = request.email.lower()

    def _exigir_email_livre(self, email: str) -> None:
        if self.repository.exists_by_email(email):
            raise RegraDeNegocioException("Já existe um aluno com este e-mail")

    def _buscar_aluno(self, aluno_id: int) -> Aluno:
        aluno = self.repository.find_by_id(aluno_id)
        if aluno is None:
            raise AlunoNaoEncontradoException(aluno_id)
        return aluno

    def _buscar_turma(self, turma_id: int) -> Turma:
        turma = self.turma_repository.find_by_id(turma_id)
        if turma is None:
            raise TurmaNaoEncontradaException(turma_id)
        return turma
