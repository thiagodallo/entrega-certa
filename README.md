# Entrega Certa

API para o professor controlar as entregas de atividades de uma turma: quem entregou, quando entregou, se foi no prazo e qual nota cada entrega pode receber.

Projeto Final da disciplina de Backend (Engenharia de Software, SATC). **Entrega final (N3).**

## Índice

- [Integrantes](#integrantes)
- [O problema](#o-problema)
- [Tecnologias](#tecnologias)
- [Limitações](#limitações)
- [Arquitetura](#arquitetura)
- [Entidades](#entidades)
- [Rotas](#rotas)
- [Como executar](#como-executar)
- [Situação do projeto](#situação-do-projeto)
- [Carta-desafio C4, Guardião](#carta-desafio-c4-guardião)
- [Documentação](#documentação)

## Integrantes

| Nome | GitHub |
|---|---|
| Thiago de Luca Dalló | [@thiagodallo](https://github.com/thiagodallo) |
| Murilo Claudio Cambruzzi | [@murilo-cbz](https://github.com/murilo-cbz) |
| Vinicius Fabris dos Santos | [@ViniciusFabris](https://github.com/ViniciusFabris) |

## O problema

**Tema sorteado:** Educação e Aprendizagem

Professores recebem trabalhos por e-mail e WhatsApp e perdem o controle de quem entregou e quando. A tolerância para atraso é aplicada de cabeça, de um jeito para cada aluno, e vira discussão na hora da nota. O Entrega Certa registra cada entrega com data e hora, aplica a mesma regra de atraso para todos e impede que um trabalho já corrigido seja trocado.

**Quem usa o sistema:**

| Quem | O que faz no sistema |
|---|---|
| Professor | Cadastra turmas, alunos e atividades, cria o login dos alunos, corrige as entregas e vê as estatísticas da turma |
| Aluno | Envia e reenvia a entrega de cada atividade da sua turma |

**Regras de negócio.** O que o sistema garante ou impede:

| # | Regra | Onde está no código | Rota que usa |
|---|---|---|---|
| R1 | Só entrega uma atividade o aluno que pertence à turma dela | `EntregaService` | `POST /entregas` |
| R2 | Entrega até 1 dia depois do prazo é aceita, mas a nota fica limitada a 70% da nota máxima. Depois disso a entrega é recusada | `EntregaService` | `POST /entregas`, `PUT /entregas/{id}/reenvio` |
| R3 | Cada aluno tem uma única entrega por atividade. Pode reenviar enquanto ela não for corrigida; depois de corrigida, não | `EntregaService` | `POST /entregas`, `PUT /entregas/{id}/reenvio` |
| R4 | A nota da correção não pode passar do teto da entrega: a nota máxima da atividade, ou 70% dela quando a entrega foi atrasada | `EntregaService` | `PUT /entregas/{id}/correcao` |

**Carta-desafio C4, Guardião.** A API tem login com JWT, senhas com BCrypt e exige token em toda escrita. O professor só altera as próprias turmas e o aluno só entrega em nome dele. Detalhes em [docs/plano-da-carta.md](docs/plano-da-carta.md).

**Aplicação prática: Visualização de Dados.** `GET /turmas/{id}/estatisticas` mostra ao professor quem já perdeu prazo e como cada atividade está indo, a partir das regras de prazo e nota do sistema.

**Extra: carta C5, Arca.** A API tem `Dockerfile`, e o `docker-compose.yml` sobe a API e o banco juntos. Um `docker compose up` deixa tudo no ar, com as migrations aplicadas, sem nenhum passo a mais.

**Fora do escopo:** envio de arquivos (a entrega é um link), aluno em mais de uma turma, notificações e cálculo de média final.

## Tecnologias

| O quê | Qual |
|---|---|
| Linguagem | Python 3.12 ou mais novo |
| Framework | FastAPI, com Pydantic para os DTOs e a validação |
| Acesso ao banco | SQLAlchemy 2.0, com o driver pg8000 |
| Banco de dados | PostgreSQL 16 |
| Contêineres | Docker e Docker Compose: imagem da API e do banco |
| Migrations | Alembic |
| Documentação da API | Swagger UI, gerado pelo FastAPI |
| Autenticação | JWT com `pyjwt` e hash de senha com `bcrypt` |
| Configuração | `.env` lido com `python-dotenv` |
| Dependências | uv |

### Python no lugar de Java

O template e os critérios da disciplina foram escritos para Java + Spring Boot. Este projeto mantém as mesmas camadas, os mesmos nomes de classe e os mesmos endereços, com as ferramentas equivalentes:

| Critério | No template (Java) | Neste projeto (Python) |
|---|---|---|
| P1 Sobe pelo README | `./mvnw spring-boot:run` | `docker compose up -d --build`, ou `uv run python -m uvicorn api.main:app --port 8000` para desenvolver |
| P2 Camadas | Pacotes em `src/main/java/api/` | Pastas em [`api/`](api): `controller`, `service`, `mapper`, `repository`, `model`, `dto`, `config` |
| P3 Banco e entidades | Flyway, `@Entity` e `ddl-auto=validate` | Alembic em [`db/migration`](db/migration), classes do SQLAlchemy em `api/model` e a conferência de [`api/config/migracoes.py`](api/config/migracoes.py), que impede a API de subir se a entidade não bater com a tabela |
| P4 DTOs | `record` com Bean Validation | Modelos do Pydantic em `api/dto` |
| P5 Estrutura | Injeção pelo construtor do Spring | Construtor com `Depends` do FastAPI. Comentário no topo de cada arquivo |
| P6 API simples | `@RestController`, `RecursoNaoEncontradoException` | `APIRouter`, e a mesma `RecursoNaoEncontradoException` em `api/service` |
| P7 e P8 Regras | `RegraDeNegocioException` no Service | A mesma `RegraDeNegocioException`, lançada no Service |
| Formato de erro | `ApiExceptionHandler`, `ErroDTO` | [`api_exception_handler.py`](api/controller/api_exception_handler.py), com o mesmo `ErroDTO` |
| Swagger | springdoc-openapi | FastAPI, nos mesmos caminhos `/swagger-ui.html` e `/v3/api-docs` |
| N3: CRUD no Service (`getOne`, `getAll`, `create`, `update`, `delete`) | Métodos do Service | `buscar_por_id`, `listar`, `criar`, `atualizar` e `remover`, em cada Service |
| N3: erros por `@RestControllerAdvice` | `@RestControllerAdvice` | `registrar_tratadores_de_erro`, em `api_exception_handler.py` |
| N3: paginação com `Pageable` | `Pageable` do Spring Data | `page`, `size` e `sort` em `PaginacaoDTO`, aplicados por `api/repository/paginacao.py` |
| N3: carta C4 com Spring Security | Spring Security, JWT e `BCryptPasswordEncoder` | Middleware em `api/seguranca/guardiao.py`, JWT com `pyjwt` e hash com `bcrypt` |
| N3: carta C5 | `Dockerfile` com Maven | `Dockerfile` com uv, e o serviço `api` no `docker-compose.yml` |

## Limitações

- O token vale 30 minutos e não pode ser revogado antes disso. "Sair" só apaga o token do lado do cliente.
- Sem `JWT_SEGREDO` definido, a API sorteia uma chave a cada subida, e todo login cai no reinício.
- A senha muda em `PUT /usuarios/{id}`, mas não há recuperação de senha esquecida.
- O login não tem limite de tentativas.
- As leituras, menos as estatísticas, são públicas, inclusive o e-mail dos alunos. Em produção, deveriam exigir login por causa da LGPD.
- Cada aluno pertence a uma única turma.
- A entrega é um link: a API não confere se ele abre nem guarda arquivo.
- O atraso usa o relógio do servidor, sem fuso por aluno.

## Arquitetura

A API é organizada em camadas. Uma requisição entra pelo Controller, passa pelo Service, que aplica as regras de negócio, e chega ao banco pelo Repository; a resposta faz o caminho de volta. O Mapper converte DTO em entidade e entidade em DTO.

**Mapa da estrutura.** Uma linha por entidade. Em cada célula, a classe e a situação: **pronta**, **implementada** (já tem lógica), **em parte** (só uma parte das rotas), **montada** (criada, ligada às outras, ainda sem lógica) ou **a criar**.

| Entidade | Migration | Model | Repository | DTOs | Mapper | Service | Controller |
|---|---|---|---|---|---|---|---|
| Turma | `V1__criar_turmas.py`, pronta | `Turma`, pronta | `TurmaRepository`, pronta | `TurmaRequestDTO`, `TurmaResponseDTO`, prontos | `TurmaMapper`, implementada | `TurmaService`, implementada | `turma_controller`, implementada |
| Aluno | `V2__criar_alunos.py`, pronta | `Aluno`, pronta | `AlunoRepository`, pronta | `AlunoRequestDTO`, `AlunoResponseDTO`, prontos | `AlunoMapper`, implementada | `AlunoService`, implementada | `aluno_controller`, implementada |
| Atividade | `V3__criar_atividades.py`, pronta | `Atividade`, pronta | `AtividadeRepository`, pronta | `AtividadeRequestDTO`, `AtividadeResponseDTO`, prontos | `AtividadeMapper`, implementada | `AtividadeService`, implementada | `atividade_controller`, implementada |
| Entrega | `V4__criar_entregas.py`, pronta | `Entrega`, pronta | `EntregaRepository`, pronta | `EntregaRequestDTO`, `EntregaReenvioRequestDTO`, `EntregaCorrecaoRequestDTO`, `EntregaResponseDTO`, `AtividadeResumoResponseDTO`, `AlunoResumoResponseDTO`, prontos | `EntregaMapper`, implementada | `EntregaService`, implementada (R1 a R4) | `entrega_controller`, implementada |
| Usuario | `V5__criar_usuarios.py`, pronta | `Usuario`, pronta | `UsuarioRepository`, pronta | `CadastroRequestDTO`, `LoginRequestDTO`, `LoginResponseDTO`, `AcessoRequestDTO`, `UsuarioUpdateRequestDTO`, `UsuarioFiltroDTO`, `UsuarioResponseDTO`, prontos | `UsuarioMapper`, implementada | `AutenticacaoService` e `UsuarioService`, implementadas | `autenticacao_controller` e `usuario_controller`, implementadas |

Fora das entidades ficam a conexão com o banco, as migrations na subida, o Swagger e o formato único de erro, em `api/config` e `api/controller/api_exception_handler.py`. As exceções de `404` de cada entidade (`TurmaNaoEncontradaException` e as outras três) moram em `api/service`, junto com `permissoes.py`, que decide o `403`. O token e o hash de senha ficam em `api/seguranca`. As estatísticas não são entidade: `EstatisticasService` lê turmas e entregas e monta `EstatisticasResponseDTO`, servido por `estatisticas_controller`.

## Entidades

| Entidade | O que representa | Como se relaciona |
|---|---|---|
| Turma | Um grupo de alunos de uma disciplina | Tem vários alunos e várias atividades |
| Aluno | Quem entrega os trabalhos | Pertence a uma turma e faz várias entregas |
| Atividade | Um trabalho com prazo e nota máxima | Pertence a uma turma e recebe várias entregas |
| Entrega | O envio de um aluno para uma atividade | Pertence a um aluno e a uma atividade |
| Usuario | Quem faz login: professor ou aluno | O professor é dono de várias turmas; o aluno tem um login ligado ao cadastro dele |

Atributos, tipos e o diagrama das tabelas estão em [docs/modelo-de-dominio.md](docs/modelo-de-dominio.md).

## Rotas

Toda escrita, menos o cadastro de professor e o login, exige `Authorization: Bearer <token>`. Entre as leituras, só as de `/usuarios` e as estatísticas exigem login. Sem token válido a resposta é `401`; com token, mas sem permissão, `403`.

| Verbo | Caminho | O que faz | Quem pode | Sucesso | Erros |
|---|---|---|---|---|---|
| `POST` | `/auth/cadastro` | Cadastra um professor, com o `CODIGO_DE_CONVITE` do `.env` | Qualquer um com o código | `201` | `400`, `403` |
| `POST` | `/auth/login` | Devolve um token válido por 30 minutos | Qualquer um | `200` | `400`, `401` |
| `POST` | `/turmas` | Cadastra uma turma | Professor | `201` | `400`, `401`, `403` |
| `GET` | `/turmas` | Lista as turmas | Qualquer um | `200` | `400` |
| `GET` | `/turmas/{id}` | Busca uma turma | Qualquer um | `200` | `404` |
| `PUT` | `/turmas/{id}` | Atualiza uma turma | Professor da turma | `200` | `400`, `401`, `403`, `404` |
| `DELETE` | `/turmas/{id}` | Remove uma turma sem alunos e sem atividades | Professor da turma | `204` | `400`, `401`, `403`, `404` |
| `GET` | `/turmas/{id}/estatisticas` | Situação das entregas da turma | Professor da turma | `200` | `401`, `403`, `404` |
| `POST` | `/alunos` | Cadastra um aluno em uma turma | Professor da turma | `201` | `400`, `401`, `403`, `404` |
| `GET` | `/alunos` | Lista os alunos | Qualquer um | `200` | `400` |
| `GET` | `/alunos/{id}` | Busca um aluno | Qualquer um | `200` | `404` |
| `PUT` | `/alunos/{id}` | Atualiza um aluno e o login dele | Professor da turma | `200` | `400`, `401`, `403`, `404` |
| `DELETE` | `/alunos/{id}` | Remove um aluno sem entregas, com o login dele | Professor da turma | `204` | `400`, `401`, `403`, `404` |
| `POST` | `/alunos/{id}/acesso` | Cria o login do aluno | Professor da turma | `201` | `400`, `401`, `403`, `404` |
| `POST` | `/atividades` | Cadastra uma atividade para uma turma | Professor da turma | `201` | `400`, `401`, `403`, `404` |
| `GET` | `/atividades` | Lista as atividades | Qualquer um | `200` | `400` |
| `GET` | `/atividades/{id}` | Busca uma atividade | Qualquer um | `200` | `404` |
| `PUT` | `/atividades/{id}` | Atualiza uma atividade | Professor da turma | `200` | `400`, `401`, `403`, `404` |
| `DELETE` | `/atividades/{id}` | Remove uma atividade sem entregas | Professor da turma | `204` | `400`, `401`, `403`, `404` |
| `POST` | `/entregas` | Registra uma entrega, aplicando R1, R2 e R3 | O próprio aluno | `201` | `400`, `401`, `403`, `404` |
| `GET` | `/entregas` | Lista as entregas | Qualquer um | `200` | `400` |
| `GET` | `/entregas/{id}` | Busca uma entrega | Qualquer um | `200` | `404` |
| `PUT` | `/entregas/{id}/reenvio` | Troca o link de uma entrega não corrigida, aplicando R2 e R3 | O próprio aluno | `200` | `400`, `401`, `403`, `404` |
| `PUT` | `/entregas/{id}/correcao` | Lança a nota, aplicando R4 | Professor da turma | `200` | `400`, `401`, `403`, `404` |
| `DELETE` | `/entregas/{id}` | Remove uma entrega ainda não corrigida (R3) | O próprio aluno | `204` | `400`, `401`, `403`, `404` |
| `GET` | `/usuarios` | Lista as contas de login | Professor | `200` | `400`, `401`, `403` |
| `GET` | `/usuarios/{id}` | Busca uma conta | Professor, ou o próprio aluno | `200` | `401`, `403`, `404` |
| `PUT` | `/usuarios/{id}` | Muda nome, e-mail e senha, confirmando a senha atual | O dono da conta | `200` | `400`, `401`, `403`, `404` |
| `DELETE` | `/usuarios/{id}` | Remove uma conta de login | O dono, ou o professor da turma se for de aluno | `204` | `400`, `401`, `403`, `404` |

As contas nascem em `POST /auth/cadastro` (professor) e `POST /alunos/{id}/acesso` (aluno), que fazem o papel do `POST` do CRUD de usuários.

Quando a atualização ou a remoção é recusada:

| Rota | Recusa quando |
|---|---|
| `DELETE /turmas/{id}` | A turma tem alunos ou atividades |
| `PUT /alunos/{id}` | O e-mail já está em uso, ou o aluno tem entregas e muda de turma |
| `DELETE /alunos/{id}` | O aluno tem entregas |
| `PUT /atividades/{id}` | A atividade tem entregas e o pedido muda prazo, nota máxima ou turma |
| `DELETE /atividades/{id}` | A atividade tem entregas |
| `DELETE /entregas/{id}` | A entrega já foi corrigida (R3) |
| `PUT /usuarios/{id}` | A senha atual não confere, o e-mail já é de outra conta, ou um aluno tenta mudar o nome ou o e-mail (isso é com o professor, em `PUT /alunos/{id}`) |
| `DELETE /usuarios/{id}` | O professor ainda tem turmas |

### Exemplos

Um roteiro do começo ao fim, na ordem em que as rotas fazem sentido. Os ids e datas são de exemplo.

**`POST /auth/cadastro`**, sem token:

```json
{ "nome": "Carla Lima", "email": "carla@email.com", "senha": "senha-da-carla", "codigoConvite": "professor-local" }
```

`201`: `{ "id": 1, "nome": "Carla Lima", "email": "carla@email.com", "papel": "PROFESSOR", "alunoId": null }`

**`POST /auth/login`**:

```json
{ "email": "carla@email.com", "senha": "senha-da-carla" }
```

`200`: `{ "token": "eyJhbGciOi...", "tipo": "Bearer", "expiraEm": "2026-12-01T20:00:00" }`. Daqui em diante, mande `Authorization: Bearer eyJhbGciOi...`.

**`POST /turmas`**: `{ "nome": "3ª fase noturno", "disciplina": "Backend" }`

`201`: `{ "id": 1, "nome": "3ª fase noturno", "disciplina": "Backend" }`

**`GET /turmas/1`**: `200`, com o mesmo JSON. `GET /turmas/999` dá `404`.

**`PUT /turmas/1`**: `{ "nome": "3ª fase noturno B", "disciplina": "Backend" }` dá `200` com a turma atualizada.

**`POST /alunos`**: `{ "nome": "Ana Souza", "email": "ana.souza@email.com", "turmaId": 1 }`

`201`: `{ "id": 1, "nome": "Ana Souza", "email": "ana.souza@email.com", "turma": { "id": 1, "nome": "3ª fase noturno", "disciplina": "Backend" } }`

**`POST /alunos/1/acesso`**: `{ "senha": "senha-da-ana" }`

`201`: `{ "id": 2, "nome": "Ana Souza", "email": "ana.souza@email.com", "papel": "ALUNO", "alunoId": 1 }`. A Ana entra com `POST /auth/login`, usando o e-mail dela.

**`PUT /alunos/1`**: o mesmo corpo do `POST`, com os dados novos. Responde `200`.

**`POST /atividades`**: `{ "titulo": "API REST de tarefas", "descricao": "CRUD com Spring", "prazo": "2026-10-07", "notaMaxima": 10, "turmaId": 1 }`

`201`: `{ "id": 1, "titulo": "API REST de tarefas", "descricao": "CRUD com Spring", "prazo": "2026-10-07", "notaMaxima": 10.0, "turma": { "id": 1, "nome": "3ª fase noturno", "disciplina": "Backend" } }`

**`PUT /atividades/1`**: o mesmo corpo, com os dados novos. Responde `200`.

**`POST /entregas`**, com o token da Ana, um dia depois do prazo:

```json
{ "atividadeId": 1, "alunoId": 1, "link": "https://github.com/aluno/trabalho-api-rest" }
```

`201`:

```json
{
  "id": 1,
  "atividade": { "id": 1, "titulo": "API REST de tarefas", "prazo": "2026-10-07", "notaMaxima": 10.0 },
  "aluno": { "id": 1, "nome": "Ana Souza" },
  "link": "https://github.com/aluno/trabalho-api-rest",
  "entregueEm": "2026-10-08T19:30:00",
  "atrasada": true,
  "notaTeto": 7.0,
  "nota": null,
  "corrigidaEm": null
}
```

**`PUT /entregas/1/reenvio`**, com o token da Ana: `{ "link": "https://github.com/aluno/trabalho-api-rest-v2" }` dá `200`, com o link novo e o atraso recalculado.

**`PUT /entregas/1/correcao`**, com o token da professora: `{ "nota": 6.5 }` dá `200`, com `"nota": 6.5` e `corrigidaEm` preenchido. `{ "nota": 8 }` dá `400`, com a mensagem da R4.

**`GET /entregas/1`**: `200`, com o mesmo `EntregaResponseDTO`.

**`DELETE /entregas/1`**, com o token da Ana: `204` se a entrega não foi corrigida. Depois da correção, `400` (R3).

**`DELETE /atividades/1`**, **`DELETE /alunos/1`** e **`DELETE /turmas/1`**: `204`, sem corpo, quando nada depende do registro. Senão, `400`, com o motivo na `mensagem`.

**`GET /usuarios?papel=ALUNO`**, com o token da professora: `200`, uma página de `UsuarioResponseDTO`. Com o token de um aluno, `403`.

**`GET /usuarios/2`**, com o token da Ana: `200`, a conta dela. A senha nunca sai.

**`PUT /usuarios/1`**, com o token da professora:

```json
{ "nome": "Carla Lima", "email": "carla@email.com", "senhaAtual": "senha-da-carla", "senhaNova": "senha-nova-da-carla" }
```

`200`, com a conta atualizada. `senhaNova` é opcional.

**`DELETE /usuarios/2`**, com o token da professora: `204`. A Ana perde o login, mas o cadastro de aluno continua.

As listagens e as estatísticas têm exemplo nas seções abaixo.

### Erros

Todo erro sai no mesmo formato. Este é o `400` de uma regra de negócio violada:

```json
{
  "status": 400,
  "erro": "Bad Request",
  "mensagem": "R1: o aluno não pertence à turma desta atividade",
  "caminho": "/entregas",
  "timestamp": "2026-10-08T19:30:00",
  "campos": []
}
```

Um campo inválido também devolve `400`, com a lista `campos` dizendo qual campo corrigir. Um id que não existe devolve `404`. Sem token, `401`, com o cabeçalho `WWW-Authenticate: Bearer`.

### Listagens: página, ordem e filtros

Os cinco `GET` de listagem aceitam `page` (a partir de 0), `size` (1 a 100, padrão 20) e `sort` (`campo,asc` ou `campo,desc`, padrão `id,asc`). Os filtros são opcionais e se combinam. Parâmetro inválido devolve `400`.

| Listagem | Ordena por | Filtros |
|---|---|---|
| `/turmas` | `id`, `nome`, `disciplina` | `nome`, `disciplina`, `professorId` |
| `/alunos` | `id`, `nome`, `email` | `nome`, `email`, `turmaId` |
| `/atividades` | `id`, `titulo`, `prazo`, `notaMaxima` | `titulo`, `turmaId`, `prazoDe`, `prazoAte` |
| `/entregas` | `id`, `entregueEm`, `nota` | `atividadeId`, `alunoId`, `turmaId`, `atrasada`, `corrigida` |
| `/usuarios` | `id`, `nome`, `email` | `nome`, `email`, `papel` |

Os filtros de texto procuram um trecho, sem diferenciar maiúsculas. Exemplo: `GET /turmas?disciplina=back&sort=nome,asc&page=0&size=10` responde `200`:

```json
{
  "content": [{ "id": 1, "nome": "3ª fase noturno", "disciplina": "Backend" }],
  "page": 0,
  "size": 10,
  "totalElements": 1,
  "totalPages": 1
}
```

### Estatísticas da turma

`GET /turmas/{id}/estatisticas` exige o login do professor da turma: sem token, `401`; outro usuário, `403`; turma inexistente, `404`. Cada aluno deve uma entrega por atividade, então `esperadas` é alunos vezes atividades, e se divide em quatro:

| Campo | O que conta |
|---|---|
| `noPrazo` | Entregues até o dia do prazo |
| `atrasadas` | Entregues no dia seguinte, com teto de 70% (R2) |
| `pendentes` | Não entregues, mas a R2 ainda aceita |
| `perdidas` | Não entregues, e a R2 já recusa |

`aproveitamentoMedio` é a média de nota dividida pela nota máxima, em %, só das corrigidas. Fica `null` se não há nenhuma. `alunosEmRisco` lista quem perdeu pelo menos uma entrega, do pior para o melhor. Exemplo:

```json
{
  "turma": { "id": 1, "nome": "3ª fase noturno", "disciplina": "Backend" },
  "totalAlunos": 2,
  "totalAtividades": 1,
  "entregas": { "esperadas": 2, "noPrazo": 1, "atrasadas": 0, "pendentes": 0, "perdidas": 1, "aguardandoCorrecao": 0, "aproveitamentoMedio": 85.0 },
  "atividades": [
    {
      "id": 1,
      "titulo": "API REST de tarefas",
      "prazo": "2026-11-20",
      "entregas": { "esperadas": 2, "noPrazo": 1, "atrasadas": 0, "pendentes": 0, "perdidas": 1, "aguardandoCorrecao": 0, "aproveitamentoMedio": 85.0 }
    }
  ],
  "alunosEmRisco": [{ "aluno": { "id": 2, "nome": "Bia Lima" }, "entregasPerdidas": 1 }]
}
```

O contrato completo, com todas as rotas e os DTOs, está em [docs/contrato-da-api.md](docs/contrato-da-api.md).

## Como executar

Pré-requisitos: Docker Desktop aberto e Git.

```bash
git clone https://github.com/thiagodallo/entrega-certa.git
cd entrega-certa
docker compose up -d --build
```

O Compose constrói a imagem da API, sobe o PostgreSQL, espera o banco ficar pronto e só então liga a API, que aplica as migrations sozinha. Para ver o log da API: `docker compose logs -f api`.

Para os logins sobreviverem a um reinício, defina `JWT_SEGREDO` antes de subir, com 32 caracteres ou mais. Sem ele, a API sorteia uma chave a cada subida.

**Para desenvolver sem reconstruir a imagem**, com o [uv](https://docs.astral.sh/uv/) instalado:

```bash
docker compose up -d postgres                       # só o banco, na porta 5437
uv run python -m uvicorn api.main:app --port 8000   # a API, lendo o .env
```

Com a API no ar:

| Endereço | O que é |
|---|---|
| <http://localhost:8000/swagger-ui.html> | Swagger UI: as rotas, com **Try it out** para enviar requisições |
| <http://localhost:8000/v3/api-docs> | O contrato OpenAPI em JSON |
| <http://localhost:8000/painel/> | Painel de demonstração: formulários que chamam as rotas e mostram o status e o JSON de cada resposta |

O painel é uma página estática da pasta [`web/`](web), servida pela própria API. Não faz parte das camadas e não tem regra nenhuma: só envia o que foi digitado e mostra o que a API respondeu.

Para testar as rotas, use o Swagger UI ou o **Postman**. No Postman, importe todas as rotas de uma vez: **Import** → **Link** → `http://localhost:8000/v3/api-docs`.

Para parar: `docker compose stop` (ou `Ctrl+C`, se a API estiver rodando pelo uv). Para apagar o banco e rodar as migrations do zero: `docker compose down -v` e suba de novo.

## Situação do projeto

| Parte | Situação |
|---|---|
| Desenho | Pronto: problema e regras neste README; modelo de domínio e contrato da API em `docs/`, iguais ao código |
| Estrutura | As 5 entidades têm todas as camadas |
| API e regras | Turma, aluno, atividade e usuário têm cadastro, listagem, busca, atualização e remoção. A entrega tem cadastro, listagem, busca, reenvio, correção e remoção. R1 a R4 estão no `EntregaService` |
| Listagens | Página, ordem e filtros nas cinco listagens |
| Carta C4 | Login com JWT, senhas com BCrypt, `401` sem token e `403` sem permissão |
| Aplicação prática | Estatísticas da turma, só para o professor dela |
| Extra, carta C5 | `Dockerfile` da API e `docker compose up` subindo API e banco |

## Carta-desafio C4, Guardião

Carta sorteada para a equipe. Os três critérios de aceite, e onde estão:

| Critério | Como foi implementado |
|---|---|
| Rota de login que devolve um JWT válido | `POST /auth/login` confere e-mail e senha e devolve um token HS256 de 30 minutos (`api/seguranca/tokens.py`) |
| `POST`, `PUT` e `DELETE` exigem token, com `401` sem ele | `api/seguranca/guardiao.py` barra toda escrita sem `Authorization: Bearer` válido antes do Controller. Rota de escrita nova já nasce protegida |
| Senhas com hash, nunca em texto puro | BCrypt com custo 12 em `api/seguranca/senhas.py`. O banco guarda só `senha_hash`, e nenhum DTO devolve a senha |

**Integração ao tema.** O login não ficou como módulo à parte: o token diz quem é professor e quem é aluno, e as regras usam isso. O professor só altera e corrige nas turmas dele, e o aluno só entrega, reenvia ou remove em nome dele. Fora disso, `403`. As estatísticas da turma só abrem para o professor dela.

**Como demonstrar:** `POST /turmas` sem token dá `401`. Faça login, mande o token e o mesmo pedido dá `201`. Entre como aluno e tente criar uma turma: `403`. O plano da carta, a Entrega 01, está em [docs/plano-da-carta.md](docs/plano-da-carta.md).

## Documentação

| Documento | O que tem |
|---|---|
| [Modelo de domínio](docs/modelo-de-dominio.md) | Entidades, relacionamentos, diagrama das tabelas, migrations |
| [Contrato da API](docs/contrato-da-api.md) | Todas as rotas, os DTOs, exemplos de JSON e erros |
| [Plano da carta](docs/plano-da-carta.md) | A carta C4: entidades, rotas, dependências e riscos |
| [Autoavaliação](docs/autoavaliacao.md) | Os critérios da revisão do código, marcados pelo grupo |
