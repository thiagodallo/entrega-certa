# CAMADA: Service
# RESPONSABILIDADE: erro 401, quando não se sabe quem é o usuário.
# SITUAÇÃO: implementada.
class NaoAutenticadoException(Exception):
    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem
