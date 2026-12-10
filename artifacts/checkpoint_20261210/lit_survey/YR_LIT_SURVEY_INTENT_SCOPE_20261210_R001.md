# Literature Survey: Post-Training-Free Deterministic Control Planes, Structural Scope Locking & External Intent Graphs for LLM Coding Agents

- **Task ID**: `YR-LIT-SURVEY-INTENT-SCOPE-20261210-R001`
- **Date**: 2026-12-10
- **Publication Window**: `2024-01-01` to `2026-12-10`
- **Core Thesis**: `MODEL EDUCATION != ENGINEERING CONTROL`
  - `post_training: false`
  - `llm_as_a_judge_for_safety: false`
  - `worker_state: stateless`
- **Two Research Pillars**:
  1. **Spatial / Structural Scope Locking & Construction-Rule Guardrails**: Physical/deterministic locking of editable boundaries (grid/axis/file/module/AST) + rule-based gates and deterministic code-generation tools to prevent out-of-scope destruction.
  2. **External Intent & Invariant Graph**: Externalized dependency/constraint graph preserving task intent and invariants outside volatile LLM context windows across stateless retries.
- **Included Verified Corpus**: **12 papers** (6 seed baselines verified on arXiv + 6 expanded peer-reviewed / arXiv works from 2024–2026). Pure RLHF/DPO/GRPO alignment papers and prompt-only/LLM-as-a-Judge safety monitors were excluded per protocol.

---

## 1. Comparative Matrix (12 Verified Papers)

| # | Short Name | Identifier | Year | Post-Training Required? | Deterministic Gate Type | Scope Locking Mechanism | External Graph / State Mechanism | Stateless Worker + Hard Scope Lock + External Intent Graph? |
| :-: | :--- | :--- | :-: | :---: | :--- | :--- | :--- | :---: |
| 1 | **Rel(AI)Build** | `arXiv:2606.26924` | 2026 | **No** | Config supply-chain lockfile + phase FSM + path/cmd blocklists | Coarse path/command blocklists; req→file→test trace is cooperative/post-hoc | Phase state machine + hash-chained audit log (no dependency/intent graph) | **Partial** (no hard AST/grid lock; no intent graph) |
| 2 | **Aria** | `arXiv:2607.06341` | 2026 | **No** | Proof-assistant kernel (Coq/Lean) soundness/completeness/termination harness | Lemma-level proof obligation boundary (theorem proving only) | Prover goal state only (no general software intent graph) | **Partial** (theorem proving only; not general coding/CAD) |
| 3 | **Mnemosyne (ATP)** | `arXiv:2607.00269` | 2026 | **No** | Transactional deterministic admission gate over executable constraint set $\mathcal{C}$ | Conflict scope & obligation containment at workflow-action level | Append-only transition log, effective-state projection, active contract records | **Closest on Pillar 2** (lacks spatial/AST/grid edit-boundary locks & deterministic codegen) |
| 4 | **StateMem** | `arXiv:2608.19652` | 2026 | **No** | None (memory/retrieval architecture, not an execution gate) | **None** | State-first supersession & relational dependency graph (LLM-assisted extraction) | **No** (no edit-scope lock; no deterministic execution gate) |
| 5 | **FormalClaw** | `arXiv:2612.00411` | 2026 | **No** (core protocol; optional in-loop refinement/DPO in auxiliary setups) | Multi-tier verifier-checkable contracts (trace, executable checks, SMT, Lean) | Contract-scoped evidence obligations (inter-agent communication) | Contract & evidence handshake state (not a persistent spatial/code dependency graph) | **Partial** (communication contracts, not physical file/AST/grid scope locking) |
| 6 | **Vigil** | `arXiv:2612.08860` | 2026 | **No** (offline neuro-symbolic lift; zero runtime neural inference) | Online symbolic EFSM transition & localization shield | Outgoing-transition allowlist per EFSM GUI state | Offline-constructed Extended Finite-State Machine (EFSM) | **Partial** (mobile GUI domain; relies on offline app exploration, not coding/CAD) |
| 7 | **CaMeL** | `arXiv:2503.18813` | 2025 | **No** | Dual-LLM control/data separation + capability-based Python interpreter | Data-flow capability policies on tool arguments (prevents exfiltration) | Capability-tagged execution trace / variable provenance | **Partial** (security/exfiltration focus; no structural edit scope lock or intent graph) |
| 8 | **AgentSpec** | `arXiv:2503.18666` | 2025 | **No** | Customizable DSL runtime enforcement (`trigger → predicate → enforcement`) | Rule-based action predicates (file/tool/state rules) | External rule/state monitor (no dependency/intent graph) | **Partial** (reactive predicates; lacks graph-based intent & spatial/grid construction rules) |
| 9 | **Progent** | `arXiv:2504.11703` | 2025 | **No** | Programmable JSON least-privilege policy engine intercepting tool calls | Parameter-level tool privilege constraints & fallback actions | Stateless/session privilege policy state (no intent/dependency graph) | **Partial** (tool privilege control; no structural code/spatial scope lock or intent graph) |
| 10 | **Kumiho** | `arXiv:2603.17244` | 2026 | **No** | None (AGM belief-revision memory substrate; uses client-side LLM reranking) | **None** | Versioned Neo4j+Redis property graph with AGM belief revision & URI addressing | **No** (memory substrate only; no deterministic write gate or scope lock) |
| 11 | **GRADE** | `arXiv:2606.22741` | 2026 | **No** | Diagnostic/predictive failure analysis (not a blocking pre-write gate) | **None** | Dual-layer graph separating execution edges and dependency edges | **No** (observability/prediction only; no scope lock or commit-time blocking) |
| 12 | **AutoCodeRover** | `arXiv:2404.05427` | 2024 | **No** | Test-suite / spectrum-based fault localization (SBFL) feedback | AST-guided class/method search (advisory retrieval, not hard write lock) | Repository AST index (read-only code structure, no task-intent graph) | **No** (AST used for search, not deterministic out-of-scope write blocking) |

