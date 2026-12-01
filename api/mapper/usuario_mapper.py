# CAMADA: Mapper
# RESPONSABILIDADE: converter Usuario em UsuarioResponseDTO, sem o hash da senha.
# SITUAÇÃO: implementada.
from api.dto.usuario_response_dto import UsuarioResponseDTO
from api.model.usuario import Usuario


class UsuarioMapper:
    def to_response(self, usuario: Usuario) -> UsuarioResponseDTO:
        return UsuarioResponseDTO(
            id=usuario.id,
            nome=usuario.nome,
            email=usuario.email,
            papel=usuario.papel,
            aluno_id=usuario.aluno_id,
        )
