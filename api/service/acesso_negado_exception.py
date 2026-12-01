# CAMADA: Service
# RESPONSABILIDADE: erro 403, quando o usuário é conhecido mas não tem permissão.
# SITUAÇÃO: implementada.
class AcessoNegadoException(Exception):
    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem
