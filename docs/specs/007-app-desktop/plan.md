# Plan: Feature 9 — App desktop com Tauri

> **Status: em andamento.** Passos 1 a 5 e 7 concluídos; no Passo 6 falta o teste em máquina
> limpa; no Passo 8 o workflow existe só para Windows e falta a primeira release. Plano escrito em 2026-11-21. Especificação de origem:
> [`docs/SPEC.md`](../../SPEC.md), seção 9 (a entrada da Feature 9 entra no último passo).
> Segue o formato de [`006-configuracoes`](../006-configuracoes/plan.md).

## Contexto

Hoje, para usar o StudyTRON 3000, a pessoa precisa clonar o repositório, instalar `uv` e
Node 22+, rodar `uv sync` e `npm install` e subir dois processos (`./run.sh`). Isso serve para
quem desenvolve, mas não para quem só quer estudar. O objetivo do projeto é virar um serviço
dentro do LDD que qualquer pessoa instale com um clique.

A Feature 9 empacota o app como **aplicativo desktop com [Tauri](https://tauri.app/)**: um
único instalador que já traz o `client` (React) e o `local-server` (FastAPI). A pessoa só
precisa de **duas coisas além do instalador**: a skill `ldd` instalada no agente e o próprio
agente (Claude Code ou Antigravity), como hoje.

**Entrega:** um instalador para Windows (primeiro alvo) que, depois de instalado, abre uma
janela com o app funcionando, sem terminal, sem Python, sem Node e sem `uv` na máquina.

**Fora do escopo (por enquanto):**

- Instaladores de macOS e Linux. O desenho os considera, mas o primeiro alvo é só o Windows.
  Entram no Passo 8.
- Assinatura de código (certificado do Windows, notarização do macOS). Sem ela o sistema
  mostra um aviso de "app não reconhecido"; aceitável na primeira versão.
- Atualização automática do app (`tauri-plugin-updater`).
- Embutir ou instalar a skill e os agentes. Continuam sendo instalados pelo usuário (README).
- Mudar o contrato do vault, as rotas da API ou o formato dos cursos.

## Estado de partida

| Peça | Situação hoje | Onde |
| --- | --- | --- |
| Client React + Vite | roda em `:3000` (dev); URL da API vem de `VITE_API_BASE_URL`, padrão `http://localhost:8000` | `apps/studytron_3000/client/vite.config.ts`, `src/app/api/client.ts` |
| local-server FastAPI | sobe com `uv run fastapi dev` na porta 8000 | `apps/studytron_3000/local-server/main.py`, `run.sh` |
| CORS | libera só `http://localhost:3000` e `:5173` | `local_server/app.py` (`DEV_ORIGINS`) |
| Configurações do usuário | já ficam fora do repositório, em `platformdirs.user_config_dir("studytron")` | `services/settings_store.py` |
| Localização dos agentes | `shutil.which("claude" / "agy")`, depende do `PATH` do processo | `services/agent_check.py`, `services/local_process.py` |
| Python | `requires-python >=3.13` | `pyproject.toml` |
| Rust / Cargo | **não instalados** na máquina de desenvolvimento | — |

## Decisões de design (e por quê)

| Decisão | Escolha | Motivo |
| --- | --- | --- |
| Casca desktop | **Tauri 2** | Instalador pequeno (usa o WebView do sistema, sem embutir Chromium) e suporte nativo a *sidecar*. Alternativa descartada: Electron, que pesa dezenas de MB a mais e não ajuda com o Python. |
| Como o servidor entra | **Sidecar**: o `local-server` vira um executável único, que o Tauri inicia ao abrir o app e encerra ao fechar | Mantém a arquitetura atual (client fala HTTP com o servidor). Nenhuma rota muda. |
| Empacotar o Python | **PyInstaller** (modo `--onedir` ou `--onefile`, a decidir no Passo 2) | Padrão para FastAPI. Alternativa a avaliar só se falhar: Nuitka. |
| Onde fica o código | `apps/studytron_3000/desktop/` (projeto Tauri), ao lado de `client/` e `local-server/` | O desktop é mais um app do serviço StudyTRON 3000. |
| Porta do servidor | **dinâmica**: o Tauri escolhe uma porta livre e a passa ao sidecar e ao client | Porta fixa pode estar ocupada; dois apps na mesma porta quebrariam. |
| CORS | liberar também a origem do WebView do Tauri (`http://tauri.localhost` no Windows, `tauri://localhost` no macOS/Linux), configurável por variável de ambiente | O client deixa de ser servido por `localhost:3000`. |
| Vault e skill | continuam **fora** do instalador | O vault é dado do usuário; a skill é instalada no agente (README). |
| Dev e produção | `./run.sh` continua funcionando para quem desenvolve; o desktop é um caminho a mais | Não obrigar o desenvolvimento a passar pelo Tauri. |

## Pré-requisitos do ambiente (Passo 0)

1. **Rust** via [`rustup`](https://rustup.rs/) (inclui `cargo`).
2. **Windows:** Microsoft C++ Build Tools (carga de trabalho "Desktop development with C++") e
   o WebView2 (já vem no Windows 11).
3. **Tauri CLI:** `npm install -D @tauri-apps/cli` (no projeto `desktop/`).
4. **PyInstaller** como dependência de desenvolvimento do `local-server` (`uv add --dev`).
5. Conferir se o **PyInstaller suporta o Python em uso** (a máquina de desenvolvimento tem o
   3.15, e o projeto pede 3.13+). Se não suportar, fixar o `.python-version` numa versão
   suportada para o build.

## Passos

Cada passo termina com algo que dá para rodar e conferir. Só avançamos depois de validar o
anterior.

### Passo 1 — App Tauri vazio abrindo o client

Criar `apps/studytron_3000/desktop/` com `npm create tauri-app` (ou `tauri init`) apontando
`devUrl` para `http://localhost:3000` e `frontendDist` para `../client/dist`. Rodar
`npm run tauri dev` com o client e o servidor subidos à mão.

**Verificação:** a janela nativa abre e o app funciona como no navegador.

### Passo 2 — Empacotar o local-server num executável

Gerar o executável com PyInstaller a partir de `main.py` (incluir imports ocultos que o
FastAPI/uvicorn exigirem). Por enquanto a porta pode continuar fixa (a porta dinâmica entra no Passo 3). Rodar o executável **sozinho**, fora
do Tauri.

**Verificação:** `GET /docs` e `GET /agents` respondem a partir do executável, numa pasta sem
Python no `PATH`. Anotar o tamanho do executável e o tempo de inicialização.

### Passo 3 — Porta dinâmica e CORS do app

Servidor: aceitar `--port` (ou `STUDYTRON_PORT`) e uma lista de origens extras via variável de
ambiente, mantendo `DEV_ORIGINS` como padrão. Client: obter a URL da API em tempo de execução
(o Tauri a informa), com `VITE_API_BASE_URL` como reserva para desenvolvimento.

**Verificação:** testes de CORS no `local-server` (origem do Tauri aceita, origem
desconhecida recusada) e `npm run typecheck && npm run lint && npm run check:i18n` no client.

### Passo 4 — Tauri inicia e encerra o sidecar

Registrar o executável como `externalBin` no `tauri.conf.json`, iniciá-lo ao abrir o app com
uma porta livre, esperar o servidor responder (`/docs` ou uma rota leve de saúde) antes de
mostrar a janela, e **encerrá-lo ao fechar** (inclusive quando o app é morto).

**Verificação:** abrir e fechar o app várias vezes e conferir no Gerenciador de Tarefas que
não sobra processo do servidor. Fechar o app com um job em andamento.

### Passo 5 — Agentes encontrados fora do terminal

Apps abertos pelo menu Iniciar nem sempre herdam o `PATH` do terminal, e `shutil.which` pode
não achar `claude` ou `agy`. Testar a tela de Configurações → *Testar agente* no app
instalado. Se falhar, ampliar a busca (por exemplo, pastas conhecidas de instalação) e deixar
o caminho do executável configurável.

**Verificação:** com o app aberto pelo menu Iniciar, o teste do agente acusa "instalado" para
os dois agentes e a geração de um curso funciona de ponta a ponta.

### Passo 6 — Instalador e teste em máquina limpa

Rodar `npm run tauri build` e gerar o `.msi`/`.exe`. Instalar numa máquina (ou VM) sem Python,
Node, `uv` nem Rust, com a skill e um agente instalados.

**Verificação:** instalar, abrir, escolher a pasta dos cursos, criar um curso, gerar uma aula
e um exercício, fechar e reabrir mantendo as configurações. Desinstalar sem deixar o servidor
rodando.

### Passo 7 — Script de build e documentação

Um comando único (script na raiz, por exemplo `scripts/build-desktop.*`) que gera o
executável do servidor, o build do client e o instalador, nessa ordem. Atualizar README
(instalação pelo instalador), `docs/SPEC.md` (seção de arquitetura e "Como rodar") e
`CLAUDE.md` (comandos de desktop).

**Verificação:** a partir de um clone limpo, o script gera o instalador.

### Passo 8 — CI e outros sistemas (último)

GitHub Actions com uma máquina por sistema (Windows, macOS, Linux), publicando os
instaladores numa *release*. Avaliar assinatura de código depois que o fluxo básico estiver
estável.

**Situação:** `.github/workflows/release.yml` gera só o instalador do Windows. Como publicar:
[`docs/SPEC.md`](../../SPEC.md), "Publicar uma versão". Antes de incluir os outros sistemas:

- **Release única:** criar a release num job anterior e passar o `releaseId` aos demais. Jobs em
  paralelo podem criar [rascunhos duplicados](https://github.com/tauri-apps/tauri-action/issues/914).
- **Linux:** começar com `--bundles deb`. O AppImage
  [altera os binários embutidos](https://github.com/tauri-apps/tauri/issues/11898) e pode quebrar
  o `local-server`. O `LD_LIBRARY_PATH` que o PyInstaller altera já é restaurado para os agentes
  (`services/agent_env.py`), mas falta testar num Linux real.
- **macOS:** a assinatura ad-hoc já está no `tauri.conf.json`, mas não substitui a notarização:
  explicar no README como liberar o app. `macos-latest` só gera para Apple Silicon. Conferir se
  o `local-server` abre dentro do `.app`, porque o Tauri
  [não preserva links simbólicos](https://github.com/tauri-apps/tauri/issues/13219).

**Verificação:** uma tag gera uma release com os instaladores anexados.

### Passo 9 — Fechamento

1. Registrar a Feature 9 em `docs/SPEC.md` (seções 2 e 9) e marcar o status deste plano.
2. Rodar as verificações do `CLAUDE.md`:

```sh
# frontend (em apps/studytron_3000/client)
npm run typecheck && npm run lint && npm run check:i18n

# Python (na raiz)
uv run pytest
uv run ruff check packages/course-parser apps/studytron_3000/local-server
uv run ruff format --check packages/course-parser apps/studytron_3000/local-server
```

## Questões abertas

1. **`--onefile` ou `--onedir` no PyInstaller?** `--onefile` entrega um arquivo só, mas
   descompacta a cada inicialização (mais lento e alvo de antivírus); `--onedir` abre mais
   rápido, mas vira uma pasta que o Tauri precisa incluir como recurso. Decidir com medição no
   Passo 2.
2. **O PyInstaller aceita o Python 3.15 (ou 3.13/3.14)?** Conferir no Passo 0. Se não, fixar o
   Python do build.
3. **Rota de saúde.** Usar `/docs` para saber se o servidor subiu ou criar `GET /health`
   (contrato novo, exigiria regerar `openapi.json` e `schema.d.ts`)? A segunda é mais limpa.
4. **`PATH` dos agentes.** O `shutil.which` basta no Windows aberto pelo menu Iniciar? Só o
   Passo 5 responde.
5. **Sem certificado de código,** o SmartScreen avisa na instalação. Aceitar na primeira
   versão ou investir antes de divulgar?
6. **Nome e identificador do app** (`productName`, `identifier` reverso do Tauri). Definir no
   Passo 1; depois de publicado, trocar o identificador afeta a instalação.

## Pontos de atenção que a feature cria

- **Dois ciclos de build** (Python e Rust/Node) que precisam estar sincronizados: o instalador
  só vale se o executável do servidor e o client forem gerados da mesma versão do código.
- **Mudou rota ou models do servidor?** Além de regerar os tipos TS (`npm run generate:types`),
  é preciso regerar o executável do sidecar antes de empacotar.
- **Tamanho e desempenho:** o sidecar com Python embutido costuma ter dezenas de MB; medir
  tempo de abertura, porque a janela só pode aparecer depois que o servidor responder.
- **Processo órfão:** se o app fechar de forma abrupta, o servidor pode continuar rodando e
  ocupar recursos; o Passo 4 trata disso.
- **Segurança:** o servidor continua escutando só em `127.0.0.1`. Não abrir a porta para a
  rede, porque o servidor executa agentes com permissões puladas.
- **`run.sh` e o desenvolvimento** seguem como estão; não regredir o fluxo atual ao adaptar o
  client para a URL em tempo de execução.

## Registro

- 2026-11-21: plano escrito. Nenhum passo iniciado.
- 2026-12-06: Passo 2 concluído. `local-server.spec` (PyInstaller `--onedir`, Python 3.13) gera
  `dist/local-server/` com 37 MB. Executável rodado com `PATH` reduzido a `System32`: `/docs`
  e `/agents` respondem 200, servidor pronto em ~1,5 s. PyInstaller declarado como dependência de
  desenvolvimento do `local-server`. Comparação `--onefile` x `--onedir` adiada: seguimos com
  `--onedir` (a pasta `_internal` entra como `resources` no Tauri, Passo 4).
- 2026-12-06: Passo 3 concluído no código. Servidor: CORS extra por `STUDYTRON_CORS_ORIGINS`,
  `GET /health` (questão aberta 3 resolvida: rota própria) e `--port`/`STUDYTRON_PORT`.
  Client: `initApi()` resolve a URL da API antes de montar o React (`invoke('get_api_base_url')`
  no Tauri; `VITE_API_BASE_URL` no navegador). O comando `get_api_base_url` ainda não existe no
  Rust: entra no Passo 4.
- 2026-12-22: Passos 4 e 5 concluídos. O servidor entra como `bundle.resources` (e não
  `externalBin`), porque o build é `--onedir`. Agentes buscados no caminho configurado, no `PATH`
  e nas pastas conhecidas de instalação.
- 2026-12-22: Passo 7 concluído: `scripts/build-desktop.sh` gera o instalador NSIS por usuário
  (cerca de 21 MB), com README, `SPEC.md` e `CLAUDE.md` atualizados.
- 2026-12-22: Passo 6 parcial. Instalação testada e funcionando na máquina de desenvolvimento.
  **Pendente:** o teste numa máquina limpa (sem Python, Node nem Rust), adiado.
