# SPDX-License-Identifier: Apache-2.0
"""generer.py - écrit le tableau de bord de la boucle (index.html + etat-passe.json) dans DASH_DIR.

Toute l'histoire (départ, passes, essais, meilleure version, cible) vient de journal.py, qui ne lit que les
fichiers PERSISTANTS de la boucle (dossier DASH_MOTEUR). tpl.html est autonome (CSS et JavaScript dedans) ;
ce script y injecte les données et écrit index.html, puis lance etat-passe.py une fois pour écrire
etat-passe.json, que la page relit toutes les 30 s (en production, etat-passe.py tourne chaque minute).

Réglages : variables d'environnement DASH_MOTEUR, DASH_DIR, DASH_CONFIG, DASH_TRANSCRIPTS (voir reglages.py
et LISEZMOI.md).
"""
import argparse
import glob
import importlib.util
import json
import pathlib
import sys

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D))


def _obj_vitesse(reglages):
    """objectif de vitesse (secondes par cas) lu dans le fichier de chantier, s'il en déclare un."""
    for p in sorted(glob.glob(reglages.MOTEUR + "chantier-*.json")):
        try:
            o = (json.loads(pathlib.Path(p).read_text(encoding="utf-8")).get("objectif") or {}).get("temps_par_cas_s")
        except (OSError, ValueError):
            o = None
        if o:
            return o
    return {}


def _etat_passe():
    """charge etat-passe.py (nom à tiret, donc par importlib) : source unique des étapes affichées."""
    spec = importlib.util.spec_from_file_location("etat_passe", D / "etat-passe.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv=None):
    argparse.ArgumentParser(
        description="Write the La boucle dashboard (index.html and etat-passe.json) into DASH_DIR.",
        epilog="Settings come from environment variables: DASH_MOTEUR (loop state folder, default ./etat-boucle/), "
               "DASH_DIR (dashboard folder, default ./tableau/), DASH_CONFIG, DASH_TRANSCRIPTS. See LISEZMOI.md.",
    ).parse_args(argv)
    import reglages
    if not pathlib.Path(reglages.MOTEUR).is_dir():
        print("erreur : dossier d'état introuvable : %s (réglez DASH_MOTEUR)" % reglages.MOTEUR, file=sys.stderr)
        return 2
    import journal
    import noms_postes
    ep = _etat_passe()
    histoire = journal.histoire()
    data = {"histoire": histoire, "cats": journal.CATS, "progres_min": journal.PROGRES,
            "obj_vitesse": _obj_vitesse(reglages), "config": reglages.CFG,
            # titres et rôles des étapes : seule source = ETAPES d'etat-passe.py, pour que la page range aussi
            # les passes précédentes étape par étape dès le premier affichage
            "etapes": [{"id": k, "niveau": nv, "titre": ti, "desc": de} for k, nv, ti, de, _ in ep.ETAPES]}
    tpl = (D / "tpl.html").read_text(encoding="utf-8")
    sortie = pathlib.Path(reglages.DIR)
    sortie.mkdir(parents=True, exist_ok=True)
    page = tpl.replace("/*DATA*/", "var DATA=" + noms_postes.renommer(json.dumps(data, ensure_ascii=False)) + ";")
    (sortie / "index.html").write_text(page, encoding="utf-8")
    ep.main()
    print("passes:", len(histoire.get("passes") or []), "champion:", (histoire.get("champion") or {}).get("titre"))
    print("écrit :", sortie / "index.html", "et", sortie / "etat-passe.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
