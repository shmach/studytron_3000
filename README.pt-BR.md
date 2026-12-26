# LDD + StudyTRON 3000

[English](README.md) · **Português (Brasil)**

Ferramentas para aprender com IA: uma metodologia, uma skill para agentes de código e um app para estudar.

**LDD (Learning Driven Development)** é a ideia central do projeto: aprender uma tecnologia
construindo algo real com ajuda de um agente de IA. Em vez de gerar um curso inteiro de uma vez,
a skill `ldd` cria primeiro um esqueleto (módulos, tópicos e subtópicos) e depois produz aulas e
exercícios sob demanda, corrige o que você escreve e reforça seus pontos fracos nas aulas
seguintes. Ela funciona em três modos: curso geral, curso de projeto (parte da spec do seu
projeto, para você estudar enquanto constrói o produto) e minicurso sobre um problema pontual.
Tudo é salvo como notas Markdown, o *vault*, que também abre no Obsidian e é a única fonte de
verdade.

**StudyTRON 3000** é um serviço construído sobre o LDD: um app local (FastAPI + React) que lê o
vault e transforma os cursos em uma experiência de estudo, com trilha de tópicos, aulas,
exercícios e acompanhamento de progresso. Ele também dispara o agente por você: cria cursos e
gera aulas e exercícios a partir da interface, sem precisar abrir o terminal. A skill funciona
sozinha, com qualquer agente que leia e escreva arquivos, e o StudyTRON 3000 é uma das formas de
usar os cursos que ela gera.

## Como funciona

1. Você descreve o que quer aprender e o agente gera o **esqueleto** do curso: módulos,
   tópicos e subtópicos.
2. Aulas e exercícios são gerados **sob demanda**, tópico a tópico, pelo app.
3. Você acompanha o progresso e marca o status de cada tópico.

Agentes suportados: **Claude Code** e **Antigravity**. A escolha fica em *Configurações*,
onde também dá para testar se o agente está instalado e trocar a pasta dos cursos.

## App desktop (Windows)

O StudyTRON 3000 também pode ser instalado como aplicativo, sem precisar de Python nem Node na
máquina. Por enquanto, só há instalador para Windows.

1. Baixe o arquivo `-setup.exe` da versão mais recente na página de
   [Releases](https://github.com/shmach/studytron_3000/releases) e execute.
2. O instalador ainda não é assinado, então o Windows pode mostrar um aviso: clique em
   *Mais informações* e depois em *Executar assim mesmo*.
3. Instale um agente (`claude` ou `agy`) e a [skill `ldd`](#instalar-a-skill-no-agente), se
   ainda não tiver.
4. Abra o app e escolha a pasta dos cursos em *Configurações*.

### Gerar o instalador a partir do código

Exige [uv](https://docs.astral.sh/uv/), Node 22+ e
[Rust](https://www.rust-lang.org/tools/install). No Git Bash:

```sh
./scripts/build-desktop.sh --bundles nsis
```

O instalador sai em `apps/studytron_3000/desktop/src-tauri/target/release/bundle/nsis`.

## Como rodar

Pré-requisitos: [uv](https://docs.astral.sh/uv/), Node 22+ e pelo menos um agente
instalado (`claude` ou `agy`).

```sh
uv sync
cd apps/studytron_3000/client && npm install && cd ../../..
./run.sh
```

O servidor sobe em `http://localhost:8001` (docs em `/docs`) e o app em
`http://localhost:3000`. Para começar, aponte a pasta dos cursos na tela de *Configurações*
ou defina `VAULT_PATH` no `.env` de `apps/studytron_3000/local-server`.

### Instalar a skill no agente

#### Agentes compatíveis

A skill só pede que o agente leia e escreva arquivos, então a meta é rodar em vários agentes de
código. Situação atual:

| Agente | Status | Observações |
| --- | --- | --- |
| Claude Code | ✅ Testado | Instalação com `npx skills` ou manual |
| Antigravity | ✅ Testado | Instalação com `npx skills` (pasta `.agents/skills/ldd`); o agente lista e usa a skill |
| Codex | 🔜 Planejado | Ainda não testado |
| Kimi | 🔜 Planejado | Ainda não testado |
| Outros agentes | 🔜 Planejado | Sem suporte verificado até agora |

Legenda: ✅ testado e funcionando · 🔜 planejado, sem teste.

A forma mais simples usa o instalador [`skills`](https://github.com/vercel-labs/skills)
(precisa de Node.js):

```sh
# global: fica disponível em todos os projetos (~/.claude/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a claude-code -g --copy

# só no projeto atual (.claude/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a claude-code --copy

# Antigravity (no projeto atual, em .agents/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a antigravity --copy
```

Para atualizar depois: `npx skills update`. Testado com o **Claude Code** e o **Antigravity**;
o instalador também aceita outros agentes pela opção `-a` (veja `npx skills add --help`), mas
eles ainda não foram verificados com esta skill.

Instalação manual:

- **Claude Code:** copie a pasta `skills/ldd/` para `~/.claude/skills/ldd`.
- **Antigravity:** ele não lê `~/.claude/skills`. Copie a pasta `skills/ldd/` para
  `.agents/skills/ldd` no seu projeto.

## Estrutura

| Pasta | O que é |
| --- | --- |
| `skills/ldd/` | a skill `ldd` |
| `packages/course-parser/` | modelos e leitura do vault |
| `apps/studytron_3000/local-server/` | API FastAPI que lê o vault e roda o agente |
| `apps/studytron_3000/client/` | app React |
| `docs/` | especificação técnica (`docs/SPEC.md`) e planos de features |

## Roadmap / Próximos objetivos

1. Adicionar a configuração de provedor de IA direto no input da tela principal.
2. Adicionar mais provedores (ex.: ChatGPT).
3. Melhorar a UI das telas de Aulas e Exercícios, com a possibilidade de alterar o tamanho da
   fonte.
4. Gerar uma nova release com as modificações acima.

## Contribuindo

Leia [`docs/SPEC.md`](docs/SPEC.md) e o [`CLAUDE.md`](CLAUDE.md) antes de mexer no código.
Os commits seguem Conventional Commits.

## Licença

MIT. Veja [`LICENSE`](LICENSE).
