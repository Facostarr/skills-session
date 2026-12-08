# Skills de session pour Claude Code

Deux commandes pour reprendre un projet sans rien réexpliquer.

- **`/session:start-session`** relit où en est le projet et ce qui était prévu, demande l'objectif du jour, puis attend l'accord avant de modifier quoi que ce soit.
- **`/session:end-session`** vérifie le travail, écrit ce que la prochaine session devra savoir, propose un enregistrement dans git et récapitule.

La mémoire du projet tient dans un dossier `project-state/`, en fichiers texte lisibles par tout le monde. `end-session` le crée à la première clôture.

| Fichier | Ce qu'il contient |
|---|---|
| `STATE.md` | ce qui est vrai aujourd'hui |
| `next-tasks.md` | la suite, en commençant par la prochaine session |
| `changelog.md` | le récit des sessions |
| `lessons.md` | les pièges déjà rencontrés |

## Installer

Il faut Claude Code 2.1.292 ou plus récent, et [Git](https://git-scm.com/downloads). Python 3.8 ou plus est conseillé : sans lui, les commandes marchent, mais Claude lit les fichiers lui-même.

Dans un terminal :

```
claude plugin install session --marketplace Facostarr/skills-session
```

Ouvrez ensuite une nouvelle session Claude Code et tapez `/session:start-session`.

## Recevoir les mises à jour

**Automatiquement**, à régler une fois : dans Claude Code lancé dans un terminal, tapez `/plugin`, ouvrez l'onglet **Marketplaces**, choisissez `agence-sauvage` et activez la mise à jour automatique. Les nouvelles versions arrivent ensuite au démarrage.

**À la main**, quand vous voulez :

```
claude plugin marketplace update agence-sauvage
```

```
claude plugin update session@agence-sauvage
```

## Adapter à un projet

Ajoutez à son `CLAUDE.md` ou `AGENTS.md` une section « À l'ouverture d'une session » ou « À la clôture d'une session ». Ses étapes s'ajoutent à celles des skills.

Par défaut, `end-session` demande avant tout enregistrement dans git et n'envoie jamais rien en ligne. Pour qu'elle enregistre sans demander quand la vérification est verte, écrivez-le dans le `CLAUDE.md` du projet.

## Retirer

```
claude plugin uninstall session@agence-sauvage
```

Les dossiers `project-state/` de vos projets restent en place.

## Publier une nouvelle version

Pour qui maintient ce dépôt : augmenter `version` dans `.claude-plugin/plugin.json`, lancer `python -I tests/test_contexte.py` et `claude plugin validate .`, puis commiter et pousser. Sans changement de `version`, personne ne reçoit la mise à jour.

## Licence

MIT. L'Agence Sauvage, [lagencesauvage.com](https://lagencesauvage.com).
