# StudyTRON 3000 (course-builder) — Especificação técnica

Documento de referência técnica do projeto. Descreve **o que existe hoje** no
repositório (varredura do código em 2026-10-10), as decisões de arquitetura e o
que ainda falta. Instruções de trabalho para agentes de IA ficam em `CLAUDE.md`;
planos de features pontuais ficam em `docs/specs/<nnn-feature>/`.

## 1. Visão geral

Projeto open source para geração e visualização de cursos de estudo estruturados
sobre qualquer tema (programação, mecatrônica, idiomas…). Nasce como evolução do
estudo pessoal do Samuel e caminha para ser a base de um SaaS (cursos
hospedados, com opção de self-host via clone do repositório).

Três partes desacopladas por um contrato de storage:

| Parte | Onde | Papel |
| --- | --- | --- |
| Skill de agente de IA | `skills/ldd/` | Gera o curso (esqueleto + aulas + exercícios sob demanda) e escreve Markdown no vault |
| Parser | `packages/course-parser/` | Converte o Markdown do vault em modelos Pydantic |
| Servidor local | `apps/studytron_3000/local-server/` | FastAPI sobre o parser; expõe o vault via HTTP, dispara a criação de cursos e a geração de aulas e exercícios, e altera o status de um tópico |
| Frontend | `apps/studytron_3000/client/` | React + Vite; lista cursos, mostra o currículo, aulas e exercícios, cria e apaga cursos, gera aulas e exercícios e muda o status dos tópicos |

**Regra central:** os arquivos Markdown no vault são a única fonte de verdade.
A skill escreve; o servidor/app lê (apaga cursos inteiros e altera **só a linha
`status`** do `topic-meta` de um tópico). Nenhum lado guarda estado que não
esteja no vault, com uma exceção deliberada: os jobs em andamento ficam na memória
do servidor (seção 5). O vault precisa continuar sendo um conjunto de notas
Obsidian válidas (sem HTML, sem sintaxe proprietária).

## 2. Arquitetura

```
 Agente de IA ─────────(skill ldd)──▶  VAULT (pasta de Markdown)
                                                        ▲
 apps/studytron_3000/client (React) ──HTTP──▶ apps/studytron_3000/local-server (FastAPI) ─┤ lê via course-parser
        ▲                          │                    │
        └── tipos TS gerados ◀─ OpenAPI                 └─ cria curso, gera aula e exercícios: subprocess do CLI do agente
```

### Storage adapter

A skill e o servidor nunca assumem "é arquivo": passam por um adapter
(`storage.adapter` em `config.yaml`).

- `local` (hoje): lê/escreve sob `storage.root` / `VAULT_PATH`.
- `remote` (planejado, SaaS): mesmo contrato sobre HTTP — `GET /courses`,
  `GET/PUT /courses/<slug>/<path>` com Markdown cru, API key via variável de
  ambiente cujo **nome** vai em `storage.remote.api_key_env`. O servidor local
  implementa o mesmo recorte de rotas, de modo que o frontend fala com ele como
  falará com a API hospedada. Detalhes em `skills/ldd/references/storage-adapters.md`.

### Estrutura do monorepo

```
studytron_3000/
  skills/ldd/                      Skill ldd (SKILL.md, workflows/, references/, assets/, scripts/)
  packages/course-parser/        Python: Markdown -> Pydantic (src/course_parser, tests/)
  apps/studytron_3000/local-server/             Python: FastAPI (src/local_server, main.py)
  apps/studytron_3000/client/                     React + Vite + TS (Node, fora do workspace uv)
  docs/
    SPEC.md                      este arquivo
    specs/001-web-app-i18n/      plano da internacionalização do client (concluído)
    specs/002-interactive-trail/ plano da Feature 4, trilha interativa (encerrada com escopo reduzido)
    specs/003-progresso-do-aluno/ plano da Feature 6, progresso do aluno pelo app (encerrada; Passos 11 a 13 passaram para a Feature 7)
    specs/004-feedback-de-jobs/  plano da Feature 7, feedback de jobs e decisões pendentes (encerrada; teste manual e concorrência passaram para a revisão final)
    specs/005-revisao-final/     plano da revisão final das Features 6 e 7: teste manual com a CLI real e testes de concorrência (a fazer; não é feature)
    specs/006-configuracoes/     plano da Feature 8, tela de configurações (agente, pasta dos cursos, tema, idioma; falta só o link das redes)
    specs/007-app-desktop/       plano da Feature 9, app desktop com Tauri (instalador único com client e local-server embutidos; instalador do Windows e workflow de release prontos, faltam a primeira release e o teste em máquina limpa)
    specs/008-deteccao-de-agente/ plano da detecção automática do agente na primeira execução (concluído)
    specs/009-lista-de-cursos/   plano da página inicial em lista, com busca fixa e filtro (concluído)
  run.sh                         sobe servidor + frontend juntos
  pyproject.toml                 workspace uv: packages/* e apps/studytron_3000/local-server
  CLAUDE.md                      instruções para agentes de IA
```

`.claude/` e `.agents/` (skills de dev: shadcn, migrate-radix-to-base) constam
no `.gitignore`, mas seus arquivos continuam rastreados; `skills-lock.json`
trava as versões.

## 3. Contrato de dados do vault

Formato definido pela skill (`skills/ldd/references/*`). É a mesma spec em três
formatos — **ao mudar qualquer campo, atualizar juntos**: `skills/ldd/references/*`,
models do `course-parser` e tipos gerados do frontend.

### Layout em disco

```
<courses_root>/                       (= VAULT_PATH)
  config.yaml                         defaults globais (skills/ldd/assets/config-template.yaml)
  <course-slug>/
    config.yaml                       overrides opcionais por curso
    00-curriculum.md                  esqueleto + progresso (fonte de verdade)
    lessons/<topic-id>-<slug>.md
    exercises/<topic-id>-<slug>.md            conjunto de exercícios
    exercises/<topic-id>-attempt-<n>.md       tentativa + correção
```

Slugs em kebab-case ASCII. Um diretório só é considerado curso se contiver
`00-curriculum.md`.

### `00-curriculum.md`

Front matter (YAML): `course`, `slug`, `created` (data ISO), `depth`
(`quick|standard|deep`), `level`, `goal`, `language` (ex. `pt-BR`).

Corpo:

- `# Título` e um blockquote `> …` com a visão geral do curso.
- Módulos: `## Module N — <nome>` (travessão **—**), seguido de 1–2 linhas de
  descrição.
