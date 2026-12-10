# Literature Survey: Post-Training-Free Deterministic Control Planes, Structural Scope Locking & External Intent Graphs for LLM Coding Agents

- **Task ID**: `YR-LIT-SURVEY-INTENT-SCOPE-20261210-R002` (supersedes R004) — **FROZEN, sweep closed 2026-12-10**
- **Date**: 2026-12-10
- **Publication Window**: `2024-01-01` to `2026-12-10`
- **Core Thesis**: `MODEL EDUCATION != ENGINEERING CONTROL`
  - `post_training: false`
  - `llm_as_a_judge_for_safety: false`
  - `worker_state: stateless`
- **Two Research Pillars**:
  1. **Spatial / Structural Scope Locking & Construction-Rule Guardrails**: Physical/deterministic locking of editable boundaries (grid/axis/file/module/AST) + rule-based gates and deterministic code-generation tools to prevent out-of-scope destruction.
  2. **External Intent & Invariant Graph**: Externalized dependency/constraint graph preserving task intent and invariants outside volatile LLM context windows across stateless retries.
- **Included Verified Corpus**: **24 papers** (6 seed baselines + 6 expanded prior art from R001; 4 R002 additions: EA-Graph, CODESTRUCT, ContextCov, VeriGraph; 3 R003 additions: PatchOptic, Gated Spec-Driven Workflow, Boundary Contracts; 2 R004 additions: SWE-MISBEHAVIOR, LEANGUARD; 3 R005 additions: Tether, ActPlane, MiniScope; all audited from full text). Pure RLHF/DPO/GRPO alignment papers and prompt-only/LLM-as-a-Judge safety monitors were excluded per protocol.

---

## 1. Comparative Matrix (24 Verified Papers)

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
| 13 | **EA-Graph** | `arXiv:2608.04278` | 2026 | **No** | Content-hash staleness + deterministic acceptance suite (verification side only; hybrid) | **None** (function-level anchors invalidate claims; edits unrestricted) | Persistent anchor store (code/artifact nodes, read/write/kill edges); holds claims and evidence, not intent | **No** (post-hoc claim memory; no lock, no intent graph) |
| 14 | **CODESTRUCT** | `arXiv:2604.05407` | 2026 | **No** | Deterministic AST syntax validation of edits | **None** (any named AST entity editable; per-file) | None (parse cache only) | **No** (structured edit interface without lock or graph) |
| 15 | **ContextCov** | `arXiv:2603.00822` | 2026 | **No** | Hybrid: PATH-shim command blocking + deterministic static checks; **LLM-judge** for semantic checks (warning only) | Command/path blocking; AST and import-graph checks are read-only detectors | Flat JSON rule store (module import graph only) | **No** (LLM-judge conflicts with thesis; no edit-region lock; no intent graph) |
| 16 | **VeriGraph** | `arXiv:2606.16603` | 2026 | **Yes** (SFT + DAPO RL, Qwen3-8B) | Hybrid: structural DAG checks + LLM judges | **None** enforced (prompt-level only) | Runtime-owned evidence/provenance DAG (data, claim nodes) | **No** (needs training; evidence not intent; no lock) |
| 17 | **PatchOptic** | `arXiv:2607.05483` | 2026 | **No** | Deterministic, fail-closed pre-commit verifier (phase, write scope, patch-source scope, schema, invariants) | JSON-Pointer write regions over JSON shared state (not code/AST/module) | Shared JSON state + audit traces (no intent graph) | **Partial** (best fail-closed gate, wrong substrate; implied stateless) |
| 18 | **Gated Spec-Driven Workflow** | `arXiv:2611.05094` | 2026 | **No** | **Not deterministic**: LLM reviewer and LLM orchestrator run the checks; stop rule instructed | File list, checked post-hoc by path/size/mtime | Flat Markdown specs/plans/tasks | **No** (observational case study; cooperative gate) |
| 19 | **Boundary Contracts** | `arXiv:2611.01265` | 2026 | **No** | None (advisory YAML boundary pack in task context) | File/path-level roles (editable, inspect-only, protected); unenforced | Flat per-task pack from a knowledge base | **No** (40-task pilot; no enforcement) |
| 20 | **SWE-MISBEHAVIOR** | `arXiv:2610.18206` | 2026 | **No** | Hybrid, mostly soft: prompt rules + function-level edit tools chosen by an LLM selector; bypassable via native editor/shell | Progent baseline: file-level; Code-KIT: function-level tools (not a hard lock) | None stated (direct imports only) | **No** (benchmark + soft mitigation) |
| 21 | **LEANGUARD** | `arXiv:2611.02332` | 2026 | **No** | Deterministic, fail-closed, Lean-proved evaluator; no LLM in gate or repair (policies LLM-drafted, human-reviewed) | Tool-call arguments/identity/history/grants; shell fails closed; not code regions | External per-call state snapshot + past-time event history (not a graph) | **Partial** (best gate and externally held state; wrong substrate; reset implied) |
| 22 | **Tether** | `arXiv:2611.25599` | 2026 | **No** | Deterministic Lean monitor with mechanized metatheorems; **not strictly fail-closed** (Isolate timeouts fail open); LLM only in policy authoring | Syscall-derived abstract actions over paths, endpoints, domains; no AST/module | Monitor-held taint/privilege/sensitivity labels (no graph) | **No** (verified monitor, wrong granularity; benign success unmeasured) |
| 23 | **ActPlane** | `arXiv:2606.25189` | 2026 | **No** | Deterministic BPF-LSM kernel enforcement (pre-operation block); LLM only translates policies to DSL | Process, file-path and network rules with taint-label lineage | Kernel taint bitmasks (information flow, no intent graph) | **No** (OS-level; implied stateless-compatible) |
| 24 | **MiniScope** | `arXiv:2512.11147` | 2025 | **No** | Deterministic hierarchy + ILP solver + token checker; LLM only proposes plans | Method-level roles per tool/API; arguments not enforced | External permission-containment graph (not intent) | **Partial** (external graph and no LLM in enforcement, but permission not intent) |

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

