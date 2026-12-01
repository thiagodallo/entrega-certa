# CAMADA: Service
# RESPONSABILIDADE: decidir o que cada papel pode escrever. Professor só mexe nas
#                   próprias turmas e aluno só entrega em nome dele.
# SITUAÇÃO: implementada.
from api.model.turma import Turma
from api.model.usuario import ALUNO, PROFESSOR, Usuario
from api.service.acesso_negado_exception import AcessoNegadoException


def exigir_professor(usuario: Usuario) -> None:
    if usuario.papel != PROFESSOR:
        raise AcessoNegadoException("Só professores podem fazer isso")


def exigir_professor_da_turma(usuario: Usuario, turma: Turma) -> None:
    exigir_professor(usuario)
    if turma.professor_id != usuario.id:
        raise AcessoNegadoException("Só o professor desta turma pode fazer isso")


def exigir_o_proprio_aluno(usuario: Usuario, aluno_id: int) -> None:
    if usuario.papel != ALUNO or usuario.aluno_id != aluno_id:
        raise AcessoNegadoException("Só o próprio aluno pode entregar ou reenviar")