- Tópicos: `### N.M <nome>`, sempre com um bloco ` ```topic-meta ` (YAML):

  | Campo | Valores |
  | --- | --- |
  | `id` | string igual ao id do heading (`"1.1"`) |
  | `status` | `pending` \| `in_progress` \| `completed` \| `review` |
  | `perceived_difficulty` | vazio \| `easy` \| `ok` \| `hard` |
  | `weak_points` | lista de strings curtas |
  | `last_reviewed` | data ISO ou vazio |
  | `guidance` | opcional: `guided` \| `scaffolded` \| `independent`; definido ao gerar a aula |

- Subtópicos: `- [ ] **N.M.K <nome>** — <2–3 linhas de escopo>` (`[x]` quando
  concluído). Linhas seguintes não vazias continuam a descrição.

Semântica de `status` (progresso **do aluno**, não da geração): `pending` não iniciado,
padrão de todo tópico, inclusive sem aula gerada; `in_progress` aula gerada e o aluno
está estudando (a skill define ao escrever a aula); `completed` aluno confirmou que
concluiu (a skill pergunta ao gerar a próxima aula, ou o aluno edita à mão); `review`
aluno quer revisar ou tentativas acusaram lacunas, próxima aula abre com reforço.
Um tópico só pode ser `in_progress` se a aula existir. Ao gerar uma aula, a skill
verifica se há tópicos `in_progress` e pergunta se foram concluídos, viram `review`
ou continuam em andamento.

Profundidade escala a quantidade: `quick` 3–4 módulos × 2–3 tópicos; `standard`
5–7 × 3–4; `deep` 8+ × 4–5. Atualizações de estado editam **só** o bloco
`topic-meta` e o checkbox correspondentes, nunca regeneram o arquivo (preserva
edições manuais do Obsidian).

### Aulas — `lessons/<topic-id>-<slug>.md`

Front matter: `course`, `topic`, `title`, `generated`, `covers` (lista de ids de
subtópicos) e, em cursos `project`/`mini`, `guidance` (`guided|scaffolded|independent`).
Corpo em Markdown: seção opcional "Quick review" (reforço de `weak_points`), "Where we
are", uma seção por subtópico, "Key takeaways", "What's next"; cursos `project`/`mini`
acrescentam "In your project", "Project steps" e "Build checkpoint". Estrutura completa
em `skills/ldd/references/lesson-format.md`. Sem perguntas de follow-up dentro do arquivo.

### Exercícios — `exercises/<topic-id>-<slug>.md`

Front matter: `course`, `topic`, `generated`, `difficulty_target` (1–5, começa em
2 e se ajusta pelo histórico). Seções Warm-up, Core, Challenge. **Sem
respostas** no arquivo.

### Tentativas — `exercises/<topic-id>-attempt-<n>.md`

Front matter: `course`, `topic`, `attempt` (int), `date`, `score` (string, ex.
`"4/7"`), `result` (`good|mixed|weak`), `weak_points`. Corpo: item a item com
resposta do usuário, veredito, feedback e resposta de referência. A correção
atualiza `perceived_difficulty`, `weak_points` e `status` no currículo.

### Loop de reforço

Correção de exercícios escreve `weak_points` no currículo; a próxima aula do
tópico relacionado abre com uma seção de revisão rápida antes do conteúdo novo.

### Fluxo da skill (5 workflows)

Novo curso (pergunta só profundidade/nível/objetivo, gera o currículo, **nenhuma
aula**), gerar aula, gerar exercícios, corrigir tentativa, progresso/revisão.
Sempre relê `00-curriculum.md` antes de agir — nunca confia na memória da
conversa.

## 4. `packages/course-parser`

Python ≥ 3.13, Pydantic v2 + PyYAML. Núcleo compartilhado entre o servidor local
e, no futuro, as Lambdas do SaaS (mesma linguagem do backend serverless já
planejado — daí a escolha de Python). **Somente leitura**, exceto
`delete_course` e `set_topic_status` (que só troca a linha `status` de um tópico).

### Modelos (`models.py`)

| Modelo | Campos |
| --- | --- |
| `TopicMeta` | `id`, `status: TopicStatus` (default `pending`), `perceived_difficulty \| None`, `weak_points=[]`, `last_reviewed \| None`, `guidance: GuidanceLevel \| None` |
| `TopicStatus` | alias de `Literal['pending', 'in_progress', 'completed', 'review']`; fonte única dos valores válidos, usada pelo modelo, pelo escritor e pela API |
| `Subtopic` | `id`, `title`, `description`, `completed=False` |
| `Topic` | `meta: TopicMeta`, `title`, `subtopics` |
| `Module` | `title`, `description`, `topics` |
| `Course` | `course`, `slug`, `created`, `depth`, `level`, `goal`, `language`, `overview`, `modules` |
| `Lesson` | `course`, `topic`, `title`, `generated`, `covers`, `guidance \| None`, `content` |
| `ExerciseSet` | `course`, `topic`, `generated`, `difficulty_target`, `content` |
| `Attempt` | `course`, `topic`, `attempt`, `date`, `score`, `result`, `weak_points`, `content` |
| `CourseBundle` | `course`, `lessons`, `exercise_sets`, `attempts` |

### API pública

`parse_curriculum`, `parse_lesson`, `parse_exercise_set`, `parse_attempt`,
`parse_exercise_file` (decide set vs. attempt pela presença do campo `attempt`),
`list_course_dirs`, `load_course`, `load_vault`, `delete_course` (em
`course_parser.vault`), `set_topic_status` e `TopicNotFoundError` (em
`course_parser.writers`), `TopicStatus`, `main` (CLI).

### Comportamento relevante

- `load_course` ordena aulas/exercícios por id de tópico com chave numérica
  (`1.10` depois de `1.2`) e tentativas por `(tópico, attempt)`.
- Arquivos `.md` iniciados por `.` são ignorados.
- Erros de parse são `ValueError` com o caminho do arquivo; curso sem
  `00-curriculum.md` é `FileNotFoundError`.
- Regras que o parser faz cumprir: front matter obrigatório; todo tópico precisa
  de `topic-meta`; o id do heading tem que bater com o `id` do `topic-meta`.
- `delete_course` recusa diretórios sem `00-curriculum.md` (`shutil.rmtree`).
- Normaliza CRLF → LF antes do parse.

### Escrita de status (`writers/topic_status.py`)

`set_topic_status(text, topic_id, status) -> str` é uma **função pura de texto**:
recebe o conteúdo do `00-curriculum.md` e devolve o conteúdo novo, trocando só a
linha `status:` do bloco `topic-meta` do tópico pedido. Todo o resto do arquivo
sai idêntico, byte a byte (preserva `\r\n` e o comentário que vier depois do
valor). O id é escapado antes de virar regex, então `1.1` nunca casa `1.10`.
`TopicNotFoundError` (subclasse de `ValueError`) para id inexistente; `ValueError`
para status inválido, tópico sem `topic-meta` ou bloco sem linha `status`. Quem lê
e grava o arquivo é o chamador (o servidor).

### CLI

```sh
uv run course-parser <pasta-do-curso-ou-raiz> [--compact]
```

JSON em stdout (datas ISO, `ensure_ascii=False`); erros em stderr, exit 1.

### Testes

`packages/course-parser/tests/`: `test_models`, `test_frontmatter`,
`test_curriculum`, `test_content_parsers`, `test_vault`, `test_cli`,
`test_topic_status`. Os testes leem e escrevem arquivos em UTF-8 de forma
explícita (no Windows o padrão do Python é cp1252). Fixtures
reais gerados pela skill em `tests/fixtures/` (`arduino-cpp`,
`java-para-quem-programa`) — **funcionam como spec que o parser deve continuar
aceitando**. Rodar: `uv run pytest` na raiz.

## 5. `apps/studytron_3000/local-server`

FastAPI (`fastapi[standard]`) + `python-dotenv`, importa o `course-parser`.

### Configuração

As configurações do **app** (não do estudo) ficam num arquivo JSON **fora do vault**, na pasta
de configuração do usuário (`platformdirs.user_config_dir("studytron")/settings.json`, ex.:
`%LOCALAPPDATA%\studytron` no Windows). O caminho do vault não poderia morar dentro do próprio
vault, e configuração do app não é estado de estudo, então a regra "o vault é a única fonte de
verdade" continua valendo. `SettingsStore` (`services/settings_store.py`) lê e grava esse
arquivo por escrita atômica, com um `threading.Lock` no ciclo ler-alterar-gravar.

| Campo | Padrão | Uso |
| --- | --- | --- |
| `agent` | `null` | agente que gera curso, aula e exercícios (`claude` ou `antigravity`); `null` é "ainda não escolhido", e `settings_store.agent()` usa `claude` como reserva |
| `vault_path` | `null` | raiz dos cursos escolhida no app |
| `recent_vault_paths` | `[]` | até 5 pastas usadas, a mais recente primeiro |

Arquivo ausente ou corrompido cai nos padrões (com aviso no log), sem derrubar o servidor.

| Variável | Uso |
| --- | --- |
| `VAULT_PATH` | **valor de reserva** do vault: vale só enquanto nenhuma pasta foi escolhida no app; vem do ambiente ou de `apps/studytron_3000/local-server/.env` |

O vault em uso é `settings_store.vault_path()`: o escolhido no app, senão `VAULT_PATH`. Sem
nenhum dos dois, as rotas de curso respondem 500. (`config/env.py` e a classe `Env` foram
removidas.)

### Agentes

`services/agents.py` é o registro dos agentes de código. Os dois recebem os mesmos flags
(`-p <prompt> --output-format json --dangerously-skip-permissions`), mas cada um escreve a
resposta de um jeito, então cada `Agent` traz seu executável, `build_args`, `parse_result`,
nome, `install_hint` e `skill_install_hint`:

| Agente | Executável | JSON de saída | Erro |
| --- | --- | --- | --- |
| `claude` (Claude Code) | `claude` | `{"result": "…", "is_error": false}` | `is_error: true` |
| `antigravity` | `agy` (não `antigravity`) | `{"status": "SUCCESS", "response": "…"}` | `status: "ERROR"` com o motivo em `error`, código de saída 1 |

**Detecção na primeira execução.** Ao iniciar, o `lifespan` de `app.py` chama
`choose_initial_agent` (`services/agent_detection.py`). Se nenhum agente foi escolhido, ele
grava o primeiro instalado, na ordem do registro `AGENTS` (Claude Code, depois Antigravity).
Se não achar nenhum, não grava nada e tenta de novo no próximo início. Uma escolha já gravada
é respeitada e um `settings.json` ilegível não é alterado. A busca só confirma que o
executável existe; não verifica login nem a skill.

`LocalProcess` resolve o executável com `resolve_executable` (`shutil.which`, que acha `.exe`
e `.cmd` no Windows) e levanta `AgentNotInstalledError` se faltar. O agente é sempre um
`Literal` na API, nunca um comando livre: o servidor o executa com permissões puladas.

**A skill precisa estar visível a cada agente.** Cada CLI procura skills num lugar próprio (o
Claude Code em `~/.claude/skills`; o `agy` **não** lê essa pasta). O instalador
[`skills`](https://github.com/vercel-labs/skills) resolve isso: como o servidor roda o agente
dentro da pasta do vault, a instalação é global (`npx skills add shmach/studytron_3000 --skill ldd
-a <agente> -g --copy`; o Antigravity grava em `~/.gemini/config/skills`). Para atualizar, `npx
skills update -g`. Os textos de instalação vêm de
`GET /agents` (`skill_install_hint`) e aparecem na tela de configurações; o app não verifica
se a skill está instalada.

### Rotas

| Método e rota | operation_id | Retorno / efeito |
| --- | --- | --- |
| `GET /settings` | `get_settings` | `{agent, vault_path, recent_vault_paths}`; `vault_path` é o vault em uso (pode vir de `VAULT_PATH`) |
| `PATCH /settings` | `update_settings` | Campos opcionais `agent` e `vault_path`; devolve as configurações novas. `422` para agente desconhecido ou pasta inválida (relativa, inexistente ou que não é pasta, com o motivo); `409` ao **trocar o vault** com job ativo (trocar só o agente é permitido) |
| `GET /agents` | `list_agents` | `AgentInfo[]`: `id`, `display_name`, `install_hint`, `skill_install_hint` |
| `POST /agents/{agent_id}/check` | `check_agent` | `{available, version, error}`, **sempre `200`**: `shutil.which` e depois `<executável> --version` com timeout de 5 s, sem gastar token. Ausente, timeout, falha ao iniciar e saída diferente de zero viram `available=false` com a mensagem (e como instalar) |
| `GET /courses` | `list_courses` | `CourseBundle[]` |
| `GET /courses/{slug}` | `get_course` | `CourseBundle` (404 se não existe) |
| `DELETE /courses/{slug}` | `delete_course` | 204; apaga a pasta do curso |
| `GET /courses/{slug}/lessons/{topic_id}` | `get_lesson` | `Lesson` |
| `GET /courses/{slug}/exercises/{topic_id}` | `get_exercise_set` | `ExerciseSet` |
| `PATCH /courses/{slug}/topics/{topic_id}/status` | `update_topic_status` | `Topic` atualizado. Corpo `{"status": TopicStatus}`; altera só a linha `status` do `topic-meta`. `404` curso/tópico inexistente, `409` se `in_progress` e o tópico não tem aula, `422` status inválido |
| `POST /courses/{slug}/topics/{topic_id}/lesson` | `generate_lesson` | `Job` (`202`). `404` curso/tópico, `409` se já tem aula ou há geração ativa no curso, `422` slug fora do formato do prompt **ou agente não instalado** |
| `POST /courses/{slug}/topics/{topic_id}/exercises` | `generate_exercises` | `Job` (`202`). Mesmas recusas, e `409` também se o tópico **não tem aula** ou já tem exercícios |
| `POST /courses?user_prompt=…` | `create_course` | `Job` (`user_prompt` é *query param*). `422` se o agente das configurações não está instalado |
| `GET /courses/jobs/{job_id}` | `get_job` | `Job` (`404` se não existe) |
| `GET /jobs?slug=…&active=…` | `list_jobs` | `Job[]`, do mais novo ao mais antigo, no máximo 50. `slug` filtra por curso; `active=true` só `pending`/`running`, `false` só os terminados |

`slug` vazio, `.`, `..` ou contendo `/` ou `\` vira 404 (proteção contra sair
do vault). Documentação interativa em `http://localhost:8000/docs`.