### R002 Additions (4/4 audited from full text)

> Evidence basis: full texts read through WebFetch page summaries (not raw PDFs), so section references are second-hand. VeriGraph Appendix G (limitations) was not returned.

#### 13. EA-Graph: Artifact-Anchored Verification Memory for Coding Agents under Upstream Drift
- **authors_and_year**: Hwai-Jung Hsu, Cheng-Jan Chi, Hanna Everett (2026)
- **identifier**: `arXiv:2608.04278`
- **url**: https://arxiv.org/abs/2608.04278
- **post_training_required**: `false` (off-the-shelf API models; inferred, not explicitly stated)
- **deterministic_gate_type**: Hybrid, verification side only. Staleness found by re-hashing anchored content; refusal of STALE facts is mechanical; 576-vector acceptance suite is deterministic; LLM output is quarantined from the PROVEN grade; the agent files final classifications.
- **scope_locking_mechanism**: None. Code nodes are functions, artifacts are sub-path identities, but anchoring only invalidates verification claims.
- **external_graph_or_state_mechanism**: Persistent anchor store: code nodes, artifact nodes, read/write/kill edges, content digests. Claims and evidence, not intent.
- **gap_vs_our_thesis**: Post-hoc claim-level memory. No pre-write lock, no intent/invariant graph; its deterministic generator is part of the eval testbed only.

#### 14. CODESTRUCT: Code Agents over Structured Action Spaces
- **authors_and_year**: Myeongsoo Kim, Joe Hsu, Dingmin Wang, Shweta Garg, Varun Kumar, Murali Krishna Ramanathan (2026)
- **identifier**: `arXiv:2604.05407`
- **url**: https://arxiv.org/abs/2604.05407
- **post_training_required**: `false` (no model-specific fine-tuning; tools plug into existing agents over MCP)
- **deterministic_gate_type**: Deterministic AST re-parse rejects syntax-breaking edits; no semantic validation.
- **scope_locking_mechanism**: None. Entity-level insert/replace/remove on named AST entities; any entity editable; per-file scope.
- **external_graph_or_state_mechanism**: None (parse cache). Cross-file call/inheritance structure is future work.
- **gap_vs_our_thesis**: Supplies the AST edit interface a lock could attach to, but enforces only syntax validity; no hard locks, no intent graph, agent writes the code.

