#!/usr/bin/env bash
# Lance session-contexte.py avec le Python du poste, quel que soit son nom (python3, python ou py).
# Répond toujours par le code 0 : une commande injectée qui échoue ferait avorter la skill.
# Sous Windows, « python » peut être un raccourci vers le Microsoft Store : on l'essaie avant de s'en servir.
ici="$(dirname "$(printf '%s' "$0" | tr '\134' '/')")"   # \134 : barre oblique inverse des chemins Windows
for p in python3 python py; do
  if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 8))' >/dev/null 2>&1; then
    "$p" -I "$ici/session-contexte.py" "$@" && exit 0
    break
  fi
done
echo "(Contexte non rassemblé, Python 3.8 ou plus est absent ou en panne : lire project-state/ et git directement.)"
exit 0
