"""Rassemble en une fois ce que les skills start-session et end-session doivent savoir d'un projet.

Usage : python -I session-contexte.py demarrer|cloturer|controle [dossier du projet]

Lecture seule, sans réseau. Toute panne donne une ligne d'explication et le code 0 : une commande injectée
qui échoue ferait avorter la skill entière. N'ouvre que les fichiers de project-state/ ; les fichiers
modifiés ou non suivis sont nommés, jamais lus.
"""
import json, os, re, subprocess, sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PLAFONDS = {"etat": 12_000, "backlog": 12_000}   # octets : au-delà, la reprise ne montre qu'un extrait
EXTRAIT_ETAT, EXTRAIT_BACKLOG, OUVERTES = 6_000, 4_000, 2_000     # caractères montrés quand le fichier dépasse


def lance(cmd, cwd, delai=15):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=delai)
        return r.returncode, r.stdout.decode("utf-8", "replace").rstrip()
    except Exception as e:
        return 1, f"({type(e).__name__})"


def lire(p):
    return p.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")


def plafonne(lignes, n):
    return lignes[:n] + ([f"… et {len(lignes) - n} autre(s)"] if len(lignes) > n else [])


def fichier_etat(ps):
    """Le plus récent des trois noms : STATE.md peut n'être qu'un renvoi."""
    c = [ps / n for n in ("STATE.md", "etat.md", "status.md") if (ps / n).is_file()]
    return max(c, key=lambda p: p.stat().st_mtime) if c else None


def titres(texte, depuis=1):
    return [f"  l.{i} {l.strip()}" for i, l in enumerate(texte.split("\n"), 1) if i >= depuis and re.match(r"#{1,3} ", l)]


def extrait(texte, limite):
    """Le début du texte, coupé à un titre si possible, et le numéro de la première ligne non montrée."""
    if len(texte) <= limite:
        return texte, None
    coupe = texte[:limite]
    t = coupe.rfind("\n## ")
    coupe = coupe[:t] if t > limite // 2 else coupe[:max(coupe.rfind("\n"), limite // 2)]
    return coupe, coupe.count("\n") + 2


def montre(p, texte, limite):
    debut, suite = extrait(texte, limite)
    print(debut.strip())
    if suite:
        print(f"\n[extrait : la suite commence ligne {suite}. Titres restants de {p.name} :]")
        print("\n".join(plafonne(titres(texte, suite), 30)) or "  (aucun titre)")


def ouvertes(p, texte, depuis):
    """Les sections qui disent ce qui bloque ou attend, quand l'extrait s'arrête avant elles."""
    lignes, n = texte.split("\n"), 0
    for i, l in enumerate(lignes, 1):
        if i < (depuis or 1) or not re.match(r"#{2,3} .*(blocage|bloqué|en attente|en cours|à vérifier|points? ouverts?)", l, re.I):
            continue
        niveau = len(l) - len(l.lstrip("#"))
        fin = next((j for j in range(i, len(lignes)) if re.match(r"#{1,%d} " % niveau, lignes[j])), len(lignes))
        bloc = "\n".join(lignes[i - 1:fin]).strip()
        print(f"\n[{p.name}, l.{i}]\n{bloc[:OUVERTES]}" + (" […]" if len(bloc) > OUVERTES else ""))
        n += 1
        if n == 2:
            return


def git(racine, complet):
    code, st = lance(["git", "status", "--short", "--branch"], racine)
    print("\n## Git")
    if code:
        print("(pas un dépôt git)")
        return
    lignes = st.split("\n")
    print("\n".join(lignes[:1] + (plafonne(lignes[1:], 40 if complet else 20) or ["(arbre propre)"])))
    if complet:
        d = lance(["git", "diff", "--stat", "HEAD"], racine)[1].split("\n")
        if d != [""]:
            print("Écart avec le dernier commit :\n" + "\n".join(plafonne(d, 25)))
    print("Derniers commits :\n" + lance(["git", "log", "-5" if complet else "-3", "--format=  %h %ad %s", "--date=short"], racine)[1])


def verifications(racine):
    out = []
    pj = racine / "package.json"
    if pj.is_file():
        try:
            s = json.loads(lire(pj)).get("scripts", {})
            out += [f"npm run {k}" for k in ("verify", "check", "test") if k in s][:2]
        except ValueError:
            pass
    out += [f"pwsh -File scripts/{n}" for n in ("verify.ps1", "check-project.ps1") if (racine / "scripts" / n).is_file()]
    out += ["bash scripts/check-agents.sh"] if (racine / "scripts" / "check-agents.sh").is_file() else []
    if (racine / "tests").is_dir() and (racine / "pyproject.toml").is_file():
        out.append("uv run pytest" if (racine / "uv.lock").is_file() else "python -m pytest")
    return out


