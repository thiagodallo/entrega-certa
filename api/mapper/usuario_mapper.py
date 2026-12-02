# CAMADA: Mapper
# RESPONSABILIDADE: converter Usuario em UsuarioResponseDTO, sem o hash da senha, e
#                   aplicar na entidade o nome e o e-mail do pedido de atualização.
# SITUAÇÃO: implementada.
from api.dto.usuario_response_dto import UsuarioResponseDTO
from api.dto.usuario_update_request_dto import UsuarioUpdateRequestDTO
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

    def to_response_list(self, usuarios: list[Usuario]) -> list[UsuarioResponseDTO]:
        return [self.to_response(usuario) for usuario in usuarios]

    def update_entity(self, usuario: Usuario, request: UsuarioUpdateRequestDTO) -> None:
        usuario.nome = request.nome
        usuario.email = request.email.lower()