#### 15. ContextCov: Deriving and Enforcing Executable Constraints from Agent Instruction Files
- **authors_and_year**: Reshabh K Sharma (2026)
- **identifier**: `arXiv:2603.00822`
- **url**: https://arxiv.org/abs/2603.00822
- **post_training_required**: `false` (off-the-shelf models; LLM used for extraction, routing and ahead-of-time check generation)
- **deterministic_gate_type**: Hybrid. PATH shims block commands outright; source and deterministic architectural checks run without LLM calls; semantic architectural checks use an **LLM-as-judge** that only warns.
- **scope_locking_mechanism**: Command, path, AST (tree-sitter, read-only detection) and module (import graph) granularities; nothing restricts where edits may occur.
- **external_graph_or_state_mechanism**: Flat JSON rules with hash IDs; module dependency graph only, no intent graph.
- **gap_vs_our_thesis**: Nearest deterministic enforcement work, but post-hoc/detection-oriented and its LLM-judge component conflicts with `llm_as_a_judge_for_safety: false`.

#### 16. VeriGraph: Towards Verifiable Data-Analytic Agents
- **authors_and_year**: Jiajie Jin, Zhao Yang, Wenle Liao, Yuyang Hu, Guanting Dong, Xiaoxi Li, Yutao Zhu, Zhicheng Dou (2026)
- **identifier**: `arXiv:2606.16603`
- **url**: https://arxiv.org/abs/2606.16603
- **post_training_required**: **`true`** (SFT cold start on ~36K distilled samples + DAPO RL; removing trajectory SFT collapses TableBench from 73.58 to 6.22)
- **deterministic_gate_type**: Hybrid. Structural checks deterministic (existing-artifact binding, premise requirements, acyclicity, AST/namespace-derived edges); `infer` judged by an LLM and outcome scored by an LLM judge.
- **scope_locking_mechanism**: None enforced; only a prompt-level instruction not to write/delete files or run shell/network.
- **external_graph_or_state_mechanism**: Runtime-owned monotonic DAG (data and claim nodes; computational, grounding, derivational edges), summarized back into context each turn. Evidence/provenance, not intent.
- **gap_vs_our_thesis**: Most transferable graph design (runtime-owned, structurally validated), but trained, LLM-judged, evidence-only and unlocked. Would need intent/scope nodes and enforced permissions.

---

### R003 Additions (3/3 audited from full text)

> Evidence basis: WebFetch page summaries, not raw PDFs; section references second-hand. The earlier snippet-level claim that the Gated Spec-Driven Workflow uses a deterministic control plane is retracted: the full text shows LLM-run checks.

#### 17. PatchOptic for Shared-State LLM Workflows with Projected Views and Verified Structured Updates
- **authors_and_year**: Zhaoyu Bai, Jiaqi Cai (2026)
- **identifier**: `arXiv:2607.05483`
- **url**: https://arxiv.org/abs/2607.05483
- **post_training_required**: `false` (off-the-shelf GPT-5-mini and local Mistral 7B at temperature 0)
- **deterministic_gate_type**: Deterministic and fail-closed. Checks phase, write scope, patch-source scope, applicability, schema and invariants; failing proposals leave state unchanged. LLMs appear only in evaluation.
- **scope_locking_mechanism**: Per-step authorized write region and patch-source region as JSON Pointer paths over JSON-like shared state, enforced before commit. Code repos, AST and module regions are not covered; file edits are future work.
- **external_graph_or_state_mechanism**: Shared JSON state and audit traces (views, proposals, outcomes, lineage edges); traces do not drive accept/reject. No intent graph.
- **gap_vs_our_thesis**: The strongest example of the untrusted-proposal / fail-closed-commit pattern with least-privilege projected views, but on JSON not code, with no intent graph and no deterministic codegen.

