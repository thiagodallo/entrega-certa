# CAMADA: Config
# RESPONSABILIDADE: ler o .env e expor as configurações. A chave que assina os
#                   tokens não vai para o Git: sem JWT_SEGREDO, é sorteada na subida.
# SITUAÇÃO: implementada.
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

URL_DO_BANCO = os.environ["DATABASE_URL"]
CODIGO_DE_CONVITE = os.environ["CODIGO_DE_CONVITE"]
JWT_SEGREDO = os.getenv("JWT_SEGREDO") or secrets.token_hex(32)
