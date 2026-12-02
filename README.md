# La boucle: the method, as Claude Code skills

[![tests](https://github.com/anthohunt/la-boucle-methode/actions/workflows/tests.yml/badge.svg)](https://github.com/anthohunt/la-boucle-methode/actions/workflows/tests.yml)
![code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue)
![skills and docs: CC BY 4.0](https://img.shields.io/badge/skills%20%26%20docs-CC%20BY%204.0-lightgrey)

**La boucle** ("the loop") turns one business task into an agent that runs on a **small local model**, with a quality that is *measured* on cases the agent never sees. A large model acts as the researcher: it changes the *harness* around the small model (prompt, helper code, steps, model choice). It never grades its own work: a deterministic judge does, on a sealed exam.

This repository holds the method as **six Claude Code skills** and a **dashboard** that follows a run. The skill texts are in French; this README and each skill's description are in English.

![Dashboard of a run, on the synthetic example data shipped in this repository](docs/img/dashboard-overview.png)

*The dashboard, rendered by `generer.py` from the synthetic example data in this repository (a fictional library; not a real result).*

## Why

Small local models are cheap, private and fast, but their quality on a precise task is hard to trust. Tuning a prompt by hand on a few examples tends to overfit them. La boucle makes every change pass through the same gate: improve on a visible training set, then prove the gain on a sealed exam, compared pair by pair with the current best version.

## The La boucle repositories

| Repository | What it is |
|---|---|
| [`la-boucle-engine`](https://github.com/anthohunt/la-boucle-engine) | The engine that runs the loop (Python, standard library only, with its own tests and examples). |
| **`la-boucle-methode`** (this one) | The method as Claude Code skills, and a dashboard to follow a run. |
| [`la-boucle-module`](https://github.com/anthohunt/la-boucle-module) | A Claude Code mod that guides a user through the method, with a demo video on a real case. |

Project page and explainer video: [ingevision.cloud](https://ingevision.cloud/?lang=en&p=boucle).

## How the loop works

```mermaid
flowchart LR
    V[Verifier: objective metrics] --> G[Golden: frozen reference]
    G --> T[Level 1: tree of trials<br/>on the training set]
    T -- a branch reaches the threshold --> E[Level 2: sealed exam<br/>paired with the best version]
    E -- at least +5 points --> B[New best version]
    E -- two failures in a row --> P[Pause: a human reviews the method]
    B --> T
```

1. **Verifier** (`autoresearch-verifier`): define "good" with objective metrics (exact match, absolute error, F1 of lists, a final-task score), never text similarity. Three sets of cases: a visible **training** set, a sealed **exam**, a **verification** lot never used to choose anything.
2. **Golden** (`autoresearch-golden`): build the frozen reference with a large model at maximum quality, check a sample by hand, fingerprint it.
3. **Loop** (`autoresearch-loop`):
   - Level 1 grows a **tree of trials** on the training set. A trial that scores below its parent is pruned; one that rises gets a child, written by an agent that reads its mistakes.
   - Code, not an agent, decides when a branch reaches the **threshold**: best training score + 20 points in the method. (The engine's default is fixed steps of 20, 40, …, 100; `+20` is its `relatif` mode.)
   - Level 2 runs the **exam**, paired with the best version, and requires **at least +5 points**, then a second confirming run and the verification lot.
   - **Two exam failures in a row** stop the loop and put the method itself under review.
   - Each trial belongs to an **idea family**: three fruitless trials in a row close a family; two passes without exam progress force a change of direction.
4. **Speed and cost** come last, only above the quality floor, and every speed number states how it was measured.
5. **Dashboard** (`dashboard-boucle`): one page to follow passes, tree, best version and per-category scores.

Hard rules: the researcher never reads the exam and the exam is never shortened (run it in parallel instead); no trial runs outside the judge; a measurement without a recognised bench counts as a failure; anything written for humans states the result first.

## The skills

| Skill | Role |
|---|---|
| `autoresearch-pipeline` | Overview: the order of the steps and when to use each skill. |
| `autoresearch-verifier` | Define the metrics and score an output against the frozen reference. |
| `autoresearch-golden` | Build, check by hand and fingerprint the reference answers. |
| `autoresearch-loop` | Run the two-level loop: tree of trials, threshold, sealed exam, pause rules. |
| `dashboard-boucle` | Generate and serve the dashboard of a run. |
| `iterative-prompt-tuning` | A lighter variant: tune one prompt by hand, one change per round, with a journal. |

## Install the skills

```bash
git clone https://github.com/anthohunt/la-boucle-methode
mkdir -p ~/.claude/skills
cp -r la-boucle-methode/skills/* ~/.claude/skills/
```

Each skill is a folder with a `SKILL.md` (front-matter `name` and `description`). Claude Code loads them at startup; ask for "the auto-research loop" or call a skill by name. To install for one project only, copy into `<project>/.claude/skills/` instead.

The loop itself runs with the [engine](https://github.com/anthohunt/la-boucle-engine) (Python ≥ 3.10, standard library only); see its README for installation. The engine also writes a simple static dashboard of its own (`python3 -m boucle tableau`).

## Try the dashboard (no model, no key)

From the root of this repository:

```bash
DEMO=$(mktemp -d)
python3 skills/dashboard-boucle/donnees-exemple/generer-donnees.py "$DEMO"   # synthetic data: a fictional library
DASH_MOTEUR="$DEMO/etat-boucle" DASH_DIR="$DEMO/tableau" python3 skills/dashboard-boucle/modele/generer.py
python3 -m http.server --bind 127.0.0.1 -d "$DEMO/tableau" 8000              # then open http://127.0.0.1:8000/
```

![Progress per pass and per category, on the synthetic example data](docs/img/dashboard-progress.png)

The page has **no authentication**: keep it on localhost, a private network or behind an authenticated proxy. Settings are listed in [`skills/dashboard-boucle/modele/LISEZMOI.md`](skills/dashboard-boucle/modele/LISEZMOI.md) (in French).

## Status and limits

- This repository publishes **no benchmark result**. The figures in the screenshots come from invented example data.
- The dashboard reads its own file format (documented in `LISEZMOI.md`), not the engine's `etat.json` / `journal.jsonl`. **An adapter between the two is not provided yet**; for the engine, use its built-in dashboard.
- The "current pass" timeline is only filled from Claude Code workflow transcripts, and only if `DASH_TRANSCRIPTS` points to them.
- Skill texts, the dashboard interface and code identifiers are in French.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The tests generate the example data, build the page, check the step classification and the skill front-matter. They run on every push (Python 3.10 and 3.13).

## Requirements and third-party software

- Python ≥ 3.10, standard library only (dashboard). The page loads nothing from the network.
- For the loop: the [engine](https://github.com/anthohunt/la-boucle-engine) (Apache 2.0), and for agent researchers [Claude Code](https://code.claude.com/docs/en/overview), a separate Anthropic product under Anthropic's terms, only called, not redistributed.
- Small models you choose are not distributed here (check each model's licence; for example IBM Granite 4.0 models are Apache 2.0 on their Hugging Face cards).
- Inspired by [karpathy/autoresearch](https://github.com/karpathy/autoresearch) (an agent that edits, measures, keeps or discards) and [GEPA](https://github.com/gepa-ai/gepa) (prompt evolution guided by failures). No code from either project is included (autoresearch had no licence file at the time of writing; GEPA is MIT).

## Licences

Code (`skills/dashboard-boucle/modele/`, `generer-donnees.py`, `tests/`): **Apache 2.0** (`LICENSE`, `NOTICE`). Skill texts, documentation and synthetic data: **CC BY 4.0** (`LICENSE-docs`).

---

**Anthony Hunt**, AI engineer · [Project page on ingevision.cloud](https://ingevision.cloud/?lang=en&p=boucle) · [LinkedIn](https://www.linkedin.com/in/anthony-hunt-3948a9196) · [GitHub](https://github.com/anthohunt)
