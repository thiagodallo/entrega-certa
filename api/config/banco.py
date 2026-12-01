# CAMADA: Config
# RESPONSABILIDADE: abrir a conexão com o PostgreSQL e entregar uma sessão por requisição.
# SITUAÇÃO: implementada.
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from api.config.ambiente import URL_DO_BANCO

engine = create_engine(URL_DO_BANCO, echo=True, hide_parameters=True)
fabrica_de_sessoes = sessionmaker(bind=engine, expire_on_commit=False)


def obter_sessao() -> Iterator[Session]:
    with fabrica_de_sessoes() as sessao:
        yield sessao
