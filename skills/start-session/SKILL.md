---
name: start-session
description: Ouvre une session de travail sur un projet pour le reprendre sans rien réexpliquer. Relit l'état, la suite prévue et ce qui traîne, demande l'objectif, puis fait confirmer le plan avant toute modification. À lancer au début d'une session, ou quand la personne dit « on reprend » ou « où en est-on ? ».
argument-hint: "[objectif de la session]"
allowed-tools: Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/contexte.sh" *)
---

# Démarrer une session

Objectif donné : $ARGUMENTS

## Contexte du projet, déjà rassemblé

!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/contexte.sh" demarrer "${CLAUDE_PROJECT_DIR}"`

## Étapes

Le bloc ci-dessus remplace la lecture de `project-state/`. Ouvrir une autre section de l'état ou de la suite seulement si l'objectif la touche, par son numéro de ligne.

1. **Relever ce qui compte.** Où en est le projet, et ce qui traîne dans git : le nommer suffit, sans l'ouvrir. Un travail non enregistré est souvent le signe d'une session interrompue. L'état est daté : recouper avec le projet les faits dont l'objectif dépend. En cas d'écart, le projet a raison, et l'écart se dit.
2. **Fixer l'objectif.** S'il est vide, citer le premier point de la suite, demander l'objectif et s'arrêter là. S'il est donné, ouvrir maintenant les documents qu'il appelle, et eux seuls.
3. **Résumer et attendre l'accord.** En quelques lignes, en français courant : l'état, l'objectif, le plan, et comment on saura que c'est fini. La première modification vient après l'accord. Pour une tâche à plusieurs fichiers ou à l'approche incertaine, proposer le mode plan.

Sans objectif, la réponse se donne tout de suite, sans appeler d'outil, sauf si le projet ajoute des étapes.

## Quand il n'y a pas encore de `project-state/`

Le dire en une phrase : ce dossier est la mémoire du projet, et `/session:end-session` le créera à la première clôture. Continuer à l'étape 2.

## Ce que le projet ajoute

Si `CLAUDE.md` ou `AGENTS.md` contient une section « À l'ouverture d'une session », ses étapes se font avant de demander l'objectif, groupées dans un seul message. Elles l'emportent en cas de contradiction.
