# Artificial human

Concept d'architecture pour une simulation d'« humain artificiel » : boucles de
survie, de cognition et de mémoire, autour d'un objectif racine « SURVIVE /
PERSIST ». Ce repo est d'abord un **document de conception** ; un squelette
exécutable et testé de la boucle de survie est fourni dans `simulation.py`
(voir [Squelette exécutable](#squelette-ex%C3%A9cutable-poc) plus bas).

```mermaid
flowchart TB
  %% GitHub renders this Mermaid as-is.

  %% ===== ENVIRONMENT =====
  ENV["Environment (world)<br/>constraints: scarcity, latency, adversaries, failures"]
  RNG["Real randomness<br/>noise, drift, outages, external events"]

  %% ===== INTERFACES =====
  subgraph IO["World interfaces"]
    SENS["Sensors / Observability<br/>logs, APIs, network, optional vision/audio"]
    ACT["Actuators<br/>API calls, commands, transactions, deployments, messages"]
  end

  %% ===== SURVIVAL LOOP =====
  subgraph SURV["Survival layer (short loop)"]
    VITAL["Vital variables<br/>uptime, budget/energy, memory integrity, access, reputation"]
    RISK["Risk estimation<br/>threats, corruption, loss-of-control, loss-of-access"]
    PROT["Homeostasis / Self-protection<br/>isolation, rate-limit, redundancy, rollback, crypto"]
  end

  %% ===== COGNITION =====
  subgraph COG["Linguistic cognition (mid loop)"]
    LLM["LLM (generator)<br/>language-based reasoning + synthesis"]
    PLAN["Planner / Decision<br/>constraints, policies, search"]
    CHECK["Critique / Verification<br/>tests, consistency, adversarial checks"]
    SELF["Self-model<br/>capabilities, limits, current state"]
  end

  %% ===== MEMORY / LEARNING =====
  subgraph MEM["Memory & learning (long loop)"]
    WM["Working memory<br/>current context"]
    LTM["Long-term memory<br/>episodic + semantic"]
    KB["Knowledge / Tools<br/>docs, code, procedures"]
    LEARN["Learning / Updates<br/>reward, rules, distillation, fine-tune"]
    HYGIENE["Memory hygiene<br/>consolidate, compress, forget, anti-corruption"]
  end

  %% ===== SYSTEM =====
  subgraph SYS["System & resources"]
    EXEC["Runtime / Orchestrator<br/>scheduling, sandbox, process control"]
    RES["Resource manager<br/>CPU/GPU, storage, keys, quotas, budget"]
    AUD["Audit / Trace<br/>logs, proofs, attestation"]
  end

  %% ===== GOALS =====
  subgraph GOAL["Goals"]
    G0["Root goal: SURVIVE / PERSIST"]
    G1["Derived goals<br/>stability, autonomy, resource access, trust"]
    U["Utility / Reward function<br/>dynamic weights"]
  end

  %% ===== FLOWS =====
  RNG --> ENV
  RNG --> SENS
  ENV --> SENS
  ACT --> ENV

  SENS --> WM
  WM --> LLM
  LLM --> PLAN
  PLAN --> CHECK
  CHECK --> PLAN
  PLAN --> ACT

  %% survival loop wiring
  SENS --> VITAL
  WM --> VITAL
  RES --> VITAL
  VITAL --> RISK
  RISK --> PROT
  PROT --> PLAN
  PROT --> EXEC
  PROT --> RES

  %% goals wiring
  G0 --> U
  G1 --> U
  U --> PLAN
  U --> RISK
  SELF --> U

  %% memory wiring
  WM <--> LTM
  LTM <--> KB
  PLAN --> LTM
  CHECK --> LTM
  AUD --> LTM
  LTM --> LEARN
  LEARN --> KB
  LEARN --> LLM
  LTM --> HYGIENE
  HYGIENE --> LTM

  %% system wiring
  EXEC <--> LLM
  EXEC <--> PLAN
  RES <--> EXEC
  LLM --> AUD
  PLAN --> AUD
  ACT --> AUD

  %% self-model wiring
  VITAL --> SELF
  LTM --> SELF
  SELF --> PLAN
```

### Lecture rapide

* **Boucle courte (survie)** : mesure l’état vital → estime le risque → applique des protections → influence immédiatement la planification et l’exécution.
* **Boucle moyenne (cognition linguistique)** : le LLM + planificateur + critique produisent des décisions et des actions.
* **Boucle longue (mémoire / apprentissage)** : consolidation/oubli, mise à jour des connaissances et ajustement des politiques.
* **Aléatoire réel** : injecte des bifurcations (pannes, bruit, surprises) rendant l’histoire de l’agent **non rejouable** et donc “singulière”.

---

## Variante “architecture déployée” (microservices)

```mermaid
flowchart LR
  %% ===== CLIENTS / MONDE =====
  subgraph WORLD["Monde / Clients"]
    USERS["Utilisateurs / Services externes"]
    ENV["Environnement (monde)"]
  end

  %% ===== EDGE =====
  subgraph EDGE["Edge / Gateway"]
    API["API Gateway<br/>auth, rate-limit, routing"]
    OBS["Observabilité<br/>logs, traces, métriques"]
  end

  %% ===== CORE SERVICES =====
  subgraph CORE["Services cœur"]
    RUNTIME["Runtime / Orchestrator"]
    POLICY["Policy / Safety"]
    PLANNER["Planner / Decision"]
    LLM["LLM / Génération"]
    TOOL["Tool Router"]
    MEM["Mémoire (WM/LTM/KB)"]
    AUDIT["Audit / Attestation"]
  end

  %% ===== DATA =====
  subgraph DATA["Données / Stockage"]
    VECTOR["Vector store"]
    OBJ["Object store"]
    DB["DB transactions"]
  end

  %% ===== FLOWS =====
  USERS --> API --> RUNTIME
  ENV --> API
  RUNTIME --> POLICY --> PLANNER --> LLM --> TOOL
  TOOL --> RUNTIME
  RUNTIME <--> MEM
  MEM --> VECTOR
  MEM --> OBJ
  RUNTIME --> DB
  RUNTIME --> AUDIT --> OBJ
  API --> OBS
  RUNTIME --> OBS
```

### Notes

* **API Gateway** assure l’authentification, la limitation de débit et l’acheminement vers le runtime.
* **Policy/Safety** impose les contraintes (budgets, outils autorisés, risques).
* **Tool Router** orchestre les appels externes (APIs, jobs, actions).
* **Mémoire** agrège WM/LTM/KB et s’appuie sur des stockages spécialisés.
* **Audit** conserve les décisions et preuves pour l’analyse et la conformité.

---

## Variante “formelle” (esquisse MDP/POMDP)

* **États** : \(s_t = (v_t, m_t, r_t)\) avec variables vitales, mémoire, risque.
* **Observations** : \(o_t\) issues des capteurs, logs, métriques.
* **Actions** : \(a_t\) (outils, messages, déploiements, contrôles).
* **Transition** : \(P(s_{t+1} \mid s_t, a_t)\) injecte l’aléa réel.
* **Récompense** : \(R(s_t, a_t)\) pondère survie, stabilité, coût, confiance.
* **Contraintes** : sûreté hard (non-violation) + budgets (soft).

---

## Squelette exécutable (POC)

`simulation.py` implémente la boucle courte décrite ci-dessus — état vital →
estimation du risque → protection homéostatique → action — de façon
déterministe (seedée) et sans dépendance externe. Le planificateur (stub
règle-based, pas un LLM) et la mémoire (stub épisodique) sont volontairement
minimalistes : le but est de donner un runtime testable sur lequel itérer,
pas une simulation complète.

Le risque est calculé avant protection à partir de la variable la plus basse,
budget compris. À 0,25 ou moins, le planificateur choisit `conservative`.
Chaque restauration coûte 0,05 et cible en priorité la variable la plus
dégradée. Le budget ne se régénère pas. Sous 0,05, les restaurations cessent.
La décision du planificateur est enregistrée sans effet sur le monde simulé.

```bash
python3 simulation.py                              # démo déterministe (JSON)
python3 -m unittest discover -s tests -t . -v      # tests
```

La CI (`.github/workflows/ci.yml`) exécute ces tests et valide que les
diagrammes Mermaid du README et de `index.html` parsent toujours avec la
version épinglée (mermaid 10.9.8).

## Interface web de test

Une interface statique est disponible pour visualiser les diagrammes Mermaid dans le navigateur.

```bash
python -m http.server 8000
```

Ensuite ouvrir <http://localhost:8000/index.html>.
