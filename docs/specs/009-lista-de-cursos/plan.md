# Plano: página inicial em lista

> **Status: em andamento (Tarefas 1 e 2 implementadas).** Escrito em 2026-12-26.

## Contexto

A grade de cards da página inicial ocupa muito espaço por curso e piora conforme o vault
cresce. A página passa a ser uma busca em posição fixa com uma lista compacta abaixo.

Só o frontend muda (`apps/studytron_3000/client`). Uma tarefa por vez, com revisão do Samuel
entre elas. Verificação de cada uma: `npm run typecheck`, `npm run lint`, `npm run check:i18n`
e conferência visual (tema claro e escuro, janela larga e 800×600, tamanho do app desktop).

## Tarefa 1: cursos como itens de lista

- [x] Mover `CourseCard` (com `Stat`) para `src/ui/components/CourseCard.tsx`. O conteúdo não
      muda; ele deixa de ser um link inteiro e ganha o botão "Abrir curso" no rodapé.
- [x] Criar `src/ui/components/CourseListItem.tsx`: play e título (uma linha, `truncate`) num
      único link que vai direto ao curso, `concluídos / total` e botão de informações, que abre o
      `CourseCard` num `Dialog`, com o nome do curso como `DialogTitle` para leitores de tela.
- [x] Mover `ProgressBar` para `src/ui/components/ProgressBar.tsx`; `CoursePage` também a usa.
- [x] Em `CoursesPage.tsx`, trocar a grade por uma `<ul>` única com divisórias e adaptar o
      skeleton a linhas.
- [x] Criar a chave `courses.open` ("Open course" / "Abrir curso") nos dois idiomas.

## Tarefa 2: busca em posição fixa e lista com rolagem própria

- [x] A página ocupa a altura livre entre header e rodapé, sem rolagem da janela.
- [x] Busca e lista em uma coluna central de até 672 px (`max-w-2xl`), com a busca a cerca de
      26% da altura da janela abaixo do header. Hoje ela muda de lugar conforme os resultados.
- [x] Só a lista rola (`min-h-0 overflow-y-auto`); a busca e o painel de jobs ficam parados. A lista
      tem no máximo 288 px (`max-h-72`, cerca de 5 cursos e meio).

## Tarefa 3: contagem e filtro

- [ ] Linha entre a busca e a lista: total de cursos exibidos à esquerda, filtro à direita.
- [ ] Filtro com o `DropdownMenu` existente: Todos (padrão), Concluídos, Em andamento.
- [ ] `filterCoursesByStatus` em `src/app/lib/courseSearch.ts`. Concluído = tem tópicos e todos
      estão `completed`; não usar `percent === 100`, que é arredondado (199/200 vira 100).
      Em andamento = todo o resto, inclusive 0 tópicos feitos.
- [ ] Filtro e busca se combinam, e a contagem reflete o resultado dos dois.
- [ ] Se a busca acha cursos mas o filtro esconde todos, mostrar "nenhum curso neste filtro" com
      um botão para ver todos, em vez do card que oferece criar um curso.
- [ ] Textos novos em `en.json` e `pt-BR.json`, com plural na contagem.
- [ ] Atualizar a linha da rota `/` no `docs/SPEC.md`.

O filtro não é salvo: volta para Todos ao reabrir a página.