def tailles(racine, ps):
    """Taille de chaque fichier de session, plafond, et taille au dernier commit."""
    e = fichier_etat(ps)
    for role, p in (("etat", e), ("backlog", ps / "next-tasks.md"), ("recit", ps / "changelog.md"), ("lecons", ps / "lessons.md")):
        if p is None or not p.is_file():
            yield role, None, 0, None, None
            continue
        rel = p.relative_to(racine).as_posix()
        code, v = lance(["git", "cat-file", "-s", f"HEAD:./{rel}"], racine)
        yield role, p, len(lire(p).encode("utf-8")), PLAFONDS.get(role), int(v) if code == 0 and v.isdigit() else None


def ko(n):
    return f"{n / 1000:.1f} Ko".replace(".", ",")


def demarrer(racine, ps):
    git(racine, False)
    e = fichier_etat(ps)
    if e:
        t = lire(e)
        print(f"\n## État : project-state/{e.name}, {ko(len(t.encode('utf-8')))}, écrit le {datetime.fromtimestamp(e.stat().st_mtime):%Y-%m-%d %H:%M}\n")
        gros = len(t.encode("utf-8")) > PLAFONDS["etat"]
        montre(e, t, EXTRAIT_ETAT if gros else PLAFONDS["etat"])
        if gros:
            ouvertes(e, t, extrait(t, EXTRAIT_ETAT)[1])
    else:
        print("\n## État\n(ni STATE.md, ni etat.md, ni status.md dans project-state/)")
    b = ps / "next-tasks.md"
    print("\n## Haut du backlog : project-state/next-tasks.md\n")
    if b.is_file():
        t = lire(b)
        # des sections entières depuis le haut, la première toujours : la suite du jour est souvent dans la deuxième
        s = [m.start() for m in re.finditer(r"^## ", t, re.M)] + [len(t)]
        fin = max([x for x in s[1:] if x <= EXTRAIT_BACKLOG] or [s[1] if len(s) > 1 else len(t)])
        montre(b, t[:fin], EXTRAIT_BACKLOG)
        reste = [x for x in titres(t, t[:fin].count("\n") + 1) if re.search(r"l\.\d+ ## ", x)]
        if reste:
            print("\n[autres sections, en réserve :]\n" + "\n".join(plafonne(reste, 12)))
    else:
        print("(absent)")


def ordre(p):
    """Où va la prochaine entrée d'un journal : la plupart sont récents en tête, quelques-uns chronologiques."""
    d = re.findall(r"^#{2,3} .*?(20[0-9]{2}-[0-9]{2}-[0-9]{2})", lire(p), re.M)
    if len(d) < 2 or d[0] == d[-1]:
        return "ordre non repéré"
    return "nouvelle entrée en tête" if d[0] > d[-1] else "nouvelle entrée EN FIN (journal chronologique)"


def cloturer(racine, ps):
    git(racine, True)
    v = verifications(racine)
    print("\n## Vérification repérée\n" + ("\n".join(v) if v else "(aucune repérée : voir AGENTS.md ou CLAUDE.md)"))
    print("\n## Fichiers de session")
    for role, p, n, plaf, avant in tailles(racine, ps):
        if p is None:
            print(f"- {role} : absent")
        else:
            print(f"- {role} : {p.relative_to(racine).as_posix()}, {ko(n)}" + (f", plafond {ko(plaf)}" + (" DÉPASSÉ" if n > plaf else "") if plaf else "") + (f", {ordre(p)}" if role in ("recit", "lecons") else ""))


def controle(racine, ps):
    """Ce que la consigne n'obtient pas toujours : fichiers écrits dans la demi-heure, tailles tenues."""
    pb = []
    for role, p, n, plaf, avant in tailles(racine, ps):
        if p is None:
            continue
        ecart = f" (au dernier commit : {ko(avant)})" if avant is not None else ""
        if plaf and n > plaf and avant is not None and avant <= plaf:
            pb.append(f"{p.name} vient de franchir son plafond : {ko(n)} pour {ko(plaf)}{ecart}. Y chercher du récit à déplacer dans le changelog")
        elif plaf and n > plaf:   # déjà trop gros : exiger une coupe ici ferait perdre des faits au hasard
            print(f"à signaler au récapitulatif : {p.name} fait {ko(n)}{ecart}, plafond {ko(plaf)}, à trier dans une session à part")
        ancien = (datetime.now() - datetime.fromtimestamp(p.stat().st_mtime)).total_seconds() > 1800
        if role == "recit" and ancien:
            pb.append(f"{p.name} n'a pas été écrit pendant cette clôture")
        elif role == "etat" and ancien:
            print(f"à vérifier : {p.name} n'a pas changé, ce qui est juste seulement si rien de ce qu'il décrit n'a bougé")
    print("\n".join("À CORRIGER : " + x for x in pb) if pb else "contrôle : rien à corriger")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    racine = Path(sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else os.getcwd()).resolve()
    ps = racine / "project-state"
    if mode == "controle":
        return controle(racine, ps)
    print(f"Projet : {racine}\nMaintenant : {datetime.now():%Y-%m-%d %H:%M}")
    if not ps.is_dir():
        print("(pas encore de project-state/ dans ce projet)")
    {"demarrer": demarrer, "cloturer": cloturer}[mode](racine, ps)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"(session-contexte.py en panne : {type(e).__name__} : {e}. Lire project-state/ à la main.)")
    sys.exit(0)