---

## 2. Detailed Paper-by-Paper Analysis

### Seed Baselines (6/6 Verified)

#### 1. A Deterministic Control Plane for LLM Coding Agents (Rel(AI)Build)
- **authors_and_year**: Padmaraj Madatha (2026)
- **identifier**: `arXiv:2606.26924`
- **url**: https://arxiv.org/abs/2606.26924
- **post_training_required**: `false` (explicitly argues configuration and governance must live in a deterministic, tool-agnostic control plane above the harness rather than weight updates or persuasive prompts)
- **deterministic_gate_type**: Pre-invocation supply-chain install gates (SHA-256 content addressing, HMAC-stamped lockfiles, hash-chained audit logs), tiered path/command blocklists, and a deterministic phase-gated finite state machine.
- **scope_locking_mechanism**: Coarse-grained path and shell command blocklists enforced before LLM invocation; however, requirement → file → test linkages rely on cooperative agent trace updates audited post-hoc rather than hard AST/grid/module write locks.
- **external_graph_or_state_mechanism**: Phase state machine and Jaccard prompt-drift detection over agent configuration files; no externalized dependency/invariant graph tracking multi-retry task state.
- **gap_vs_our_thesis**: Strongest validation of the control-plane framing, but operates primarily on the *agent configuration supply chain* and coarse file/command blocklists. It does not lock fine-grained spatial/structural edit regions (AST/module/grid/axis) nor maintain an externalized intent/invariant graph across stateless retries.