### Jobs

Criar curso, gerar aula e gerar exercícios são **jobs**: a rota responde logo com
um `Job` e a CLI do agente roda em segundo plano (`BackgroundTasks`).

`Job`: `id`, `kind` (`course_creation | lesson_generation | exercise_generation`),
`status` (`pending | running | done | error`), `slug`, `topic_id`, `error`,
`created_at` (UTC; o painel de jobs mostra o tempo decorrido) e
`pending_decisions` (`PendingDecision[]`: `topic_id` e `title`; só em jobs de aula).
O texto final da CLI fica em `Job.output`, **fora da API** (`exclude=True`).

**Criação de curso**

1. `POST /courses` valida o prompt, o vault e o agente (`422` se não estiver instalado,
   **antes** de criar o job, para ele não nascer só para falhar), cria um job `pending` e
   agenda `_run_course_creation`.
2. A tarefa marca `running`, guarda o conjunto de pastas do vault e roda o CLI do
   agente escolhido nas configurações em modo headless (por exemplo
   `claude -p <prompt> --output-format json --dangerously-skip-permissions`; o agente é lido
   na hora do pedido e vale para o job inteiro) com
   `cwd=` o vault em uso (`LocalProcess.run`, via `asyncio.to_thread(subprocess.run)`,
   timeout de 300 s).
