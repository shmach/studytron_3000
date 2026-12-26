# Plano: detecção automática do agente na primeira execução

> **Status: concluído.** Design aprovado em 2026-12-26.

## Contexto

O agente padrão é sempre `claude`, mesmo sem ele instalado: quem só tem o Antigravity recebe
`422` ao gerar o primeiro curso. O servidor passa a procurar os agentes instalados ao iniciar
e a gravar o primeiro encontrado, na ordem Claude → Antigravity.

**Fora do escopo:** verificar login ou a skill `ldd`; novos agentes; mudanças na API e nas telas.

## Decisões

| Decisão | Escolha | Motivo |
| --- | --- | --- |
| "Ainda não escolhido" | `agent: null` no `settings.json` | trocar só o vault também cria o arquivo, então a existência dele não indica escolha |
| Ordem | a do registro `AGENTS` | um agente novo entra no fim, sem segunda lista para manter |
| Detecção | `find_executable` | não abre processo, então não atrasa o início |
| Nenhum encontrado | não grava; `claude` é a reserva | tenta de novo no próximo início |
| Arquivo ilegível | não altera | regravar apagaria o que ainda dá para recuperar |
| Falha ao gravar | aviso no log | não pode impedir o servidor de subir |

**Alternativas descartadas:** rodar `--version` na varredura (até 5 s por agente no início) e
detectar a cada geração sem gravar (o agente poderia mudar sozinho).

## Etapas

Revisão do Samuel ao fim de cada uma.

- [x] **1. Configurações e detecção.** `Settings.agent` aceita `None`; `SettingsStore.agent()`
      devolve o escolhido ou a reserva; `SettingsStore.needs_agent()` diz se falta escolher;
      `services/agent_detection.py` traz `detect_agent()` e `choose_initial_agent()`.
      Testes em `test_settings_store.py` e `test_agent_detection.py`.
- [x] **2. Início do servidor e documentação.** `lifespan` em `app.py` chama
      `choose_initial_agent()`; teste com `with TestClient(app)`; atualizar `docs/SPEC.md`
      (campo `agent`, seção Agentes, testes, árvore de `docs/specs`).