#### 2. Harnessing Code Agents for Automatic Software Verification (Aria)
- **authors_and_year**: Shuangxiang Kan, Shuanglong Kan, Sebastian Ertel (2026)
- **identifier**: `arXiv:2607.06341`
- **url**: https://arxiv.org/abs/2607.06341
- **post_training_required**: `false` (wraps off-the-shelf general code agents such as Claude Code without fine-tuning)
- **deterministic_gate_type**: Interactive theorem prover kernel verification harness (Coq / Lean 4) enforcing soundness (kernel-closed proof), completeness (no admitted/dropped obligations), and termination (blocking divergent tactics).
- **scope_locking_mechanism**: Lemma-level obligation scoping enforced by the prover kernel; prohibits silent obligation dropping or unsound axiom injection.
- **external_graph_or_state_mechanism**: Proof-assistant goal state and module dependency structure inside Coq/Lean (not a general-purpose software/engineering intent graph).
- **gap_vs_our_thesis**: Demonstrates that an off-the-shelf coding agent wrapped in a hard deterministic verification harness achieves 100% coverage on Iris (4,257 lemmas) and Rust stdlib proofs (217 lemmas) without post-training. However, its gate relies on the existence of a formal theorem prover kernel (Coq/Lean) and does not address general software engineering or physical/CAD construction-rule editing where no complete proof kernel exists.

#### 3. Mnemosyne: Agentic Transaction Processing for Validating and Repairing AI-generated Workflows (ATP)
- **authors_and_year**: Edward Y. Chang, Longling Geng (2026)
- **identifier**: `arXiv:2607.00269`
- **url**: https://arxiv.org/abs/2607.00269
- **post_training_required**: `false` (strict authority separation: any LLM/agent output is treated as an untrusted proposal)
- **deterministic_gate_type**: Transactional deterministic admission kernel enforcing an executable constraint set $\mathcal{C}$, serial-equivalent generative admission, evidence-preserving bounded reactive repair, and dependency-safe compensations.
- **scope_locking_mechanism**: Conflict-scope isolation and obligation containment at the workflow transaction/action level (prevents stale or conflicting proposals from committing).
- **external_graph_or_state_mechanism**: Append-only transition logs, effective-state projections, and active contract records persisted outside the LLM context window.
- **gap_vs_our_thesis**: Directly validates our core separation of untrusted proposals from deterministic commit gates and externalized state projections. However, ATP targets abstract multi-step workflows/transactions rather than code/CAD repository editing—it lacks physical spatial/structural scope locks (grid/axis/AST/file-region locks) and deterministic construction-rule code generators.

#### 4. Can Agent Memory Systems Track Evolving State? (StateMem)
- **authors_and_year**: Xinyi Fan, Miri Liu, Ruozhen Yang, Siru Ouyang, Jiawei Han (2026)
- **identifier**: `arXiv:2608.19652`
- **url**: https://arxiv.org/abs/2608.19652
- **post_training_required**: `false`
- **deterministic_gate_type**: None (memory and retrieval architecture evaluated on StateMemBench, not a runtime blocking gate).
- **scope_locking_mechanism**: None (does not restrict file, module, or spatial edit boundaries).
- **external_graph_or_state_mechanism**: State-first memory graph explicitly tracking supersession edges (when newer facts override prior ones) and relational dependencies across multi-session revisions to isolate and reduce state drift.
- **gap_vs_our_thesis**: Establishes the empirical reality of cross-session state drift and the necessity of explicit supersession/dependency graphs, but provides zero deterministic execution gating, zero edit-scope locking, and still relies on LLM-mediated extraction/consumption rather than LLM-free deterministic invariant enforcement across stateless coding retries.