3. O prompt (`prompts.build_course_prompt`) embrulha o pedido do usuário
   instruindo a skill `ldd` a operar de forma não interativa.
4. Ao terminar, o slug do novo curso é detectado pela **diferença** entre as
   pastas antes/depois; o job vira `done` (com `slug`) ou `error`.

**Geração de aula e de exercícios** (`_run_generation`)

1. A rota confere curso, tópico e pré-condições de forma síncrona, monta o prompt
   (`build_lesson_prompt` / `build_exercises_prompt`, que recusam `slug` e
   `topic_id` fora do formato esperado) e cria o job com `create_exclusive`.
2. **Um job de geração ativo por curso, de qualquer tipo**: a skill reescreve o
   mesmo `00-curriculum.md`. Um segundo pedido recebe `409`.
3. O prompt declara que **não há usuário presente** (modo não interativo da
   skill): não perguntar, não mudar o status de tópicos `in_progress`. O prompt de
   aula pede ainda uma linha `Pending status decision: <id> <título>` por tópico
   que espera decisão do aluno.
4. A saída da CLI é lida pelo `parse_result` do agente (ver "Agentes"; `extract_result`
   escolhe o leitor). O job só vira `done` se o curso recarregado **tiver o arquivo
   esperado** (a aula ou os exercícios do tópico); o relato do agente não basta.
   Se a CLI estoura o timeout (`CliTimeoutError`, subclasse de `RuntimeError`), o
   servidor confere o arquivo do mesmo jeito: existindo, o job vira `done` (com um
   aviso no log); faltando, vira `error` com a mensagem do timeout. A resposta do
   agente se perde com o processo, então um job de aula concluído assim **não traz
   `pending_decisions`**.
5. Em jobs de aula, `pending_decisions_from` lê as linhas `Pending status
   decision:` e as confere contra o currículo: o tópico precisa existir, estar
   `in_progress` agora e não ser o tópico cuja aula acabou de ser gerada. O
   título vem do currículo, não do texto do agente.
6. Qualquer exceção da tarefa vira job `error` (e vai para o log), para nenhum job
   ficar `running` para sempre, por exemplo com o `claude` fora do `PATH`.

`JobStore` é um dicionário em memória: jobs somem ao reiniciar o servidor, e
`GET /jobs` guarda também os terminados da execução atual.

### Status de tópico

`PATCH …/status` lê o `00-curriculum.md` **como bytes** (preserva `\r\n`), chama
`set_topic_status` e grava por arquivo temporário + `os.replace` (nunca um arquivo
pela metade). Um `threading.Lock` cobre o ciclo ler-alterar-gravar entre
requisições. O lock não alcança o processo da CLI: a UI evita a corrida
desabilitando o seletor enquanto há job ativo no curso.

### CORS e execução

CORS liberado para `http://localhost:3000` e `http://localhost:5173`, métodos
`GET`, `POST`, `PATCH`, `DELETE`. Entrada: `apps/studytron_3000/local-server/main.py`
(re-exporta `app`); `uv run local-server` roda uvicorn com reload em
`127.0.0.1:8000`.

### Testes

`apps/studytron_3000/local-server/tests/` (`uv run pytest` na raiz): `test_status_route`,
`test_lesson_job`, `test_exercise_job`, `test_jobs_list`, `test_pending_decisions`,
`test_prompts`, `test_local_process` (inclui o timeout), `test_settings_store`,
`test_settings_routes`, `test_agent_check`, `test_agent_selection`,
`test_agent_detection`. Usam `TestClient`, um vault temporário
copiado das fixtures do `course-parser` e uma CLI simulada (`fake_cli` no
`conftest.py`): nenhum teste chama o agente de verdade, e nenhum toca o vault do `.env`
nem as configurações reais. Duas fixtures automáticas garantem isso: `isolated_settings`
aponta o `SettingsStore` para um arquivo temporário e esquece `VAULT_PATH`; `agents_installed`
finge todos os agentes no `PATH`, para a suíte não depender da máquina.

### Contrato OpenAPI

`uv run export-openapi --out apps/studytron_3000/client/openapi.json` grava
`app.openapi()`; o frontend gera os tipos a partir dele (seção 6.5).

## 6. `apps/studytron_3000/client`

React 19 + Vite 8 + TypeScript 5.9, Tailwind v4, shadcn/ui (Radix), React
Router 8, TanStack Query 5, `openapi-fetch`, i18next. Node 22+; **fora** do
workspace uv.

### 6.1 Aliases e estrutura

Aliases (em `tsconfig.app.json` e `vite.config.ts`): `@app/*` → `src/app/*`,
`@ui/*` → `src/ui/*`, `@router/*` → `src/router/*`.

```
src/
  main.tsx, App.tsx                providers: QueryClient, ThemeProvider, RouterProvider
  router/index.tsx                 rotas
  app/
    api/ client.ts queries.ts schema.d.ts(gerado)
    context/ThemeContext.tsx
    hooks/   courses/ (useCourses useCourse useCreateCourse useDeleteCourse useUpdateTopicStatus)
             jobs/ (useJobs useJobsWatcher useCourseJob useGeneration)
             settings/ (useSettings useUpdateSettings useAgents useAgentCheck)
             useLesson useExerciseSet useDebounce useIsMobile
    i18n/    index.ts i18next.d.ts locales/{en,pt-BR}.json
    lib/     progress.ts courseSearch.ts query-client.ts routes.ts topic.ts jobs.ts utils.ts
  ui/
    components/  AppLayout, LanguageSelector, ThemeSelector, CourseQuestionnaireDialog,
                 DeleteCourseDialog, ErrorState, StatusBadge, StatusSelect, Markdown,
                 NotGeneratedCard, GenerateButton, GenerationProgress, BodySkeleton,
                 JobsPanel, PendingStatusDialog, CourseListItem, CourseListToolbar, CourseCard,
                 ProgressBar,
                 AgentSettings, VaultSettings, ThemeSettings, LanguageSettings, AboutSettings,
                 trail/ (Trail, ModuleSection, TopicCard)
    components/ui/  primitivas shadcn (AlertDialog, Dialog, DropdownMenu, Input, Textarea,
                    Sonner, badge, button, card, skeleton, questionnaire)
    utils/       statusStyle.ts
    pages/       CoursesPage, CoursePage, LessonPage, ExercisesPage, SettingsPage, NotFoundPage
    styles/index.css
```

> Arquivos em `components/ui/` têm capitalização mista (`Input.tsx`,
> `button.tsx`). Imports precisam bater **exatamente** com o nome no Git — o
> `tsc` acusa diferença de caixa mesmo no Windows.

### 6.2 Rotas

