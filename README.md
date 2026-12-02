# Entrega Certa

API para o professor controlar as entregas de atividades de uma turma: quem entregou, quando entregou, se foi no prazo e qual nota cada entrega pode receber.

Projeto Final da disciplina de Backend (Engenharia de Software, SATC). **Etapa 1: arquitetura do backend.**

## Índice

- [Integrantes](#integrantes)
- [O problema](#o-problema)
- [Tecnologias](#tecnologias)
- [Arquitetura](#arquitetura)
- [Entidades](#entidades)
- [Rotas](#rotas)
- [Como executar](#como-executar)
- [Situação do projeto](#situação-do-projeto)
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
| Professor | Cadastra turmas, alunos e atividades, e corrige as entregas |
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

**Fora do escopo:** envio de arquivos (a entrega é um link), aluno em mais de uma turma, notificações e cálculo de média final.

## Tecnologias

| O quê | Qual |
|---|---|
| Linguagem | Python 3.12 ou mais novo |
| Framework | FastAPI, com Pydantic para os DTOs e a validação |
| Acesso ao banco | SQLAlchemy 2.0, com o driver pg8000 |
| Banco de dados | PostgreSQL 16, em Docker |
| Migrations | Alembic |
| Documentação da API | Swagger UI, gerado pelo FastAPI |
| Autenticação | JWT com `pyjwt` e hash de senha com `bcrypt` |
| Configuração | `.env` lido com `python-dotenv` |
| Dependências | uv |

### Python no lugar de Java

O template e os critérios da disciplina foram escritos para Java + Spring Boot. Este projeto mantém as mesmas camadas, os mesmos nomes de classe e os mesmos endereços, com as ferramentas equivalentes:

| Critério | No template (Java) | Neste projeto (Python) |
|---|---|---|
| P1 Sobe pelo README | `./mvnw spring-boot:run` | `uv run python -m uvicorn api.main:app --port 8000` |
| P2 Camadas | Pacotes em `src/main/java/api/` | Pastas em [`api/`](api): `controller`, `service`, `mapper`, `repository`, `model`, `dto`, `config` |
| P3 Banco e entidades | Flyway, `@Entity` e `ddl-auto=validate` | Alembic em [`db/migration`](db/migration), classes do SQLAlchemy em `api/model` e a conferência de [`api/config/migracoes.py`](api/config/migracoes.py), que impede a API de subir se a entidade não bater com a tabela |
| P4 DTOs | `record` com Bean Validation | Modelos do Pydantic em `api/dto` |
| P5 Estrutura | Injeção pelo construtor do Spring | Construtor com `Depends` do FastAPI. Comentário no topo de cada arquivo |
| P6 API simples | `@RestController`, `RecursoNaoEncontradoException` | `APIRouter`, e a mesma `RecursoNaoEncontradoException` em `api/service` |
| P7 e P8 Regras | `RegraDeNegocioException` no Service | A mesma `RegraDeNegocioException`, lançada no Service |
| Formato de erro | `ApiExceptionHandler`, `ErroDTO` | [`api_exception_handler.py`](api/controller/api_exception_handler.py), com o mesmo `ErroDTO` |
| Swagger | springdoc-openapi | FastAPI, nos mesmos caminhos `/swagger-ui.html` e `/v3/api-docs` |

## Arquitetura

A API é organizada em camadas. Uma requisição entra pelo Controller, passa pelo Service, que aplica as regras de negócio, e chega ao banco pelo Repository; a resposta faz o caminho de volta. O Mapper converte DTO em entidade e entidade em DTO.

**Mapa da estrutura.** Uma linha por entidade. Em cada célula, a classe e a situação: **pronta**, **implementada** (já tem lógica), **em parte** (só uma parte das rotas), **montada** (criada, ligada às outras, ainda sem lógica) ou **a criar**.

| Entidade | Migration | Model | Repository | DTOs | Mapper | Service | Controller |
|---|---|---|---|---|---|---|---|
| Turma | `V1__criar_turmas.py`, pronta | `Turma`, pronta | `TurmaRepository`, pronta | `TurmaRequestDTO`, `TurmaResponseDTO`, prontos | `TurmaMapper`, implementada | `TurmaService`, implementada | `turma_controller`, implementada |
| Aluno | `V2__criar_alunos.py`, pronta | `Aluno`, pronta | `AlunoRepository`, pronta | `AlunoRequestDTO`, `AlunoResponseDTO`, prontos | `AlunoMapper`, implementada | `AlunoService`, implementada | `aluno_controller`, implementada |
| Atividade | `V3__criar_atividades.py`, pronta | `Atividade`, pronta | `AtividadeRepository`, pronta | `AtividadeRequestDTO`, `AtividadeResponseDTO`, prontos | `AtividadeMapper`, implementada | `AtividadeService`, implementada | `atividade_controller`, implementada |
| Entrega | `V4__criar_entregas.py`, pronta | `Entrega`, pronta | `EntregaRepository`, pronta | `EntregaRequestDTO`, `EntregaReenvioRequestDTO`, `EntregaCorrecaoRequestDTO`, `EntregaResponseDTO`, `AtividadeResumoResponseDTO`, `AlunoResumoResponseDTO`, prontos | `EntregaMapper`, implementada | `EntregaService`, implementada (R1 a R4) | `entrega_controller`, implementada |

Fora das entidades ficam a conexão com o banco, as migrations na subida, o Swagger e o formato único de erro, em `api/config` e `api/controller/api_exception_handler.py`. As exceções de `404` de cada entidade (`TurmaNaoEncontradaException` e as outras três) moram em `api/service`.

## Entidades

| Entidade | O que representa | Como se relaciona |
|---|---|---|
| Turma | Um grupo de alunos de uma disciplina | Tem vários alunos e várias atividades |
| Aluno | Quem entrega os trabalhos | Pertence a uma turma e faz várias entregas |
| Atividade | Um trabalho com prazo e nota máxima | Pertence a uma turma e recebe várias entregas |
| Entrega | O envio de um aluno para uma atividade | Pertence a um aluno e a uma atividade |

Atributos, tipos e o diagrama das tabelas estão em [docs/modelo-de-dominio.md](docs/modelo-de-dominio.md).

## Rotas

### As que já funcionam

| Verbo | Caminho | O que faz | Sucesso | Erros |
|---|---|---|---|---|
| `POST` | `/turmas` | Cadastra uma turma | `201` | `400` |
| `GET` | `/turmas` | Lista as turmas | `200` | Nenhum |
| `GET` | `/turmas/{id}` | Busca uma turma | `200` | `404` |
| `POST` | `/alunos` | Cadastra um aluno em uma turma | `201` | `400`, `404` |
| `POST` | `/atividades` | Cadastra uma atividade para uma turma | `201` | `400`, `404` |
| `POST` | `/entregas` | Registra uma entrega, aplicando R1, R2 e R3 | `201` | `400`, `404` |
| `GET` | `/entregas/{id}` | Busca uma entrega | `200` | `404` |
| `PUT` | `/entregas/{id}/reenvio` | Troca o link de uma entrega não corrigida, aplicando R2 e R3 | `200` | `400`, `404` |
| `PUT` | `/entregas/{id}/correcao` | Lança a nota da entrega, aplicando R4 | `200` | `400`, `404` |

### Autenticação

| Verbo | Caminho | O que faz | Sucesso | Erros |
|---|---|---|---|---|
| `POST` | `/auth/cadastro` | Cadastra um professor, com o `CODIGO_DE_CONVITE` do `.env` | `201` | `400`, `403` |
| `POST` | `/auth/login` | Devolve um token válido por 30 minutos | `200` | `400`, `401` |
| `POST` | `/alunos/{id}/acesso` | O professor da turma cria o login do aluno | `201` | `400`, `401`, `403`, `404` |

Todo `POST`, `PUT` e `DELETE`, menos o cadastro e o login, exige o cabeçalho `Authorization: Bearer <token>`. Sem token válido a resposta é `401`, e sem permissão é `403`. Para manter os logins entre reinícios da API, defina a variável de ambiente `JWT_SEGREDO`, com 32 caracteres ou mais.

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

Um campo inválido também devolve `400`, com a lista `campos` dizendo qual campo corrigir. Um id que não existe devolve `404`.

### Listagens: página, ordem e filtros

Os quatro `GET` de listagem aceitam `page` (a partir de 0), `size` (1 a 100, padrão 20) e `sort` (`campo,asc` ou `campo,desc`, padrão `id,asc`). Os filtros são opcionais e se combinam. Parâmetro inválido devolve `400`.

| Listagem | Ordena por | Filtros |
|---|---|---|
| `/turmas` | `id`, `nome`, `disciplina` | `nome`, `disciplina`, `professorId` |
| `/alunos` | `id`, `nome`, `email` | `nome`, `email`, `turmaId` |
| `/atividades` | `id`, `titulo`, `prazo`, `notaMaxima` | `titulo`, `turmaId`, `prazoDe`, `prazoAte` |
| `/entregas` | `id`, `entregueEm`, `nota` | `atividadeId`, `alunoId`, `turmaId`, `atrasada`, `corrigida` |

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

### Atualizar e remover

Todas exigem token e respondem `400`, `401`, `403` ou `404` em caso de erro.

| Verbo | Caminho | Quem pode | Quando é recusada |
|---|---|---|---|
| `PUT` | `/turmas/{id}` | Professor da turma | Campo inválido |
| `DELETE` | `/turmas/{id}` | Professor da turma | Turma com alunos ou atividades |
| `PUT` | `/alunos/{id}` | Professor da turma | E-mail em uso, ou troca de turma de quem já tem entregas |
| `DELETE` | `/alunos/{id}` | Professor da turma | Aluno com entregas |
| `PUT` | `/atividades/{id}` | Professor da turma | Com entregas, prazo, nota máxima e turma não mudam |
| `DELETE` | `/atividades/{id}` | Professor da turma | Atividade com entregas |
| `DELETE` | `/entregas/{id}` | O próprio aluno | Entrega já corrigida (R3) |

As consultas `GET /alunos`, `GET /alunos/{id}`, `GET /atividades`, `GET /atividades/{id}` e `GET /entregas` também respondem.

O contrato completo, com todas as rotas e os DTOs, está em [docs/contrato-da-api.md](docs/contrato-da-api.md).

## Como executar

Pré-requisitos: [uv](https://docs.astral.sh/uv/), Docker Desktop aberto e Git. O uv baixa o Python e as dependências sozinho.

```bash
git clone https://github.com/thiagodallo/entrega-certa.git
cd entrega-certa

docker compose up -d                                # sobe o PostgreSQL na porta 5437
uv run python -m uvicorn api.main:app --port 8000   # aplica as migrations e sobe a API
```

Com a API no ar:

| Endereço | O que é |
|---|---|
| <http://localhost:8000/swagger-ui.html> | Swagger UI: as rotas, com **Try it out** para enviar requisições |
| <http://localhost:8000/v3/api-docs> | O contrato OpenAPI em JSON |
| <http://localhost:8000/painel/> | Painel de demonstração: formulários que chamam as rotas e mostram o status e o JSON de cada resposta |

O painel é uma página estática da pasta [`web/`](web), servida pela própria API. Não faz parte das camadas e não tem regra nenhuma: só envia o que foi digitado e mostra o que a API respondeu.

Para testar as rotas, use o Swagger UI ou o **Postman**. No Postman, importe todas as rotas de uma vez: **Import** → **Link** → `http://localhost:8000/v3/api-docs`.

Para parar: `Ctrl+C` na API e `docker compose stop` no banco. Para apagar o banco e rodar as migrations do zero: `docker compose down -v` e suba de novo.

## Situação do projeto

| Parte | Situação |
|---|---|
| Desenho | Pronto: problema e regras neste README; modelo de domínio e contrato da API em `docs/`, iguais ao código |
| Estrutura | As 4 entidades têm todas as camadas |
| API e regras | As quatro entidades têm cadastro, listagem, busca, atualização e remoção. A entrega é atualizada pelo reenvio e pela correção. As quatro regras, R1 a R4, estão implementadas no `EntregaService` |
## Documentação

| Documento | O que tem |
|---|---|
| [Modelo de domínio](docs/modelo-de-dominio.md) | Entidades, relacionamentos, diagrama das tabelas, migrations |
| [Contrato da API](docs/contrato-da-api.md) | Todas as rotas, os DTOs, exemplos de JSON e erros |
| [Plano da carta](docs/plano-da-carta.md) | A carta C4: entidades, rotas, dependências e riscos |
| [Autoavaliação](docs/autoavaliacao.md) | Os critérios da revisão do código, marcados pelo grupo |