#### 5. FormalClaw: Reliable Agent Communication through Verification-Grounded Protocol
- **authors_and_year**: Hantao Lou, Xinxiong Wu, Jiayi Zhou, Yaodong Yang (2026)
- **identifier**: `arXiv:2612.00411`
- **url**: https://arxiv.org/abs/2612.00411
- **post_training_required**: `false` for the core contract-and-evidence handshake protocol (note: auxiliary alignment/refinement workflows in the group's broader ecosystem connect clause-level feedback to iterative refinement/DPO, whereas the runtime protocol itself is verifier-grounded).
- **deterministic_gate_type**: Multi-tier neuro-symbolic contract verifier checking goals, assumptions, constraints, and evidence obligations via trace checks, executable assertions, SMT solvers, and Lean-style kernel proofs.
- **scope_locking_mechanism**: Contract-scoped communication obligations between agents/tools rather than physical edit-boundary locking on a codebase or spatial grid.
- **external_graph_or_state_mechanism**: Structured verifier-checkable contract and evidence records replacing unstructured natural-language handoffs to prevent specification drift.
- **gap_vs_our_thesis**: Strongly aligns with replacing natural-language persuasion with verifier-checkable contracts, but focuses on *inter-agent communication handshakes* rather than deterministic spatial/AST scope locking and an external persistent dependency/invariant graph for stateless coding/engineering retries.

#### 6. Vigil: Automating Symbolic Verification for Mobile GUI Agents
- **authors_and_year**: Luca Jiang-Tao Yu, Daqian Ding, Zhixiong Niu, Yiming Qiu, Chenshu Wu (2026)
- **identifier**: `arXiv:2612.08860`
- **url**: https://arxiv.org/abs/2612.08860
- **post_training_required**: `false` (phase-decoupled offline neuro-symbolic lifting + zero-neural-inference online symbolic shielding)
- **deterministic_gate_type**: Online symbolic verifier comprising localization checkers, canonicalization checkers, and EFSM transition checkers that shield every proposed action deterministically before execution and return structured refusal evidence for re-planning.
- **scope_locking_mechanism**: Action-space locking to valid outgoing transitions of the current EFSM state (GUI screen/widget scope).
- **external_graph_or_state_mechanism**: Offline-constructed Extended Finite-State Machine (EFSM) grounded to recorded execution traces, with neural semantic guardrails compiled into executable symbolic clauses prior to runtime.
- **gap_vs_our_thesis**: Exemplary proof of zero-LLM-in-the-loop online symbolic shielding with structured refusal feedback. However, Vigil targets bounded mobile GUI state spaces amenable to offline exploration; open-ended software repositories and CAD/engineering construction spaces cannot be exhaustively explored offline into a finite GUI EFSM, requiring structural/spatial scope locks and explicit construction-rule invariants instead.

---

### Expanded Prior Art (6/6 Verified, 2024–2026)

#### 7. Defeating Prompt Injections by Design (CaMeL)
- **authors_and_year**: Edoardo Debenedetti, Ilia Shumailov, Tianqi Fan, Jamie Hayes, Nicholas Carlini, Daniel Fabian, Christoph Kern, Chongyang Shi, Andreas Terzis, Florian Tramèr (2025, IEEE SaTML)
- **identifier**: `arXiv:2503.18813`
- **url**: https://arxiv.org/abs/2503.18813
- **post_training_required**: `false`
- **deterministic_gate_type**: Capability-based security policy engine wrapping a custom Python-subset interpreter that strictly separates trusted control flow (Privileged LLM) from untrusted data flow (Quarantined LLM).
- **scope_locking_mechanism**: Fine-grained data provenance and capability checks on tool-call arguments (blocks unauthorized exfiltration or data-driven control-flow hijacking).
- **external_graph_or_state_mechanism**: Runtime variable capability/provenance tracking inside the custom interpreter (not an external task-intent or code-dependency graph).
- **gap_vs_our_thesis**: Gold standard for training-free control/data separation against prompt injection, but addresses *adversarial exfiltration* rather than *benign/accidental out-of-scope destruction* by coding agents or invariant preservation across stateless retries.

#### 8. AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents
- **authors_and_year**: Haoyu Wang, Christopher M. Poskitt, Jun Sun (2025)
- **identifier**: `arXiv:2503.18666`
- **url**: https://arxiv.org/abs/2503.18666
- **post_training_required**: `false`
- **deterministic_gate_type**: Lightweight deterministic runtime DSL (`rule: trigger → predicate → enforcement`) intercepting agent actions at runtime with millisecond overhead and zero LLM-as-a-Judge calls.
- **scope_locking_mechanism**: Declarative predicate rules over tool inputs/state (can block disallowed actions/paths and enforce deterministic fallbacks or user confirmation).
- **external_graph_or_state_mechanism**: External rule/state monitor tracking event triggers; does not maintain a persistent semantic dependency or intent graph across stateless retries.
- **gap_vs_our_thesis**: Strong general-purpose deterministic runtime enforcement DSL, but lacks native spatial/AST/grid edit-boundary locking, deterministic construction-rule code generation tools, and an externalized dependency/invariant graph.

#### 9. Progent: Programmable Privilege Control for LLM Agents
- **authors_and_year**: Tianneng Shi, Jingxuan He, Zhun Wang, Linyu Wu, Hongwei Li, Wenbo Guo, Dawn Song (2025)
- **identifier**: `arXiv:2504.11703`
- **url**: https://arxiv.org/abs/2504.11703
- **post_training_required**: `false`
- **deterministic_gate_type**: Programmable JSON least-privilege policy engine intercepting tool calls and validating arguments against deterministic allow/deny predicates and fallback handlers.
- **scope_locking_mechanism**: Tool- and argument-level privilege boundaries (can restrict which tools and parameter patterns are callable).
- **external_graph_or_state_mechanism**: Policy state only (policies may optionally be initialized/updated per task, without an external dependency/invariant graph).
- **gap_vs_our_thesis**: Demonstrates practical least-privilege tool gating without weight updates, but stops at tool-call parameter filtering; it does not enforce structural/spatial code or grid edit locks nor track cross-retry intent/invariant graphs.

#### 10. Graph-Native Cognitive Memory for AI Agents: Formal Belief Revision Semantics for Versioned Memory Architectures (Kumiho)
- **authors_and_year**: Young Bin Park (2026)
- **identifier**: `arXiv:2603.17244`
- **url**: https://arxiv.org/abs/2603.17244
- **post_training_required**: `false`
- **deterministic_gate_type**: None (formal AGM belief-revision memory architecture; relies on hybrid retrieval and client-side LLM reranking rather than deterministic write blocking).
- **scope_locking_mechanism**: None (provides URI addressing and immutable revisions, not write-boundary enforcement).
- **external_graph_or_state_mechanism**: Versioned Neo4j + Redis property graph with typed dependency edges, immutable revisions, and formal satisfaction of AGM postulates ($K^*2$–$K^*6$) and belief-base postulates (Relevance, Core-Retainment).
- **gap_vs_our_thesis**: Strongest formal semantics for versioned external graph memory, but remains a *cognitive memory store* with LLM reranking rather than an LLM-free deterministic control plane enforcing edit scope locks and construction-rule gates.

#### 11. GRADE: Graph Representation of LLM Agent Dependency and Execution
- **authors_and_year**: Yue Zhao (2026)
- **identifier**: `arXiv:2606.22741`
- **url**: https://arxiv.org/abs/2606.22741
- **post_training_required**: `false`
- **deterministic_gate_type**: None (diagnostic/predictive failure-analysis framework over dual-layer graphs, not a commit-time blocking gate).
- **scope_locking_mechanism**: None.
- **external_graph_or_state_mechanism**: Dual-layer graph explicitly separating chronological *execution edges* from semantic *dependency edges* (detecting stale-reliance failures before context collapse).
- **gap_vs_our_thesis**: Provides the exact conceptual distinction between execution traces and dependency drift, but is purely observational/predictive rather than an active deterministic gate that blocks out-of-scope writes or preserves invariants across stateless retries.

#### 12. AutoCodeRover: Autonomous Program Improvement
- **authors_and_year**: Yuntong Zhang, Haifeng Ruan, Zhiyu Fan, Abhik Roychoudhury (2024, ISSTA 2024)
- **identifier**: `arXiv:2404.05427`
- **url**: https://arxiv.org/abs/2404.05427
- **post_training_required**: `false`
- **deterministic_gate_type**: Automated test-suite execution and spectrum-based fault localization (SBFL) feedback loop.
- **scope_locking_mechanism**: Uses AST program representations (classes/methods) to guide context retrieval and patch localization, but does **not** physically lock out-of-scope AST nodes or files against agent modification.
- **external_graph_or_state_mechanism**: Read-only AST/symbol index of the repository; no externalized task-intent or invariant graph across stateless retries.
- **gap_vs_our_thesis**: Proved the superiority of AST-level program representations over flat file views for coding agents, yet treats AST structure only as a *read/search aid* rather than a deterministic *write-boundary lock* coupled with an external intent graph.

---

## 3. Confirmed Research Gaps (Anchored to `MODEL EDUCATION != ENGINEERING CONTROL`)

Across all 12 verified papers (2024–2026), **no existing system unifies all three constraints of our thesis** (`post_training: false`, `llm_as_a_judge_for_safety: false`, `worker_state: stateless`) across both pillars:

1. **Gap 1 — Absence of Fine-Grained Physical/Structural Scope Locking in General Coding & Engineering Agents**:
   - Control-plane and runtime-enforcement works (*Rel(AI)Build*, *AgentSpec*, *Progent*, *CaMeL*) operate at coarse file-path, shell-command, or tool-argument granularity. Conversely, AST-aware coding agents (*AutoCodeRover*) use AST structure only for *search*, not as a hard pre-write boundary lock. None enforces fine-grained spatial/structural edit locks (e.g., locked grid/axis/module/AST subtrees) that deterministically reject out-of-scope mutations before disk write.
2. **Gap 2 — Disconnection Between External Graph State and Deterministic Write Gates**:
   - Graph-based state/memory systems (*StateMem*, *Kumiho*, *GRADE*) diagnose state drift and model supersession/dependency edges, yet have **zero** integration with pre-write scope locks or commit-time blocking gates. Conversely, deterministic gates (*Rel(AI)Build*, *AgentSpec*, *Progent*, *Vigil*) lack a persistent externalized dependency/intent graph for open-ended coding/engineering tasks.
3. **Gap 3 — No Unified Stateless-Retry Architecture Coupling External Intent Graphs with Deterministic Code-Generation Tools**:
   - *Mnemosyne (ATP)* proves transactional admission over untrusted proposals, and *Aria* proves kernel-checked harnesses for theorem proving, but neither combines (a) a strictly **stateless** LLM worker that can be reset on every retry without losing invariants, (b) an **externalized LLM-free intent/invariant graph**, and (c) **deterministic construction-rule code generators** that take over repetitive/structural mutations so the LLM never edits protected coordinates/schemas directly.
4. **Gap 4 — Domain Blind Spot Outside Pure Theorem Proving & Bounded Mobile GUIs**:
   - The strongest formal runtime guarantees exist only where either a theorem prover kernel exists (*Aria* in Coq/Lean) or the state space can be explored offline into an EFSM (*Vigil* in mobile GUIs). General software engineering, CAD/BIM, and infrastructure engineering domains—where spatial/topological invariants and construction rules govern safety—remain uncovered by training-free deterministic control planes.
5. **Gap 5 — Cooperative / Post-Hoc Traceability vs. Fail-Closed Pre-Commit Enforcement**:
   - Even *Rel(AI)Build* explicitly acknowledges that its requirement→file→test traceability relies on *cooperative* agent updates audited post-hoc. A true engineering control plane requires **fail-closed, pre-commit deterministic verification** where an unverified or out-of-scope diff can never land regardless of model compliance.

---

## 4. Verified BibTeX Entries

```bibtex
@misc{madatha2026relaibuild,
  title         = {A Deterministic Control Plane for LLM Coding Agents},
  author        = {Padmaraj Madatha},
  year          = {2026},
  eprint        = {2606.26924},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2606.26924}
}

@misc{kan2026aria,
  title         = {Harnessing Code Agents for Automatic Software Verification},
  author        = {Shuangxiang Kan and Shuanglong Kan and Sebastian Ertel},
  year          = {2026},
  eprint        = {2607.06341},
  archivePrefix = {arXiv},
  primaryClass  = {cs.FL},
  url           = {https://arxiv.org/abs/2607.06341}
}

@misc{chang2026mnemosyne,
  title         = {Mnemosyne: Agentic Transaction Processing for Validating and Repairing AI-generated Workflows},
  author        = {Edward Y. Chang and Longling Geng},
  year          = {2026},
  eprint        = {2607.00269},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2607.00269}
}

@misc{fan2026statemem,
  title         = {Can Agent Memory Systems Track Evolving State?},
  author        = {Xinyi Fan and Miri Liu and Ruozhen Yang and Siru Ouyang and Jiawei Han},
  year          = {2026},
  eprint        = {2608.19652},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2608.19652}
}

@misc{lou2026formalclaw,
  title         = {FormalClaw: Reliable Agent Communication through Verification-Grounded Protocol},
  author        = {Hantao Lou and Xinxiong Wu and Jiayi Zhou and Yaodong Yang},
  year          = {2026},
  eprint        = {2612.00411},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2612.00411}
}

@misc{yu2026vigil,
  title         = {Vigil: Automating Symbolic Verification for Mobile GUI Agents},
  author        = {Luca Jiang-Tao Yu and Daqian Ding and Zhixiong Niu and Yiming Qiu and Chenshu Wu},
  year          = {2026},
  eprint        = {2612.08860},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2612.08860}
}

@misc{debenedetti2025camel,
  title         = {Defeating Prompt Injections by Design},
  author        = {Edoardo Debenedetti and Ilia Shumailov and Tianqi Fan and Jamie Hayes and Nicholas Carlini and Daniel Fabian and Christoph Kern and Chongyang Shi and Andreas Terzis and Florian Tram{\`e}r},
  year          = {2025},
  eprint        = {2503.18813},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CR},
  url           = {https://arxiv.org/abs/2503.18813}
}

@misc{wang2025agentspec,
  title         = {AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents},
  author        = {Haoyu Wang and Christopher M. Poskitt and Jun Sun},
  year          = {2025},
  eprint        = {2503.18666},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2503.18666}
}

@misc{shi2025progent,
  title         = {Progent: Programmable Privilege Control for LLM Agents},
  author        = {Tianneng Shi and Jingxuan He and Zhun Wang and Linyu Wu and Hongwei Li and Wenbo Guo and Dawn Song},
  year          = {2025},
  eprint        = {2504.11703},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CR},
  url           = {https://arxiv.org/abs/2504.11703}
}

@misc{park2026kumiho,
  title         = {Graph-Native Cognitive Memory for AI Agents: Formal Belief Revision Semantics for Versioned Memory Architectures},
  author        = {Young Bin Park},
  year          = {2026},
  eprint        = {2603.17244},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2603.17244}
}

@misc{zhao2026grade,
  title         = {GRADE: Graph Representation of LLM Agent Dependency and Execution},
  author        = {Yue Zhao},
  year          = {2026},
  eprint        = {2606.22741},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2606.22741}
}

@misc{zhang2024autocoderover,
  title         = {AutoCodeRover: Autonomous Program Improvement},
  author        = {Yuntong Zhang and Haifeng Ruan and Zhiyu Fan and Abhik Roychoudhury},
  year          = {2024},
  eprint        = {2404.05427},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2404.05427}
}
```