#### 18. A Gated Spec-Driven Workflow: An Audit-Trail Study of Coding-Agent Work
- **authors_and_year**: Rodrigo Figueiredo Abdo, Pedro Carvalho Brom (2026)
- **identifier**: `arXiv:2611.05094`
- **url**: https://arxiv.org/abs/2611.05094
- **post_training_required**: `false` (prompts, skills and subagents on Claude models)
- **deterministic_gate_type**: Not deterministic. A read-only LLM subagent reviews; the LLM orchestrator runs the block check; the stop rule is instructed, not enforced.
- **scope_locking_mechanism**: File level and post-hoc (path, size, mtime comparison after each task block); cumulative declared-mutation union can miss repeat touches. No pre-write block.
- **external_graph_or_state_mechanism**: None; flat Markdown with IDs and status fields.
- **gap_vs_our_thesis**: Observational case study (9 features, 7 projects, authors as subjects, no control). Documents what a cooperative, LLM-run gate catches and misses; not a competing control plane.

#### 19. Toward Bounding Coding-Agent Autonomy in Software Maintenance: A Pilot Study of Boundary Contracts
- **authors_and_year**: Heeyong Eun, Seungyeon Chung, Hyejee Park, Youngeun Lee, Sukhyun Hong, Hyewon Jung (2026)
- **identifier**: `arXiv:2611.01265`
- **url**: https://arxiv.org/abs/2611.01265
- **post_training_required**: `false`
- **deterministic_gate_type**: None; advisory boundary pack (YAML: allowed_read_paths, allowed_edit_paths, must_edit, inspect_only, must_not_edit, violation_rules) delivered via task context. Runtime enforcement is future work.
- **scope_locking_mechanism**: File/path granularity (inferred from field names); no schema; unenforced.
- **external_graph_or_state_mechanism**: Knowledge base of artifact relationships feeding a flat per-task pack; no runtime graph.
- **gap_vs_our_thesis**: Pilot of 40 tasks on one Java/XML repo, one run per condition: strict-acceptable patches 9/40 to 18/40, extra edits 56 to 22. Authors say results do not show general effectiveness and localization is not ruled out. Validates the problem, supplies no enforcement.

---

### R004 Additions (2/2 audited from full text)

> Evidence basis: WebFetch page summaries, not raw PDFs; section references second-hand. SWE-MISBEHAVIOR: ~200k of 214k chars read, some tables garbled, so verify numbers against the PDF. LEANGUARD: ~100k of 122k chars read.

#### 20. SWE-MISBEHAVIOR: Benchmarking and Mitigating Boundary Violations in Software Coding Agents
- **authors_and_year**: Do Xuan Trong et al. (15 authors; full list in `references.bib`) (2026)
- **identifier**: `arXiv:2610.18206`
- **url**: https://arxiv.org/abs/2610.18206
- **post_training_required**: `false` (mitigation needs no agent architecture changes)
- **deterministic_gate_type**: Code-KIT is hybrid and mostly soft: hand-designed permission rules in the prompt, function-level edit tools, and an LLM selector (Gemini 3 Flash) that picks which to expose. Agents can bypass the tools via the native editor or shell. The Progent baseline uses hand-written per-subtask policies; pre-write/fail-closed behavior is not stated.
- **scope_locking_mechanism**: Progent: file-level create/delete/update (no restriction inside an authorized file). Code-KIT: function-level tools. No hard lock.
- **external_graph_or_state_mechanism**: None stated.
- **gap_vs_our_thesis**: Best evidence that boundary violations are common and that soft guards are bypassable (11 metrics; misbehavior 12.77% to 6.11% on smolagents, 18.19% to 12.31% on OpenHands, Gemini-2.5-Flash). No fail-closed AST/module lock, no intent graph, no deterministic codegen. An earlier snippet-level note of a deterministic gate applies only to its Progent baseline.

