# Revue du 02/12/2026 — la-boucle-methode : terminé

- Branche : https://github.com/anthohunt/la-boucle-methode/tree/revue-0212 (rien n'est fusionné dans `main`)
- CI verte sur le dernier commit de code (`24d081f`, Python 3.10 et 3.13, 12 tests) : https://github.com/anthohunt/la-boucle-methode/actions/runs/46908015771
- Audit complet (38 critiques, avec leurs preuves) : [`docs/audit-0212.md`](audit-0212.md)

Bilan : 19 faites, 4 en partie, 6 à valider par Anthony, 9 non faites.

## Ce qui a changé sur la branche

- **Bug corrigé** : l'étape « Réflexion niveau 2 » attrapait toutes les étiquettes (motif `^`). La règle est isolée dans `classer()` et couverte par un test.
- **Démo du README** :
  - `generer.py` écrit maintenant aussi `etat-passe.json`, si bien que la page ne reste plus bloquée sur « se charge… ».
  - Il a un `--help` et échoue clairement (code 2) quand le dossier d'état manque.
  - Le serveur est lié à `127.0.0.1` et les commandes partent de la racine du dépôt.
- **Vie privée** : les transcriptions Claude Code (`~/.claude/projects`) ne sont plus lues par défaut, seulement si `DASH_TRANSCRIPTS` les désigne.
- **Code** :
  - Encodage UTF-8 explicite sur les 15 `open()` qui ne l'avaient pas.
  - Code mort et variables inutiles retirés (pyflakes ne signale plus rien).
  - En-têtes SPDX ajoutés.
  - Commentaires internes neutralisés (« manager », « nuit invalidée », « les 4 POSTES »).
- **README** :
  - Deux vraies captures de la page, générées à partir des données d'exemple synthétiques.
  - Nouvelles sections : « Why », tableau des trois dépôts, schéma Mermaid du cycle, tableau des skills en anglais, « Status and limits », section Tests.
  - Badges CI et licences ajoutés, phrase périmée sur le moteur retirée, règle du palier alignée sur le moteur.
- **Skills** :
  - Vraies listes Markdown à la place des « • ».
  - Numérotation de l'exemple de `iterative-prompt-tuning` corrigée.
  - Formule commerciale retirée de `autoresearch-verifier`.
- **Données d'exemple** : un seul format de date, et un test vérifie que la copie commitée est identique à la sortie du générateur.
- **Ajouts** : tests (`tests/`), workflow `.github/workflows/tests.yml`, `CITATION.cff`.

## Critiques de l'audit, une par une

