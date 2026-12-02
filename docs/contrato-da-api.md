# Contrato da API

O contrato é o que o cliente da API enxerga: rotas, JSON e status.

> Todas as rotas funcionam. Toda escrita, menos o cadastro de professor e o login, exige token: sem ele, `401`; sem permissão, `403`. A única leitura fechada é a de estatísticas (ver [plano-da-carta.md](plano-da-carta.md)).

## Convenções

| Item | Valor |
|---|---|
| Endereço base | `http://localhost:8000` |
| Formato | JSON, na requisição e na resposta, com campos em `camelCase` |
| Datas | `yyyy-MM-dd` |
| Data e hora | `yyyy-MM-ddTHH:mm:ss` |
| Erros | Sempre no formato `ErroDTO` (ver [Erros](#erros)) |
| Documentação viva | `http://localhost:8000/swagger-ui.html` |

## Rotas

### Autenticação

| Verbo | Caminho | O que faz | Entrada | Saída | Sucesso | Erros | Funciona |
|---|---|---|---|---|---|---|---|
| `POST` | `/auth/cadastro` | Cadastra um professor, com o código de convite | `CadastroRequestDTO` | `UsuarioResponseDTO` | `201` | `400`, `403` | sim |
| `POST` | `/auth/login` | Devolve um token válido por 30 minutos | `LoginRequestDTO` | `LoginResponseDTO` | `200` | `400`, `401` | sim |
| `POST` | `/alunos/{id}/acesso` | O professor da turma cria o login do aluno | `AcessoRequestDTO` | `UsuarioResponseDTO` | `201` | `400`, `401`, `403`, `404` | sim |

### Usuários

Todas exigem login. Criar conta é com `POST /auth/cadastro` e `POST /alunos/{id}/acesso`.

| Verbo | Caminho | O que faz | Entrada | Saída | Sucesso | Erros | Funciona |
|---|---|---|---|---|---|---|---|
| `GET` | `/usuarios` | Lista as contas. Só professor | `page`, `size`, `sort` e filtros | `PaginaResponseDTO` de `UsuarioResponseDTO` | `200` | `400`, `401`, `403` | sim |
| `GET` | `/usuarios/{id}` | Busca uma conta. Professor vê todas; aluno, só a dele | Nenhuma | `UsuarioResponseDTO` | `200` | `401`, `403`, `404` | sim |
| `PUT` | `/usuarios/{id}` | O dono muda a conta, com a senha atual. Aluno só muda a senha | `UsuarioUpdateRequestDTO` | `UsuarioResponseDTO` | `200` | `400`, `401`, `403`, `404` | sim |
| `DELETE` | `/usuarios/{id}` | Remove a conta, pelo dono ou, se for de aluno, pelo professor da turma. Professor com turmas não sai | Nenhuma | Nenhuma (sem corpo) | `204` | `400`, `401`, `403`, `404` | sim |

### Turmas

A API simples do projeto.

| Verbo | Caminho | O que faz | Entrada | Saída | Sucesso | Erros | Funciona |
|---|---|---|---|---|---|---|---|
| `GET` | `/turmas` | Lista as turmas | `page`, `size`, `sort` e filtros | `PaginaResponseDTO` de `TurmaResponseDTO` | `200` | `400` | sim |
| `GET` | `/turmas/{id}` | Busca uma turma | Nenhuma | `TurmaResponseDTO` | `200` | `404` | sim |
| `POST` | `/turmas` | Cadastra uma turma | `TurmaRequestDTO` | `TurmaResponseDTO` | `201` | `400`, `401`, `403` | sim |
| `PUT` | `/turmas/{id}` | Atualiza uma turma | `TurmaRequestDTO` | `TurmaResponseDTO` | `200` | `400`, `401`, `403`, `404` | sim |
| `DELETE` | `/turmas/{id}` | Remove uma turma sem alunos e sem atividades | Nenhuma | Nenhuma (sem corpo) | `204` | `400`, `401`, `403`, `404` | sim |

### Alunos

| Verbo | Caminho | O que faz | Entrada | Saída | Sucesso | Erros | Funciona |
|---|---|---|---|---|---|---|---|
| `POST` | `/alunos` | Cadastra um aluno em uma turma | `AlunoRequestDTO` | `AlunoResponseDTO` | `201` | `400`, `401`, `403`, `404` | sim |
| `GET` | `/alunos` | Lista os alunos | `page`, `size`, `sort` e filtros | `PaginaResponseDTO` de `AlunoResponseDTO` | `200` | `400` | sim |
| `GET` | `/alunos/{id}` | Busca um aluno | Nenhuma | `AlunoResponseDTO` | `200` | `404` | sim |
| `PUT` | `/alunos/{id}` | Atualiza um aluno e o login dele. Com entregas, não muda de turma | `AlunoRequestDTO` | `AlunoResponseDTO` | `200` | `400`, `401`, `403`, `404` | sim |
| `DELETE` | `/alunos/{id}` | Remove um aluno sem entregas, com o login dele | Nenhuma | Nenhuma (sem corpo) | `204` | `400`, `401`, `403`, `404` | sim |

### Atividades

| Verbo | Caminho | O que faz | Entrada | Saída | Sucesso | Erros | Funciona |
|---|---|---|---|---|---|---|---|
| `POST` | `/atividades` | Cadastra uma atividade para uma turma | `AtividadeRequestDTO` | `AtividadeResponseDTO` | `201` | `400`, `401`, `403`, `404` | sim |
| `GET` | `/atividades` | Lista as atividades | `page`, `size`, `sort` e filtros | `PaginaResponseDTO` de `AtividadeResponseDTO` | `200` | `400` | sim |
| `GET` | `/atividades/{id}` | Busca uma atividade | Nenhuma | `AtividadeResponseDTO` | `200` | `404` | sim |
| `PUT` | `/atividades/{id}` | Atualiza uma atividade. Com entregas, prazo, nota máxima e turma não mudam | `AtividadeRequestDTO` | `AtividadeResponseDTO` | `200` | `400`, `401`, `403`, `404` | sim |
| `DELETE` | `/atividades/{id}` | Remove uma atividade sem entregas | Nenhuma | Nenhuma (sem corpo) | `204` | `400`, `401`, `403`, `404` | sim |

### Entregas

| Verbo | Caminho | O que faz | Entrada | Saída | Sucesso | Erros | Funciona |
|---|---|---|---|---|---|---|---|
| `GET` | `/entregas` | Lista as entregas | `page`, `size`, `sort` e filtros | `PaginaResponseDTO` de `EntregaResponseDTO` | `200` | `400` | sim |
| `GET` | `/entregas/{id}` | Busca uma entrega | Nenhuma | `EntregaResponseDTO` | `200` | `404` | sim |
| `DELETE` | `/entregas/{id}` | O aluno remove a própria entrega ainda não corrigida (R3) | Nenhuma | Nenhuma (sem corpo) | `204` | `400`, `401`, `403`, `404` | sim |

Os campos de ordenação e os filtros de cada listagem estão no [README](../README.md#listagens-página-ordem-e-filtros).

### Rotas que não são CRUD

As que nascem das regras de negócio do README.

| Verbo | Caminho | O que faz | Regra | Sucesso | Erros |
|---|---|---|---|---|---|
| `POST` | `/entregas` | Registra a entrega de um aluno, calcula se está atrasada e qual é o teto da nota | R1, R2 e R3 | `201` | `400`, `401`, `403`, `404` |
| `PUT` | `/entregas/{id}/reenvio` | Troca o link de uma entrega ainda não corrigida e recalcula atraso e teto | R2 e R3 | `200` | `400`, `401`, `403`, `404` |
| `PUT` | `/entregas/{id}/correcao` | Lança a nota da entrega | R4 | `200` | `400`, `401`, `403`, `404` |
| `GET` | `/turmas/{id}/estatisticas` | Mostra a situação das entregas da turma, por atividade e no geral, e os alunos em risco. Só o professor da turma | R2 | `200` | `401`, `403`, `404` |

As quatro funcionam. A estatística está explicada no [README](../README.md#estatísticas-da-turma). As outras três recebem e devolvem os DTOs da tabela abaixo.

## DTOs

O que entra não é igual ao que sai: o cliente não envia `id` nem campos que a API decide.

| DTO | Direção | Campos | Validações |
|---|---|---|---|
| `TurmaRequestDTO` | entrada | `nome`, `disciplina` | Os dois obrigatórios, até 100 caracteres |
| `TurmaResponseDTO` | saída | `id`, `nome`, `disciplina` | Nenhuma |
| `AlunoRequestDTO` | entrada | `nome`, `email`, `turmaId` | Os três obrigatórios; `nome` e `email` até 255 caracteres; `email` em formato de e-mail |
| `AlunoResponseDTO` | saída | `id`, `nome`, `email`, `turma` | Nenhuma |
| `AtividadeRequestDTO` | entrada | `titulo`, `descricao`, `prazo`, `notaMaxima`, `turmaId` | `descricao` opcional; `titulo` até 255 caracteres; `notaMaxima` maior que zero, até 99.99, com no máximo duas casas |
| `AtividadeResponseDTO` | saída | `id`, `titulo`, `descricao`, `prazo`, `notaMaxima`, `turma` | Nenhuma |
| `EntregaRequestDTO` | entrada | `atividadeId`, `alunoId`, `link` | Os três obrigatórios; `link` até 500 caracteres |
| `EntregaReenvioRequestDTO` | entrada | `link` | Obrigatório, até 500 caracteres |
| `EntregaCorrecaoRequestDTO` | entrada | `nota` | Obrigatória, zero ou mais, com no máximo duas casas |
| `EntregaResponseDTO` | saída | `id`, `atividade`, `aluno`, `link`, `entregueEm`, `atrasada`, `notaTeto`, `nota`, `corrigidaEm` | Nenhuma |
| `AtividadeResumoResponseDTO` | saída, dentro de `EntregaResponseDTO` | `id`, `titulo`, `prazo`, `notaMaxima` | Nenhuma |
| `AlunoResumoResponseDTO` | saída, dentro de `EntregaResponseDTO` e de `AlunoEmRiscoDTO` | `id`, `nome` | Nenhuma |
| `CadastroRequestDTO` | entrada | `nome`, `email`, `senha`, `codigoConvite` | Todos obrigatórios; `email` em formato de e-mail; `senha` de 8 caracteres a 72 bytes |
| `LoginRequestDTO` | entrada | `email`, `senha` | Os dois obrigatórios |
| `LoginResponseDTO` | saída | `token`, `tipo` (sempre `Bearer`), `expiraEm` | Nenhuma |
| `AcessoRequestDTO` | entrada | `senha` | De 8 caracteres a 72 bytes |
| `UsuarioUpdateRequestDTO` | entrada | `nome`, `email`, `senhaAtual`, `senhaNova` | `nome`, `email` e `senhaAtual` obrigatórios; `senhaNova` opcional, de 8 caracteres a 72 bytes |
| `UsuarioResponseDTO` | saída | `id`, `nome`, `email`, `papel`, `alunoId` | Nenhuma. A senha nunca sai |
| `...FiltroDTO` | entrada, na query das listagens | `page`, `size`, `sort` e os filtros de cada listagem | `page` de 0 em diante; `size` de 1 a 100; `sort` só com os campos permitidos |
| `PaginaResponseDTO` | saída das listagens | `content`, `page`, `size`, `totalElements`, `totalPages` | Nenhuma |
| `EstatisticasResponseDTO` | saída | `turma`, `totalAlunos`, `totalAtividades`, `entregas`, `atividades`, `alunosEmRisco` | Nenhuma |
| `SituacaoEntregasDTO` | saída, dentro das estatísticas | `esperadas`, `noPrazo`, `atrasadas`, `pendentes`, `perdidas`, `aguardandoCorrecao`, `aproveitamentoMedio` | Nenhuma |
| `EstatisticasAtividadeDTO` | saída, dentro das estatísticas | `id`, `titulo`, `prazo`, `entregas` | Nenhuma |
| `AlunoEmRiscoDTO` | saída, dentro das estatísticas | `aluno`, `entregasPerdidas` | Nenhuma |

Como a R2 conta o atraso: vale o dia de `entregueEm`, no relógio do servidor. Entrega até o dia do prazo está em dia; no dia seguinte, até 23h59, entra como atrasada; do segundo dia em diante é recusada. O reenvio refaz essa conta com a data do reenvio.

## Exemplos

### `POST /turmas`

Requisição:

```json
{
  "nome": "3ª fase noturno",
  "disciplina": "Backend"
}
```

Resposta, `201 Created`:

```json
{
  "id": 1,
  "nome": "3ª fase noturno",
  "disciplina": "Backend"
}
```

### `POST /entregas`

Requisição, enviada um dia depois do prazo de uma atividade que vale 10:

```json
{
  "atividadeId": 1,
  "alunoId": 1,
  "link": "https://github.com/aluno/trabalho-api-rest"
}
```

Resposta, `201 Created`:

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

### `PUT /entregas/{id}/correcao`

Requisição, para a entrega atrasada do exemplo anterior, que tem teto 7:

```json
{
  "nota": 6.5
}
```

Resposta, `200 OK`: o mesmo `EntregaResponseDTO`, agora com `"nota": 6.5` e `corrigidaEm` preenchido. Uma nota `8` devolveria `400`, com a mensagem da R4.

## Erros

Todo erro sai no mesmo formato. Este é o `404` de `GET /turmas/999`:

```json
{
  "status": 404,
  "erro": "Not Found",
  "mensagem": "Turma não encontrada: 999",
  "caminho": "/turmas/999",
  "timestamp": "2026-10-08T19:30:00",
  "campos": []
}
```

No `400` de validação, a lista `campos` traz um item por campo inválido: `{"campo": "nome", "mensagem": "Campo obrigatório"}`.

| Status | Quando acontece neste projeto |
|---|---|
| `400` | JSON ilegível ou campo inválido no DTO de entrada |
| `400` | Id do caminho que não é número, como em `GET /turmas/abc` |
| `404` | Id que não existe |
| `400` | Regra de negócio violada: a `mensagem` diz qual regra barrou o pedido |
| `400` | E-mail de aluno repetido em `POST /alunos`: `Já existe um aluno com este e-mail` |
| `401` | Sem token, token inválido ou expirado, ou e-mail e senha errados no login |
| `403` | Usuário sem permissão: não é professor, não é o professor da turma ou não é o próprio aluno |

Mensagens das regras:

| Regra | Mensagem |
|---|---|
| R1 | `R1: o aluno não pertence à turma desta atividade` |
| R2 | `R2: o prazo de entrega com atraso (1 dia) já terminou` |
| R3 | `R3: o aluno já tem uma entrega para esta atividade` e `R3: a entrega já foi corrigida e não pode ser reenviada` |
| R4 | `R4: a nota não pode passar do teto desta entrega` |