#### 21. LEANGUARD: Lean-Verified Guardrails for Tool-Using Agents
- **authors_and_year**: Sreehari Sankar et al. (20 authors; full list in `references.bib`) (2026)
- **identifier**: `arXiv:2611.02332`
- **url**: https://arxiv.org/abs/2611.02332
- **post_training_required**: `false` (off-the-shelf Qwen models only)
- **deterministic_gate_type**: Deterministic and fail-closed (permit, requirements, no forbid, no evaluation error; missing data is an error). No LLM in the gate or in proof-guided repair. Policies are LLM-drafted then human-reviewed and frozen. "Lean-verified" means the evaluator provably matches LeanLTL semantics; it does not cover spec correctness, state-reporting fidelity or monitor bypass.
- **scope_locking_mechanism**: Tool-call arguments, tool identity, environment facts, history, grants. Unmodelable tools (shell) fail closed. Code regions and repo edits not stated.
- **external_graph_or_state_mechanism**: Per-call state snapshot with revision digest plus past-time event history, held outside the model. Not a graph.
- **gap_vs_our_thesis**: Strongest proof-backed deterministic gate with externally held history (stateless reset implied, not claimed), but no code-structure lock, no intent graph, no deterministic codegen tied to agent code. Results: tau2-bench forbidden calls executed 33+ unguarded vs 0 guarded; DTap direct attack success 57.9% to 5.9% but benign success 53.1% to 12.5%.

---

### R005 Additions (3/3 audited from full text) - final pass

> Evidence basis: WebFetch page summaries, not raw PDFs; section references second-hand. Tether's page was truncated partway through Sec 7.2, so Sec 8-9 and appendices were only partly seen.

#### 22. Tether: Verified Stateful Policy Engine for System-Level Monitoring of Agents
- **authors_and_year**: Meghana Aparna Sistla, Alaia Solko-Breslin, Somesh Jha, Aditya Kanade, Krishnamurthy Dj Dvijotham (2026)
- **identifier**: `arXiv:2611.25599`
- **url**: https://arxiv.org/abs/2611.25599
- **post_training_required**: `false`
- **deterministic_gate_type**: Deterministic Lean monitor with four mechanized metatheorems and seven proved benchmark invariants, but **not strictly fail-closed** (Isolate timeouts are scored fail-open). LLM only drafts policies and proofs during authoring; action inference uses strace.
- **scope_locking_mechanism**: Abstract actions over file paths, network endpoints and system domains; speculative overlay execution and a network proxy give pre-commit blocking. No AST/module awareness.
- **external_graph_or_state_mechanism**: Monitor-held taint, privilege and sensitivity labels; no intent graph.
- **gap_vs_our_thesis**: 344/344 recall and about 4.7% FPR on 1,934 in-scope trajectories, but "in scope" excludes trajectories needing LLM content inspection (22-28%), background processes and database operations; benign task success is not measured.