| Path | Componente | Conteúdo |
| --- | --- | --- |
| `/` | `CoursesPage` | busca (debounce, sem acentos) em posição fixa, painel de jobs em andamento, total de cursos exibidos, filtro por situação (todos, concluídos, em andamento = todo curso não concluído) e lista com rolagem própria; cada linha abre o curso e tem um botão que mostra o card de detalhes num dialog. Busca sem resultado oferece criar o curso via questionário |
| `/courses/:slug` | `CoursePage` | metadados, progresso, visão geral, trilha do currículo (módulos → tópicos coloridos por status, com indicadores de aula e exercícios), exclusão |
| `/courses/:slug/topics/:topicId` | `LessonPage` | aula em Markdown, detalhes do tópico, seletor de status, anterior/próximo, botão para gerar a aula e, quando só ela existe, os exercícios (carregada com `lazy`) |
| `/courses/:slug/topics/:topicId/exercises` | `ExercisesPage` | exercícios em Markdown (somente leitura), botão para gerá-los (inativo sem aula) (carregada com `lazy`) |
| `/settings` | `SettingsPage` | cinco seções: agente (escolha, teste e instruções da skill), pasta dos cursos, tema, idioma e link do repositório (carregada com `lazy`) |
| `*` | `NotFoundPage` | 404 |

Todas dentro de `AppLayout` (header com seletores de idioma e tema, a engrenagem das configurações + `<Outlet/>`, o `Toaster`, o observador de jobs e o diálogo de decisão pendente).

### 6.3 Camada de dados

- `api/client.ts`: cliente `openapi-fetch` tipado (`paths` do `schema.d.ts`),
  base URL `VITE_API_BASE_URL` (default `http://localhost:8000`), aliases de tipo
  (`CourseBundle`, `Topic`, `TopicStatus`…) e `ApiError(status, message)`.
  O resto do app **não** importa de `schema.d.ts` diretamente.
- `api/queries.ts`: `courseKeys` (fábrica de query keys), `unwrap` (normaliza
  `{data,error,response}` em data-ou-throw), `coursesListQuery`,
  `courseDetailQuery`, `courseLessonQuery`, `courseExercisesQuery`,
  `courseJobQuery` (polling de 2 s até `done`/`error`), `jobsQuery` (`GET /jobs`,
  repete a cada 2 s **só enquanto algum job da resposta está rodando**; sem job
  ativo, só ao focar a janela), `createCourseJob`, `generateLesson`,
  `generateExercises`, `updateTopicStatus`, `deleteCourse` (204 sem corpo).
- Configurações: `settingsQuery` e `agentsQuery` (`staleTime: Infinity`), `updateSettings` e
  `checkAgent`. O teste do agente é uma **query** por agente (`agentCheckQuery`), não uma
  mutation: roda ao abrir a tela e ao trocar de agente, e o botão "Testar agente" só
  chama `refetch()`; sem refetch ao focar a janela, porque o `agy` leva ~2 s.
  `useUpdateSettings` grava a resposta no cache e invalida os cursos (outro vault, outros
  cursos).
- Hooks de escrita: `useUpdateTopicStatus` (invalida o curso com `exact: true` e a
  lista de cursos, sem refazer aula e exercícios) e `useGeneration` (inicia a
  geração e acompanha os jobs do curso para travar os botões).
- `useJobsWatcher` (montado em `AppLayout`) é a **única fonte de avisos de job**:
  compara cada lista de jobs com a anterior (`diffJobs`, em `lib/jobs.ts`) e dispara
  os toasts de início, fim e erro (`sonner`), invalida o curso, a aula e os exercícios
  do job que terminou e entrega ao diálogo as decisões pendentes de uma aula. A
  primeira lista só registra o estado, sem avisar. `JobsPanel` lê a mesma lista
  (mesma requisição) e mostra só `pending`/`running`.
- `lib/query-client.ts`: `staleTime` 30 s, `retry` 1.
- `lib/progress.ts`: `computeProgress(course)` → totais por status e percentual
  de tópicos `completed`.

### 6.4 Fluxos

- **Criar curso:** busca sem resultado → `CourseQuestionnaireDialog` (nível,
  profundidade, objetivo, ênfase, idioma) → monta prompt em inglês
  (`Create a course about: …`, `Student level:`, `Depth:`, …) → `POST /courses`
  → polling do job → ao `done`, invalida `courseKeys.list()`.
- **Excluir curso:** `DeleteCourseDialog` (AlertDialog) → `DELETE` → volta a `/`.
- **Mudar o status de um tópico:** `StatusSelect` no cabeçalho da `LessonPage`
  (menu com os quatro status). "Em andamento" fica inativo sem aula; o controle
  inteiro fica inativo enquanto há job ativo no curso.
- **Gerar aula ou exercícios:** `GenerateButton` nos cartões "ainda não gerado".
  Com o job do tópico rodando mostra o `GenerationProgress`; com outra geração
  rodando no curso, fica inativo. Ao fim do job a tela atualiza sozinha.
- **Configurar o app:** engrenagem no header → `/settings`. Trocar o agente grava na hora e
  dispara o teste; a pasta dos cursos é colada num campo (o navegador não entrega o caminho
  real de uma pasta) e validada pelo servidor, com a lista das recentes; ambas ficam
  inativas enquanto há job ativo. Tema e idioma continuam no navegador (`localStorage`).
- **Progresso exibido:** `% = completed / total tópicos`; badges por status e
  presença de aula/exercícios por tópico.

### 6.5 Tipos gerados

```sh
cd apps/studytron_3000/client && npm run generate:types
```

Roda `uv run export-openapi --out openapi.json` e `openapi-typescript` →
`src/app/api/schema.d.ts`. Ambos (`openapi.json` e `schema.d.ts`) são
**versionados** juntos, para um clone novo compilar sem o servidor no ar.
Regerar sempre que models Pydantic ou rotas mudarem.

### 6.6 Internacionalização

`i18next` + `react-i18next` + `i18next-browser-languagedetector`.

- Base/fallback `en`; tradução `pt-BR` em
  `src/app/i18n/locales/{en,pt-BR}.json` (objeto `translation` único).
- Detecção: `localStorage['studytron:language']`, depois `navigator`; a escolha
  é persistida. `<html lang>` acompanha `i18n.resolvedLanguage`.
- Chaves tipadas via `i18next.d.ts` (typo em chave quebra o `tsc`).
- `LanguageSelector` no header; nomes nativos fixos ("English", "Português").
- `npm run check:i18n` falha se os catálogos divergirem em chaves.
- **Fora de escopo da tradução:** conteúdo do vault (fica no idioma gerado),
  valores enviados à API (`beginner`, `hands-on practice`, status do
  `topic-meta`) — só os *rótulos* são traduzidos. Detalhes do plano:
  `docs/specs/001-web-app-i18n/plan.md`.

### 6.7 Tema

`ThemeProvider` com `light | dark | system`, persistido em
`localStorage['studytron:theme']`, aplica a classe no `<html>`.

## 7. Tooling e qualidade

| Área | Ferramenta | Detalhe |
| --- | --- | --- |
| Python | `uv` | workspace na raiz; `.python-version`; `uv.lock` |
| Python lint/format | `ruff` | config em `packages/course-parser/pyproject.toml` (linha 100, aspas simples, regras `E,F,I,UP,B`), rodado via `.pre-commit-config.yaml` |
| Python testes | `pytest` | grupo `dev` do workspace; cobre o `course-parser` e o `local-server` (seção 5) |
| JS lint/format | `oxlint` + `prettier` | `lint-staged` nos arquivos staged |
| Commits | `commitlint` (conventional) | hook `commit-msg` do husky |
| Hooks | husky + pre-commit | `.husky/pre-commit` roda `uvx pre-commit run` e `lint-staged`; o hook do pre-commit **não é versionado** em `.git/hooks` |

