# CAMADA: Service
# RESPONSABILIDADE: erro 404 de usuário. O Service lança quando o id não existe.
# SITUAÇÃO: implementada.
from api.service.recurso_nao_encontrado_exception import RecursoNaoEncontradoException


class UsuarioNaoEncontradoException(RecursoNaoEncontradoException):
    def __init__(self, usuario_id: int):
        super().__init__(f"Usuário não encontrado: {usuario_id}")
