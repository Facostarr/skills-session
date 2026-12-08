---
name: end-session
description: Clôt une session de travail. Vérifie, met à jour l'état, le journal et la suite du projet, note les leçons, propose un enregistrement dans git et récapitule.
disable-model-invocation: true
effort: medium
allowed-tools: Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/contexte.sh" *)
---

# Clôturer une session

Le lecteur de ce que tu écris est une session neuve, qui n'aura que ces fichiers. N'y mettre que ce qui lui sert à reprendre.

Chaque message relit toute la conversation. Grouper donc les appels d'outils de chaque temps dans un seul message.

## Contexte du projet, déjà rassemblé

!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/contexte.sh" cloturer "${CLAUDE_PROJECT_DIR}"`

## 1. Prouver et lire

- **Lancer la vérification du projet** : celle que `CLAUDE.md` ou `AGENTS.md` décrit, sinon celle repérée ci-dessus. Dans son propre appel, avec `timeout: 600000`. Si elle est déjà passée au vert depuis la dernière modification, citer cette sortie au lieu de la relancer. Sans vérification automatique, contrôler à la main ce qui a été touché, et le dire.
- **Lire, dans le même message,** ce que le temps 2 va modifier : l'état, la suite, le journal du côté où va la nouvelle entrée (30 lignes), et les leçons si la session en laisse une. Pour un fichier au-dessus du plafond, seulement les sections touchées.

Un échec se corrige, ou s'écrit comme blocage dans l'état.

## 2. Écrire, puis contrôler

Toutes les écritures dans un message, puis en dernier appel :
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/contexte.sh" controle "${CLAUDE_PROJECT_DIR}"`

Les fichiers vivent dans `project-state/`. Créer ceux qui manquent, sauf `lessons.md` quand il n'y a pas de leçon.

- **L'état, `STATE.md`** : ce qui EST, au présent, avec la date de mise à jour. Remplacer les passages devenus faux, retirer ce qui ne sert plus. Y mettre aussi ce que les fichiers du projet ne disent pas : une décision de la personne, une valeur mesurée, ce qui reste non vérifié. Garder le nom du fichier d'état s'il en existe déjà un autre.
- **Le journal, `changelog.md`** : le récit de la session, daté, en dix lignes au plus, en tête ou en fin selon le bloc de contexte, en tête pour un fichier neuf. Le récit va là seulement.
- **La suite, `next-tasks.md`** : le fait disparaît, le reste est réordonné. La première section est la prochaine session : elle se comprend sans cette conversation, avec le premier geste à faire et les fichiers à ouvrir.
- **Les leçons, `lessons.md`** : seulement un piège qui a coûté du temps et qui reviendra, sous la forme problème, solution, règle. Si une machine peut le détecter, proposer plutôt un contrôle (test ou script).

Aucun mot de passe, aucune clé ni donnée personnelle dans ces fichiers.

Corriger ce que le contrôle marque « À CORRIGER ». Un fichier déjà au-dessus de son plafond se signale au récapitulatif et garde tous ses faits encore vrais : son tri se fait dans une session à part.

## 3. Proposer l'enregistrement

Si le dossier est suivi par git, dire en français courant ce qui a changé et proposer un commit, puis attendre l'accord. Le faire sans demander seulement si la vérification est verte et si `CLAUDE.md` ou `AGENTS.md` l'autorise. Ajouter les fichiers de cette session un par un, en laissant de côté tout fichier de secrets (`.env`, clé) ou de données personnelles, et en le disant.

Envoyer le projet en ligne (`git push`) attend toujours une demande explicite. Si le dossier n'est pas suivi par git, dire en une ligne qu'il n'a pas d'historique.

## 4. Récapituler

La ligne de résultat de la vérification, recopiée telle quelle, puis :

- ✅ fait
- ⭐ prochaine étape
- ⚠️ blocages, plafonds dépassés
- 👁 à relire : oui ou non, et quoi. Oui dès que la session a touché à un envoi, une mise en ligne, de l'argent, des données de personnes ou une suppression.

Quand un accord est attendu pour le commit, le demander en dernière ligne.

## Ce que le projet ajoute

Si `CLAUDE.md` ou `AGENTS.md` contient une section « À la clôture d'une session », ses étapes se rangent dans les mêmes temps. Elles l'emportent en cas de contradiction, sauf pour envoyer le projet en ligne.