Setup único do pre-commit após clonar:

```sh
uv tool install pre-commit
pre-commit install
```

Scripts do client: `dev`, `build` (`tsc -b && vite build`), `preview`, `typecheck`
(`tsc -b`), `lint` (`oxlint`), `generate:types`, `check:i18n`.

Verificação padrão antes de entregar mudança no client: `npm run typecheck`,
`npm run lint`, `npm run check:i18n`. No Python: `uv run pytest`,
`uv run ruff check`, `uv run ruff format`. Ao regerar os tipos
(`npm run generate:types`), o `schema.d.ts` sai com aspas duplas e 4 espaços; o
hook de commit roda `prettier --write` e devolve o formato do projeto.

## 8. Como rodar

Tudo junto (bash): `./run.sh` — sobe `fastapi dev apps/studytron_3000/local-server/main.py` em
`:8001` e `npm run dev` do client (exige `apps/studytron_3000/client/node_modules`).

A pasta dos cursos e o agente também podem ser escolhidos na tela de configurações
(`/settings`); `VAULT_PATH` vira só o valor de reserva.

Separado:

```sh
uv sync
VAULT_PATH=/caminho/do/vault uv run fastapi dev apps/studytron_3000/local-server/main.py   # :8000
cd apps/studytron_3000/client && npm install && npm run dev                                # Vite
```

> `vite.config.ts` fixa a porta do dev server em **3000**; `run.sh` e os READMEs
> ainda citam 5173. O CORS aceita as duas.

### App desktop

`./scripts/build-desktop.sh --bundles nsis` gera o instalador do Windows em
`apps/studytron_3000/desktop/src-tauri/target/release/bundle/nsis`. A ordem é: executável do
`local-server` (PyInstaller `--onedir`), build do client e bundle do Tauri. O core Rust inicia o
servidor numa porta livre em `127.0.0.1`, espera o `GET /health`, informa a URL ao client e
encerra o servidor ao fechar. O vault, a skill e o agente ficam fora do instalador.

A janela abre maximizada, já com o servidor no ar (`tauri.conf.json`); restaurada, tem 1280×800,
e o mínimo é 800×600.

#### Ícones

Os desenhos ficam em `apps/studytron_3000/desktop/icon-source`: `icon.svg` (a logo completa) e
`icon-small.svg` (simplificado, para 16 a 48 px e para o favicon do client). Não edite
`src-tauri/icons` nem `client/public/favicon.svg` à mão: mude o SVG e rode
`uv run scripts/build_icons.py` na raiz.

#### Publicar uma versão

O workflow `.github/workflows/release.yml` faz o mesmo build no GitHub Actions (só Windows, por
enquanto):

1. Atualize `version` em `apps/studytron_3000/desktop/src-tauri/tauri.conf.json`, que é a versão
   do instalador, e faça o commit. Mantenha `Cargo.toml` e `package.json` do desktop iguais.
2. Crie e envie a tag com a mesma versão: `git tag v0.1.0 && git push origin v0.1.0`. Se a tag e
   a versão forem diferentes, o workflow falha antes do build.
3. A release é criada como **rascunho**. Baixe o instalador, teste e publique pela página de
   Releases.

A execução manual (`workflow_dispatch`) não cria release: o instalador fica nos artefatos da
execução. O botão só aparece quando o workflow está na `master`.

## 9. Estado atual e roadmap

### Concluído

| Item | Observação |
| --- | --- |
| Skill `ldd` | 8 workflows em `skills/ldd/workflows/`, formatos em `skills/ldd/references/`, validador em `skills/ldd/scripts/validate.py` |
| `course-parser` | modelos, parsers, loader do vault, CLI, testes com fixtures reais |
| `local-server` | leitura de cursos/aulas/exercícios, exclusão, criação de curso e geração de aula e exercícios por job, mudança de status, listagem de jobs, CORS, export OpenAPI; testes com CLI simulada |
| Frontend base | Vite + Tailwind + shadcn, tipos gerados, TanStack Query, roteamento |
| Lista e detalhe de curso | busca, progresso, visão geral |
| Trilha do currículo | Feature 4 (escopo reduzido): timeline em `CoursePage`, substitui a lista antiga; o clique no card leva à página de aula |
| Página de aula | Feature 5 (parcial): `LessonPage` com Markdown + Shiki, detalhes do tópico, navegação anterior/próximo, estados de carregamento/erro/aula não gerada; carregada com `lazy` no router. Página de exercícios somente leitura e indicadores de aula/exercícios nos cards. Links do Markdown e LaTeX adiados |
| Progresso do aluno pelo app | Feature 6 (encerrada): seletor de status na `LessonPage`; botões para gerar aula e exercícios, com progresso do job; `PATCH` de status, rotas de geração, `GET /jobs` e `pending_decisions` no servidor. Painel de jobs, toasts e diálogo de decisão ficaram para a Feature 7 |
| Feedback de jobs | Feature 7 (encerrada): `JobsPanel` na tela inicial, toasts de início e fim, `PendingStatusDialog`, `Job.created_at` e aceite do arquivo gravado quando a CLI estoura o timeout. A validação com a CLI real e a concorrência estão na revisão final |
| Tela de configurações | Feature 8 (Passo 11 pendente): escolha do agente (Claude Code ou Antigravity) com teste de instalação, pasta dos cursos, tema, idioma e link do repositório; a geração usa o agente escolhido. Falta o link das redes |
| Criar/excluir curso pela UI | questionário → job → polling |
| i18n EN + pt-BR | plano `001` concluído |
| Tema claro/escuro/sistema | |

### Histórico do protótipo (Features 0–3, todas entregues)

| Feature | Escopo | Entrega |
| --- | --- | --- |
| 0 — Validar a skill | 3 casos de teste (novo curso, gerar aula, corrigir exercício) num vault real; ajuste de `skills/ldd/references/*` | Curso real no vault, usado como fixture do parser |
| 1 — `course-parser` | Setup com `uv`/`ruff`/`pytest`; models; parser de currículo, aulas e exercícios/tentativas; testes sobre o curso real | Vault real convertido em JSON estruturado via CLI |
| 2 — `local-server` | FastAPI importando o parser; listar cursos, currículo, aula e exercício; config do vault via `.env` | API em `localhost`, testável pelo Swagger UI |
| 3 — Esqueleto do frontend | Vite + React + TS + Tailwind + shadcn; tipos gerados do OpenAPI; TanStack Query; roteamento lista → curso | App mostrando dados da API ponta a ponta |

### Roadmap / Próximos objetivos

Nesta ordem:

1. Adicionar a configuração de provedor de IA direto no input da tela principal.
2. Adicionar mais provedores (ex.: ChatGPT).
3. Melhorar a UI das telas de Aulas e Exercícios, com a possibilidade de alterar o tamanho da
   fonte.
4. Gerar uma nova release com as modificações acima.

### Etapas futuras de desenvolvimento

Cada etapa entrega um incremento demonstrável. Escopo mínimo primeiro; extras
marcados como *stretch*.

#### Feature 4 — Trilha interativa (estilo [roadmap.sh](https://roadmap.sh/frontend)) — encerrada