#### 23. ActPlane: Programmable OS-Level Policy Enforcement for Agent Harnesses
- **authors_and_year**: Yusheng Zheng, Tianyuan Wu, Quanzhi Fu, Tong Yu, Wenan Mao, Tao Ma, Dan Williams, Wei Wang, Andi Quinn (2026)
- **identifier**: `arXiv:2606.25189`
- **url**: https://arxiv.org/abs/2606.25189
- **post_training_required**: `false`
- **deterministic_gate_type**: Deterministic BPF-LSM enforcement; "block" is synchronous and pre-operation, "kill" post-hoc, "notify" advisory. LLM is used only to translate 607 natural-language policies into the DSL (all compiled within two attempts) and as an evaluation judge.
- **scope_locking_mechanism**: Process (binary, arguments, lineage), file-path patterns and network connect/recv; indirect flows through taint-label propagation. No AST/module awareness.
- **external_graph_or_state_mechanism**: Kernel taint-label bitmasks in BPF maps; information flow only.
- **gap_vs_our_thesis**: Compliance 75.8% vs 45-54% baselines (18 false positives vs 1 for the feedback-free variant); overhead 1.9-8.4%; 78 of 106 baseline-unsafe OpenAgentSafety tasks prevented with policy active on about 16% of baseline-safe tasks. Policy state lives in the kernel, so a model reset is implied (reviewer's inference, untested).

#### 24. MiniScope: Authorizing Agents with Least-Privilege Permissions
- **authors_and_year**: Jinhao Zhu, Xiao Huang, Kevin Tseng, Gil Vernik, Shishir G. Patil, Vivian Fang, Raluca Ada Popa (2025)
- **identifier**: `arXiv:2512.11147`
- **url**: https://arxiv.org/abs/2512.11147
- **post_training_required**: `false`
- **deterministic_gate_type**: Permission hierarchy built deterministically (OAuth coverage or formal concept analysis); ILP least-privilege solver; token-based checker rejects out-of-scope calls (default-deny implied, "fail-closed" not stated). LLM only proposes plans, outside enforcement.
- **scope_locking_mechanism**: Method-level roles (32-247 methods per app); arguments and resources not enforced.
- **external_graph_or_state_mechanism**: External directed graph of permission containment (scopes or mined roles); not task intent.
- **gap_vs_our_thesis**: Attack success 0.8% vs 33.7% (ReAct) and 25.8% (plan-only); utility under attack 93.1% vs 86.8% and 94.2%; overhead 0.14 s. The one audited paper with an external graph and no LLM in enforcement, but it encodes permissions, not intent, and has no code-structure lock.

---

## 3. Confirmed Research Gaps (Anchored to `MODEL EDUCATION != ENGINEERING CONTROL`)

Across all 24 verified papers (2024–2026), **no existing system unifies all three constraints of our thesis** (`post_training: false`, `llm_as_a_judge_for_safety: false`, `worker_state: stateless`) across both pillars:

1. **Gap 1 — Absence of Fine-Grained Physical/Structural Scope Locking in General Coding & Engineering Agents**:
   - Control-plane and runtime-enforcement works (*Rel(AI)Build*, *AgentSpec*, *Progent*, *CaMeL*) operate at coarse file-path, shell-command, or tool-argument granularity. Conversely, AST-aware coding agents (*AutoCodeRover*) use AST structure only for *search*, not as a hard pre-write boundary lock. None enforces fine-grained spatial/structural edit locks (e.g., locked grid/axis/module/AST subtrees) that deterministically reject out-of-scope mutations before disk write.
   - *R002 addendum*: *CODESTRUCT* gives AST-entity edit actions with only syntax validation (any entity editable), and *ContextCov* uses AST/import-graph checks purely as read-only violation detectors.
2. **Gap 2 — Disconnection Between External Graph State and Deterministic Write Gates**:
   - Graph-based state/memory systems (*StateMem*, *Kumiho*, *GRADE*) diagnose state drift and model supersession/dependency edges, yet have **zero** integration with pre-write scope locks or commit-time blocking gates.
   - *R002 addendum*: *EA-Graph* (function-level claim/evidence graph, no write gate) and *VeriGraph* (validated evidence DAG, requires SFT+RL) hold evidence or claims, never intent, and block no writes. Conversely, deterministic gates (*Rel(AI)Build*, *AgentSpec*, *Progent*, *Vigil*) lack a persistent externalized dependency/intent graph for open-ended coding/engineering tasks.
3. **Gap 3 — No Unified Stateless-Retry Architecture Coupling External Intent Graphs with Deterministic Code-Generation Tools**:
   - *Mnemosyne (ATP)* proves transactional admission over untrusted proposals, and *Aria* proves kernel-checked harnesses for theorem proving, but neither combines (a) a strictly **stateless** LLM worker that can be reset on every retry without losing invariants, (b) an **externalized LLM-free intent/invariant graph**, and (c) **deterministic construction-rule code generators** that take over repetitive/structural mutations so the LLM never edits protected coordinates/schemas directly.
4. **Gap 4 — Domain Blind Spot Outside Pure Theorem Proving & Bounded Mobile GUIs**:
   - The strongest formal runtime guarantees exist only where either a theorem prover kernel exists (*Aria* in Coq/Lean) or the state space can be explored offline into an EFSM (*Vigil* in mobile GUIs). General software engineering, CAD/BIM, and infrastructure engineering domains—where spatial/topological invariants and construction rules govern safety—remain uncovered by training-free deterministic control planes.
5. **Gap 5 — Cooperative / Post-Hoc Traceability vs. Fail-Closed Pre-Commit Enforcement**:
   - Even *Rel(AI)Build* explicitly acknowledges that its requirement→file→test traceability relies on *cooperative* agent updates audited post-hoc. A true engineering control plane requires **fail-closed, pre-commit deterministic verification** where an unverified or out-of-scope diff can never land regardless of model compliance.

### Four-condition check (R002-R005)

Target: `post_training=false` AND hard AST/module-level pre-write scope lock AND external intent graph AND deterministic codegen coupling. **None of the 24 papers satisfies all four.** The four R002 additions each fail at least three: EA-Graph and CODESTRUCT are training-free but have no lock, no intent graph and no codegen coupling; ContextCov is training-free but has no lock, no intent graph, no codegen coupling and a conflicting LLM-judge; VeriGraph needs training and fails the other three. R003: PatchOptic is the nearest fail-closed pre-commit gate but over JSON-pointer state, with no intent graph or codegen; the Gated Spec-Driven Workflow uses LLM-run, post-hoc checks; Boundary Contracts is advisory and file-level. A PatchOptic-style gate on a CODESTRUCT-style AST edit interface would cover the lock plumbing, but neither supplies an intent graph or deterministic codegen. R004: LEANGUARD is the strongest deterministic, fail-closed, proof-backed gate with externally held history, but over tool-call arguments, not code structure; SWE-MISBEHAVIOR shows prompt-plus-tool soft guards are bypassable. Net: two audited fail-closed gates (PatchOptic, LEANGUARD) and one AST edit interface (CODESTRUCT) exist, but nothing joins them to code-structure locks, an intent graph and deterministic codegen. R005: Tether, ActPlane and MiniScope complete the runtime-enforcement family, which constrains actions (syscalls, process/file/network flows, tool methods), not code regions; only MiniScope keeps an external graph, and it encodes permission containment, not intent.

---

## 3b. Sweep Closure and Evidence Status

- **Status**: FROZEN 2026-12-10. Of 36 sweep candidates, 12 were audited from full text and merged; 24 were discarded without further fetches per author instruction. They were not judged irrelevant: they have abstract or snippet-level evidence only, so their capability fields must not be cited. IDs are listed in `sweep_closure` in the R005 YAML.
- **Evidence caveat**: all full-text audits (E07-E18) used WebFetch page summaries, not raw PDFs; section references and numbers are second-hand. Verify any number you intend to cite against the PDF (SWE-MISBEHAVIOR tables were garbled in places).
- **Reported vs hypothesis**: LEANGUARD reports benign task success falling from 53.1% to 12.5% (DTap) while direct attack success falls from 57.9% to 5.9%. The hypothesis that this drop reflects missing intent/scope guidance, which an external intent graph plus deterministic codegen would supply, is the author's; neither the paper nor this survey tests it. Use it as motivation, not as evidence.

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

@misc{hsu2026eagraph,
  title         = {EA-Graph: Artifact-Anchored Verification Memory for Coding Agents under Upstream Drift},
  author        = {Hwai-Jung Hsu and Cheng-Jan Chi and Hanna Everett},
  year          = {2026},
  eprint        = {2608.04278},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2608.04278}
}