| # | Critique | État |
|---|---|---|
| C1 | `.claude/settings.json` publié (`bypassPermissions`, identité git imposée) | **à valider par Anthony** : le fichier n'existe que sur `revue-0212` (commit de réglages de session `1880ac2`) ; je ne l'ai pas retiré pour ne pas casser l'orchestration. **Ne pas le fusionner dans `main`** (voir les gestes). |
| C2 | README sans visuel | **fait** : 2 vraies captures de la page générée (`docs/img/`). Les affiches de la vidéo sur ingevision.cloud viennent d'une animation explicative, pas de l'outil : elles ne sont pas intégrées, seul un lien mène à la page projet. |
| C3 | Aucun résultat chiffré réel, promesse du site | **à valider par Anthony** : le README dit désormais clairement qu'il ne publie aucun résultat. Un cas réel anonymisé, ou une promesse du site revue, reste à décider. |
| C4 | Dashboard « prêt » mais incompatible avec le moteur | **fait en partie** : formulation corrigée et limite affichée dans « Status and limits ». **Adaptateur non écrit** (format réel du moteur à confirmer). |
| C5 | Démo bloquée sur « se charge… » | **fait** (`generer.py` écrit `etat-passe.json`, avec un test) |
| C6 | Serveur de démo exposé sur 0.0.0.0 | **fait** (`--bind 127.0.0.1` dans le README et dans `SKILL.md`) |
| C7 | Motif `^` qui avale toutes les étiquettes | **fait** (correction et test) |
| C8 | Ni tests ni CI sur `main` | **à valider par Anthony** : tests et CI sont verts sur `revue-0212`. Il reste à fusionner. |
| C9 | « engine may not be public yet » | **fait** |
| C10 | Tout est en français sauf le README | **fait en partie** : tableau des skills en anglais, mention de la langue. Les textes des skills restent en français. |
| C11 | Cinq noms différents | **à valider par Anthony** : le titre du README est unifié en « La boucle ». La description GitHub et le site restent à aligner (proposition plus bas). |
| C12 | `la-boucle-module` absent du README | **fait** |
| C13 | Pas de « pourquoi », paragraphe de jargon | **fait** (section « Why », schéma, liste à puces) |
| C14 | Blocs du README à enchaîner en vain | **fait** (« From the root of this repository ») |
| C15 | Données d'exemple : échec et sur-adaptation visibles | **non fait** : je n'invente pas d'autres chiffres. La légende des captures dit « not a real result ». À décider : régénérer des données plus parlantes. |
| C16 | « Passe 4 en cours » contre « Pas encore lancée » | **non fait** : sans transcriptions, la frise de la passe en cours est vide par conception. C'est documenté dans « Status and limits ». |
| C17 | `generer.py` sans CLI, réussite silencieuse | **fait** (`main()`, `--help`, erreur sur dossier absent). `etat-passe.py` n'est pas renommé, pour ne pas casser les cron existants. |
| C18 | 46 `except Exception` | **non fait** : refonte risquée sans jeu de données réel du moteur. Seul `generer.py` attrape des exceptions précises. |
| C19 | Lignes très longues, noms courts, code mort | **fait en partie** : code mort supprimé, pyflakes propre. Le découpage de `main()` (360 lignes) n'est pas fait. |
| C20 | `open()` sans encodage | **fait** |
| C21 | Traces d'un projet privé | **fait** : commentaires neutralisés ; fichiers facultatifs `donnees/COURANT.txt` et `ref/…lot01.jsonl` documentés dans `LISEZMOI.md`. |
| C22 | `~/.claude/projects` parcouru par défaut | **fait** (lecture seulement à la demande) |
| C23 | Listes « • » mal rendues | **fait** (7 fichiers) |
| C24 | Règles du README différentes du moteur | **fait** (palier fixe par défaut / `relatif` +20 ; « second confirming run ») |
| C25 | Pas de manifeste de plugin Claude Code | **non fait** : format du manifeste à vérifier avant de le publier. À proposer dans une prochaine revue. |
| C26 | Pas de badges, CITATION, exemples | **fait en partie** : badges CI et licences, `CITATION.cff`. Ni `CONTRIBUTING.md` ni `examples/`. |
| C27 | Ni release ni tag | **à valider par Anthony** (geste plus bas) |
| C28 | Historique pauvre et hétérogène | **non fait** : on ne réécrit pas l'historique de `main`. Les nouveaux commits sont atomiques et en anglais. |
| C29 | Licence CC BY invisible, pas de SPDX | **fait** (en-têtes SPDX, badges des deux licences) |
| C30 | Topics et description incomplets | **à valider par Anthony** (proposition plus bas) |
| C31 | Rustine d'accents par regex, commentaires sans accents | **non fait** : il faudrait que le moteur écrive en UTF-8 accentué. |
| C32 | Exemple de `iterative-prompt-tuning` incohérent | **fait** |
| C33 | « billable expertise » | **fait** |
| C34 | `/tmp/demo` et port codés en dur | **fait** (`mktemp -d`). Le port 8000 reste un exemple. |
| C35 | Deux formats de date, doublon données/générateur | **fait** (format unique et test de concordance) |
| C36 | Ligne `la-boucle-methode` dans un `.gitignore` | **non fait (constat non reproduit)** : ni `main` ni `revue-0212` ne contiennent cette ligne. |
| C37 | Nommage des skills incohérent | **non fait** : renommer casserait les installations existantes. À décider avec C11. |
| C38 | Deux cron nécessaires, pas de mode surveillance | **non fait** : `generer.py` suffit maintenant pour une page à jour. Le mode `--watch` n'est pas fait. |

## Réglages GitHub proposés (non appliqués)

- **Description** : `La boucle method as six Claude Code skills, plus a dashboard to follow a run: improve a small local model's harness, proven on a sealed exam.`
- **Topics** : `claude-code`, `claude-code-skills`, `agent-skills`, `small-language-models`, `prompt-optimization`, `llm-evaluation`, `autoresearch`, `python` (retirer `method`, trop vague)
- **Site** : `https://ingevision.cloud/?lang=en&p=boucle`

## Gestes à valider par Anthony

1. **Fusionner `revue-0212` dans `main` sans `.claude/settings.json`** :
   ```bash
   git checkout main && git merge --no-ff revue-0212
   git rm --cached .claude/settings.json
   echo ".claude/settings.json" >> .gitignore
   git commit -am "Keep session settings out of the repository"
   ```
   À trancher : garder ou non `docs/audit-0212.md` et ce fichier dans `main`. Ensuite, supprimer la branche `revue-0212` sur GitHub.
2. **Appliquer description, topics et site** : GitHub › Settings › About.
3. **Créer le tag `v0.1.0` et sa release**, après la fusion. Notes de release : « first public version; works with la-boucle-engine 0.1.0 ».
4. **Site ingevision.cloud** : revoir la phrase « outperform the world's best AI models on your specific needs », ou l'appuyer sur un cas réel publié. Aligner le nom du projet sur « La boucle » (C11).
5. **Décider pour les données d'exemple (C15)** : garder l'exemple actuel, avec un échec visible et un écart entraînement/examen, ou le remplacer par un exemple qui atteint la cible.