Encerrada com escopo reduzido (decisão de 2026-10-19). O que foi entregue é o
componente de timeline; o painel lateral, a alternância Trilha / Lista e a
legenda dedicada foram **descartados** (detalhes de tópico ficam na página de
aula da Feature 5; a legenda já existe em `CoursePage` com `StatusBadge` +
contagens). React Flow foi avaliado e descartado por ser um canvas com
zoom/arrastar. Histórico em `docs/specs/002-interactive-trail/plan.md`.

- [x] Timeline vertical em HTML/CSS (`ui/components/trail/`): módulos na
      espinha, tópicos em grade responsiva logo abaixo.
- [x] Cor/ícone do card por `status` (`pending` / `in_progress` / `completed` /
      `review`), lidos de `Topic.meta.status` (`statusStyle.ts`).
- [~] Painel lateral com subtópicos: **descartado** (vai para a página de aula).
- [~] Alternância Trilha / Lista em `?view=`: **descartada**.

A `Trail` já está montada em `CoursePage` e **substituiu** a lista de cards
antiga (removida; não há alternância). O clique no card agora navega para a
aula (Feature 5), e o `TopicCard` indica se há aula/exercícios.

Notas de design:

- O currículo **não tem campo estruturado de pré-requisito**; relações do tipo
  "builds on 2.3" aparecem só em prosa. A trilha não desenha setas: a ordem do
  currículo é a ordem da página. Pré-requisitos explícitos exigiriam novo campo
  em `topic-meta` (atualizar skill, parser e tipos TS).
- Todos os dados vêm de `GET /courses/{slug}`; nenhuma rota nova.

#### Feature 5 — Página de aula e exercícios

- [x] Clique no card da trilha (`TopicCard`) navega para a aula do tópico
      (`app/lib/routes.ts`). O card é o próprio `Link` e mostra ícones de
      aula/exercícios disponíveis, derivados de `bundle.lessons` /
      `exercise_sets` (`CoursePage` → `Trail` → `ModuleSection` → `TopicCard`).
- [x] Renderização de Markdown com `react-markdown` + Shiki (syntax highlighting):
      `ui/components/Markdown.tsx` (GFM, tema claro/escuro via CSS variables,
      blocos sem linguagem caem em texto simples).
- [x] Páginas de aula e exercícios importadas com `lazy` no router
      (`router/index.tsx`), para o Shiki não pesar no bundle da lista de cursos.
- [x] Página de aula (`ui/pages/LessonPage.tsx`) com navegação anterior/próximo
      pela ordem do currículo (`app/lib/topic.ts`). Mostra também os detalhes do
      tópico (subtópicos, weak points, dificuldade percebida), que antes iriam
      para um painel lateral. Trata carregamento, erro com retry, tópico
      inexistente e aula não gerada (404).
- [x] Página de exercícios (`ui/pages/ExercisesPage.tsx`) — **somente leitura**,
      sem correção pela UI. Mesmos estados da aula (skeleton, erro com retry,
      404 "não gerado") e volta para a aula do tópico.

**Entrega:** fluxo completo trilha → tópico → aula → exercícios, lendo o vault
real pela API.

Notas de design:

- Queries em `api/queries.ts` e hooks `useLesson` / `useExerciseSet` já
  existem; as rotas `lessons` e `exercises` estão em `router/index.tsx`.
- As rotas `GET /courses/{slug}/lessons/{topic_id}` e
  `GET /courses/{slug}/exercises/{topic_id}` já existem e retornam `Lesson` /
  `ExerciseSet` com o Markdown em `content`; o frontend já consome a de aula.
- `CourseBundle` já traz `lessons` e `exercise_sets`; os conjuntos de
  tópicos com aula/exercício se derivam de `lessons` / `exercise_sets`
  (`lessons.map(l => l.topic)`), base para os links e badges dos cards.
- A navegação anterior/próximo deve seguir a ordem módulo → tópico do
  currículo (a mesma usada para ordenar aulas no loader).
- Conteúdo do vault não é traduzido; só a casca da UI.
- Exercícios não contêm respostas; a correção continua sendo feita pela skill
  (o app só lê no MVP).

#### Feature 6 — Progresso do aluno pelo app — encerrada

Encerrada em 2026-10-25 com os Passos 1 a 10 entregues. Os Passos 11 a 13 passaram
para a Feature 7. Histórico, decisões e resultados de cada passo em
`docs/specs/003-progresso-do-aluno/plan.md`.

- [x] Rota `PATCH /courses/{slug}/topics/{topic_id}/status`: altera só a linha `status`
      do bloco `topic-meta`, sem regenerar o arquivo (`course_parser.writers`). Aceita só
      `pending | in_progress | completed | review`. Recusa `in_progress` se a aula do
      tópico não existir (`409`).
- [x] Prompts de aula e de exercícios declaram o modo não interativo (a skill não
      pode perguntar com ninguém do outro lado) e a CLI é lida por `extract_result`.
- [x] Rotas `POST …/lesson` e `POST …/exercises`, com job; um job de geração ativo por
      curso; o job só termina bem se o arquivo esperado existir.
- [x] `GET /jobs` (lista de jobs, com filtros) e `Job.pending_decisions`: o servidor lê as
      linhas `Pending status decision: <id> <título>` e as confere contra o currículo.
- [x] Tipos TS regerados e `Job` no lugar de `CourseCreationJob`.
- [x] `StatusSelect` na página de aula e botões "Gerar aula" / "Gerar exercícios" com
      progresso do job.

**Entrega:** o aluno gera a aula e os exercícios de um tópico e muda o status dele pelo
app ou pelo Obsidian, e o app reflete a mudança sem regenerar nenhum arquivo.

Notas de design:

- A correção de exercícios continua marcando `completed` quando o resultado é `good`
  ([skills/ldd/references/exercises-format.md](../skills/ldd/references/exercises-format.md)).
  Isso é aceito: o aluno pode sempre corrigir o status à mão.
- A rota de status **não** marca os checkboxes dos subtópicos nem mexe em
  `last_reviewed`. Ao marcar `completed` pelo app, os checkboxes ficam desmarcados até o
  aluno editar à mão ou a skill rodar de novo; é uma inconsistência aceita.
- As decisões pendentes não são persistidas: vivem no job (em memória) e voltam a ser
  pedidas na próxima geração de aula.
- Edição concorrente com o Obsidian continua em aberto (ver "Decisões adiadas").
- Tempos medidos de geração: exercícios ≈ 43 s, aula entre ≈ 68 s e ≈ 90 s; em uma
  execução isolada a CLI levou mais de 3 min para encerrar. O timeout é de 300 s.

#### Feature 7 — Feedback de jobs e decisões pendentes — encerrada

Fecha a parte de interface da Feature 6: o aluno acompanha os jobs sem abrir cada curso,
é avisado quando terminam e responde às decisões pendentes. O servidor e os tipos já estão
prontos. Plano e passos em `docs/specs/004-feedback-de-jobs/plan.md`.

- [x] **Painel de jobs na tela inicial** (`JobsPanel`): só os jobs em andamento, de todos os
      tipos; o job some do painel ao terminar (sem histórico).
- [x] **Toasts** (`sonner`, via shadcn) quando um job começa e quando termina (sucesso ou
      erro), por um observador global (`useJobsWatcher`) no `AppLayout`; a primeira
      consulta só registra o estado, sem avisar.