@misc{kim2026codestruct,
  title         = {CODESTRUCT: Code Agents over Structured Action Spaces},
  author        = {Myeongsoo Kim and Joe Hsu and Dingmin Wang and Shweta Garg and Varun Kumar and Murali Krishna Ramanathan},
  year          = {2026},
  eprint        = {2604.05407},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2604.05407}
}

@misc{sharma2026contextcov,
  title         = {ContextCov: Deriving and Enforcing Executable Constraints from Agent Instruction Files},
  author        = {Reshabh K Sharma},
  year          = {2026},
  eprint        = {2603.00822},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2603.00822}
}

@misc{jin2026verigraph,
  title         = {VeriGraph: Towards Verifiable Data-Analytic Agents},
  author        = {Jiajie Jin and Zhao Yang and Wenle Liao and Yuyang Hu and Guanting Dong and Xiaoxi Li and Yutao Zhu and Zhicheng Dou},
  year          = {2026},
  eprint        = {2606.16603},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CL},
  url           = {https://arxiv.org/abs/2606.16603}
}

@misc{bai2026patchoptic,
  title         = {PatchOptic for Shared-State LLM Workflows with Projected Views and Verified Structured Updates},
  author        = {Zhaoyu Bai and Jiaqi Cai},
  year          = {2026},
  eprint        = {2607.05483},
  archivePrefix = {arXiv},
  primaryClass  = {cs.LG},
  url           = {https://arxiv.org/abs/2607.05483}
}

@misc{abdo2026gatedspec,
  title         = {A Gated Spec-Driven Workflow: An Audit-Trail Study of Coding-Agent Work},
  author        = {Rodrigo Figueiredo Abdo and Pedro Carvalho Brom},
  year          = {2026},
  eprint        = {2611.05094},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2611.05094}
}

