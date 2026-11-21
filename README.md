# LDD + StudyTRON 3000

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

## Como rodar

Pré-requisitos: [uv](https://docs.astral.sh/uv/), Node 22+ e pelo menos um agente
instalado (`claude` ou `agy`).

```sh
uv sync
cd apps/studytron_3000/client && npm install && cd ../../..
./run.sh
```

O servidor sobe em `http://localhost:8000` (docs em `/docs`) e o app em
`http://localhost:3000`. Para começar, aponte a pasta dos cursos na tela de *Configurações*
ou defina `VAULT_PATH` no `.env` de `apps/studytron_3000/local-server`.

### Instalar a skill no agente

#### Agentes compatíveis

A skill só pede que o agente leia e escreva arquivos, então a meta é rodar em vários agentes de
código. Situação atual:

| Agente | Status | Observações |
| --- | --- | --- |
| Claude Code | ✅ Testado | Instalação com `npx skills` ou manual |
| Antigravity | 🟡 Parcial | O app já executa o agente; a skill é instalada manualmente como plugin e ainda não foi validada com o instalador |
| Codex | 🔜 Planejado | Ainda não testado |
| Kimi | 🔜 Planejado | Ainda não testado |
| Outros agentes | 🔜 Planejado | Sem suporte verificado até agora |

Legenda: ✅ testado e funcionando · 🟡 funciona com ressalvas · 🔜 planejado, sem teste.

A forma mais simples usa o instalador [`skills`](https://github.com/vercel-labs/skills)
(precisa de Node.js):

```sh
# global: fica disponível em todos os projetos (~/.claude/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a claude-code -g --copy

# só no projeto atual (.claude/skills/ldd)
npx skills add shmach/studytron_3000 --skill ldd -a claude-code --copy
```

Para atualizar depois: `npx skills update`. Testado com o **Claude Code**; o instalador
também aceita outros agentes pela opção `-a` (veja `npx skills add --help`), mas eles ainda
não foram verificados com esta skill.

Instalação manual:

- **Claude Code:** copie a pasta `skills/ldd/` para `~/.claude/skills/ldd`.
- **Antigravity:** ele não lê `~/.claude/skills`. Empacote a skill como plugin (uma pasta com
  `plugin.json` contendo `{"name": "ldd"}` e a pasta `skills/ldd/` copiada para
  `skills/ldd`) e rode `agy plugin install <pasta>`.

## Estrutura

| Pasta | O que é |
| --- | --- |
| `skills/ldd/` | a skill `ldd` |
| `packages/course-parser/` | modelos e leitura do vault |
| `apps/studytron_3000/local-server/` | API FastAPI que lê o vault e roda o agente |
| `apps/studytron_3000/client/` | app React |
| `docs/` | especificação técnica (`docs/SPEC.md`) e planos de features |

## Contribuindo

Leia [`docs/SPEC.md`](docs/SPEC.md) e o [`CLAUDE.md`](CLAUDE.md) antes de mexer no código.
Os commits seguem Conventional Commits.

## Licença

MIT. Veja [`LICENSE`](LICENSE).