- [x] **Diálogo de decisão pendente** (`PendingStatusDialog`): ao terminar uma aula com
      `pending_decisions`, pergunta ao aluno (concluí / quero revisar / ainda estou
      estudando); cada opção chama a rota de status. Sem resposta, nada muda.
- [x] Timeout **depois** de escrever o arquivo: decidido (opção A) e implementado; o job
      vira `done` se o arquivo existe. Ver "Jobs".

#### Feature 8 — Tela de configurações — Passo 11 pendente

Antes, o app só gerava com o Claude Code (fixo no código) e o vault vinha só do `.env`. Agora o
aluno escolhe o agente, confere que ele existe e muda a pasta dos cursos pela interface.
Plano e passos em `docs/specs/006-configuracoes/plan.md`.

- [x] **Servidor:** registro de agentes com leitor de resultado por agente, arquivo de
      configurações fora do vault, `GET`/`PATCH /settings`, `GET /agents`,
      `POST /agents/{agent_id}/check` e geração com o agente escolhido (recusa com `422`
      antes de criar o job se ele não está instalado).
- [x] **Tela `/settings`:** agente (dropdown, teste e instruções de instalação da skill),
      pasta dos cursos (campo, recentes, trava com job ativo), tema (três botões), idioma e
      link do repositório.
- [x] `README.md` (inglês) e `README.pt-BR.md` na raiz do repositório.
- [ ] **Passo 11 — link das redes do autor:** fica para quando os endereços forem informados.
- Fora do escopo: escolher o modelo dentro do agente (o `agy models` mostra que dá), instalar
  o agente ou a skill pelo app, outros agentes, configurações por curso, seletor nativo de
  pastas.

#### Revisão final (não é feature)

Etapa de validação das Features 6 e 7, sem código novo: o que só a CLI real e o uso
simultâneo mostram. Um bug achado aqui vira correção avulsa. Checklist e roteiro em
`docs/specs/005-revisao-final/plan.md`.

- [ ] **Teste manual de ponta a ponta** com um vault de teste e a CLI real (13 itens:
      status, geração de aula e exercícios, painel, toasts, diálogo de decisão, CRLF e
      tempos reais de geração). O fluxo de interface já foi conferido no navegador com uma
      CLI simulada.
- [ ] **Testes de concorrência:** duas gerações no mesmo curso, status durante uma geração,
      duas abas, edição no Obsidian durante a escrita, reinício do servidor com job em
      andamento, `PATCH` em paralelo. Critério: nenhum arquivo corrompido e nenhum job
      preso em `running`.
- [ ] Rodar a verificação completa do CLAUDE.md e atualizar "Tempos medidos de geração".

#### Stretch (pós-protótipo)

- [ ] **Atualização em tempo real:** `watchfiles` observando o vault + SSE do
      FastAPI, para o frontend refletir o que a skill gera sem F5. Hoje o app
      depende de `staleTime` (30 s), refetch no foco e do polling dos jobs.
- [ ] **Empacotamento desktop (Tauri)** (Feature 9): instalador do Windows e workflow de
      release prontos; faltam a primeira release, o teste em máquina limpa e os outros sistemas.
- [ ] **Publicar `course-parser` no PyPI** como pacote independente.

### Decisões adiadas (não descartadas)

- **Suporte a LaTeX no Markdown:** fórmulas inline (`$\rightarrow$`), usadas em
  aulas do vault (ex.: `ai-engineer` 1.1), hoje aparecem como texto literal.
  Exigiria `remark-math` + `rehype-katex` + CSS do KaTeX. Só retomar se virar um
  problema real de leitura.
- **Links no Markdown renderizado:** wikilinks `[[...]]` e links relativos para
  `.md` do vault aparecem quebrados em `Markdown.tsx`; links externos estão sem
  `rel="noopener noreferrer"`. Retomar mais adiante, junto com a definição de como
  o app resolve links entre notas do vault.
- **Edição concorrente com o Obsidian:** o write-back de status já existe (só a linha
  `status`, com escrita atômica), mas continua sujeito a o Obsidian sobrescrever a
  mudança se gravar o mesmo arquivo depois. Resolver só depois do resto estável.
- **Tauri:** alternativa/evolução ao servidor local + navegador.
- **File System Access API** (`showDirectoryPicker`): modo "zero instalação",
  só Chromium.
- **Backend do SaaS (AWS serverless):** reaproveita `course-parser` e o mesmo
  frontend; vem depois do app local provar o conceito.
- **Armazenamento em nuvem e sincronização entre dispositivos:** por enquanto o
  vault continua local e é a fonte de verdade, inclusive para progresso. Quando o
  SaaS for planejado, decidir: (a) separação conteúdo (bucket, imutável por versão)
  × progresso (banco por usuário com API de escrita); (b) provedor (AWS ou
  Cloudflare); (c) geração na máquina do usuário ou em worker; (d) destino do
  Obsidian (editor ou somente leitura); (e) autenticação e contas, pré-requisito
  para o app mobile sincronizar entre dispositivos.

## 10. Pontos de atenção conhecidos

- Criação de curso e geração de aula e de exercícios usam
  `--dangerously-skip-permissions` e executam o CLI do agente (`claude` ou `agy`, o escolhido nas configurações) no
  vault; adequado apenas para uso local/de confiança.
- `JobStore` em memória e detecção do slug por diff de pastas na criação de curso
  (vulnerável a criações simultâneas e a reinício do servidor). Os jobs de geração
  têm trava de um por curso, mas ela só foi coberta por testes de unidade.
- O timeout de 300 s vale para o processo da CLI. Se ele estoura depois de a aula ou os
  exercícios serem gravados, o job vira `done`, aceitando um arquivo que o agente pode
  não ter terminado de escrever; nesse caso não há `pending_decisions`.
- A CLI pode gravar `.claude/model-roles.json` dentro do `VAULT_PATH`, por causa de
  um hook de início de sessão do ambiente do usuário. Anterior à Feature 6; não
  corrigido.
- `create_course` recebe `user_prompt` como query string (prompts longos podem
  esbarrar em limites de URL).
- Resquícios de debug: `print` em `routes/courses.py`, `console.log(job)` e
  `TODO` de exibir erro de job em `CoursesPage.tsx`.
- `PATCH /settings` deixa quem fala com o servidor apontar o `cwd` do agente (que roda com
  `--dangerously-skip-permissions`) para qualquer pasta. O CORS limita a origens locais e o
  app é de uso local; para o SaaS isso precisa de outro desenho.
- As configurações vivem fora do vault e fora do Git: quem troca de máquina recomeça nos
  padrões. A checagem de job ativo do `PATCH /settings` e a gravação não são atômicas
  (aceitável para um usuário local).
- A skill instalada com `--copy` é uma cópia por agente: ao mudar `skills/ldd/`, é preciso
  atualizar (`npx skills update -g`). O app só mostra as instruções, não verifica a instalação.
- Sem `--dangerously-skip-permissions`, o `agy` responde `SUCCESS` com `response` vazio e
  `denied_actions`; o servidor sempre passa o flag, então não afeta o app.
- READMEs de `apps/studytron_3000/client` e `apps/studytron_3000/local-server` estão defasados (layout de
  `src/`, tabela de rotas, porta do Vite).
- `.specify/` (spec-kit) aparece deletado na árvore de trabalho (mudança ainda
  não commitada); planos de feature vivem em `docs/specs/`.
