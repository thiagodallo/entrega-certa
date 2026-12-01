# Plano da Carta

**Carta sorteada:** C4, Guardião. Login com JWT, escrita só com token e senha com hash.

## Entidades afetadas

| Entidade | O que muda |
|---|---|
| `Usuario` (nova) | Conta de login: nome, e-mail, hash da senha, papel (professor ou aluno) e o aluno ligado a ela |
| `Turma` | Ganha `professor_id`, o dono da turma |

As duas mudanças estão em `V5__criar_usuarios.py`.

## Rotas afetadas

| Rota | Quem pode |
|---|---|
| `POST /auth/cadastro` (nova) | Professor com código de convite |
| `POST /auth/login` (nova) | Todos |
| `POST /alunos/{id}/acesso` (nova) | Professor da turma, que define a senha inicial do aluno |
| `POST /turmas` | Professor |
| `POST /alunos` e `POST /atividades` | Professor da turma |
| `POST /entregas` e `PUT /entregas/{id}/reenvio` | O próprio aluno |
| `PUT /entregas/{id}/correcao` | Professor da turma |

Toda escrita sem token válido responde `401`. Com token, mas sem permissão, `403`. As consultas continuam abertas.

## Dependências novas

O projeto usa Python, então elas entram no `pyproject.toml`, no lugar do `pom.xml`.

| Na disciplina (Java) | Neste projeto |
|---|---|
| Spring Security e resource server | Middleware do FastAPI em `api/seguranca` com `pyjwt` |
| `BCryptPasswordEncoder` | `bcrypt`, custo 12 |
| `application.properties` | `.env` lido com `python-dotenv` |

## Riscos e dúvidas

- A chave que assina os tokens (`JWT_SEGREDO`) não vai para o Git. Sem ela definida, a API sorteia uma a cada subida, e os logins antigos deixam de valer.
- Turmas criadas antes da V5 ficam sem professor e não aceitam escrita até receberem um.
- O token vale 30 minutos e não há como revogá-lo antes disso.
- Não há bloqueio por tentativas de senha nem troca de senha.