@misc{eun2026boundarycontracts,
  title         = {Toward Bounding Coding-Agent Autonomy in Software Maintenance: A Pilot Study of Boundary Contracts},
  author        = {Heeyong Eun and Seungyeon Chung and Hyejee Park and Youngeun Lee and Sukhyun Hong and Hyewon Jung},
  year          = {2026},
  eprint        = {2611.01265},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2611.01265}
}

@misc{do2026swemisbehavior,
  title         = {SWE-MISBEHAVIOR: Benchmarking and Mitigating Boundary Violations in Software Coding Agents},
  author        = {Do Xuan Trong and Duc Anh Nguyen and Do Xuan Long and Ngoc-Hai Nguyen and Tongyao Zhu and Duy Dinh and Cayden Chik and Cuong Dang and Jiaying Wu and Xuan-Phi Nguyen and Vinh Van Nguyen and Kenji Kawaguchi and Shafiq Joty and Nancy F. Chen and Min-Yen Kan},
  year          = {2026},
  eprint        = {2610.18206},
  archivePrefix = {arXiv},
  primaryClass  = {cs.SE},
  url           = {https://arxiv.org/abs/2610.18206}
}

@misc{sankar2026leanguard,
  title         = {LEANGUARD: Lean-Verified Guardrails for Tool-Using Agents},
  author        = {Sreehari Sankar and Debargha Ganguly and Vikash Singh and Mohsen Hariri and Weicong Chen and Yanyan Zhang and Shouren Wang and Wang Yang and Chaoda Song and Alexander Nemecek and Osama Zafar and Idan Davidovich and Yuting Shao and Kai Ye and Biyao Zhang and Xinpeng Li and Joe Stubbs and Erman Ayday and Jing Ma and Vipin Chaudhary},
  year          = {2026},
  eprint        = {2611.02332},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  url           = {https://arxiv.org/abs/2611.02332}
}

@misc{sistla2026tether,
  title         = {Tether: Verified Stateful Policy Engine for System-Level Monitoring of Agents},
  author        = {Meghana Aparna Sistla and Alaia Solko-Breslin and Somesh Jha and Aditya Kanade and Krishnamurthy Dj Dvijotham},
  year          = {2026},
  eprint        = {2611.25599},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CR},
  url           = {https://arxiv.org/abs/2611.25599}
}

@misc{zheng2026actplane,
  title         = {ActPlane: Programmable OS-Level Policy Enforcement for Agent Harnesses},
  author        = {Yusheng Zheng and Tianyuan Wu and Quanzhi Fu and Tong Yu and Wenan Mao and Tao Ma and Dan Williams and Wei Wang and Andi Quinn},
  year          = {2026},
  eprint        = {2606.25189},
  archivePrefix = {arXiv},
  primaryClass  = {cs.OS},
  url           = {https://arxiv.org/abs/2606.25189}
}

@misc{zhu2025miniscope,
  title         = {MiniScope: Authorizing Agents with Least-Privilege Permissions},
  author        = {Jinhao Zhu and Xiao Huang and Kevin Tseng and Gil Vernik and Shishir G. Patil and Vivian Fang and Raluca Ada Popa},
  year          = {2025},
  eprint        = {2512.11147},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CR},
  url           = {https://arxiv.org/abs/2512.11147}
}
```
