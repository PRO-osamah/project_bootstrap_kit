---
name: workspace-governance-bootstrap
description: >-
  Bootstraps and maintains a domain-agnostic, zero-context-loss multi-agent
  workspace architecture (v2.2) with Hybrid .agents/rules/ safety layer, 11
  verbatim templates, full 21-placeholder dictionary, clean FULL/LEAN tier
  adaptation, define_subagent blueprints, Plan-First Day-0 confirmation,
  Stage-0 non-empty folder backup, post-bootstrap root archival, real SHA-256
  archive verification, and automated workspace verification. Use when
  initializing a new project workspace, setting up multi-agent governance, or
  extending workspace roles across any domain.
---

# Workspace Governance & Multi-Agent Bootstrap Skill (`v2.2`)

Establishes a **disk-first, zero-context-loss** workspace where any fresh chat or subagent resumes immediately without relying on chat history. **100% domain-agnostic** (marketing, design, software, research, operations, content, etc.) and powered by **`11` verbatim templates** + **Hybrid `.agents/rules/`** so zero governance safeguards are dropped on Day 0.

## 1. Two Consistent Governance Tiers (`FULL` vs. `LEAN`)

| Tier | Best For | Files in `04_prompts/` | Exact Tier-Specific Placeholder Values (`0` Phantom References) |
|---|---|---|---|
| **`FULL`** | Complex / multi-phase projects | `00`, `01`, `02`, `03`, `04` + `PROMPT_CRAFTING_STANDARDS.md` | `{{ROLES_SUMMARY_LINE}}` = `فاحص الجودة (02) قرائي تماماً على الإنتاج ووحده يرقّي العيب إلى VERIFIED_CLOSED؛ ومهندس المعالجة (03) يوسم FIXED_PENDING_RETEST فقط؛ والمراجع الخبير (04) يعمل بمرحلتين مفصولتين ببوابة ask_question.` <br> `{{WORKFLOW_PIPELINE_LINE}}` = `بناء (01) ← فحص مستقل Zero Trust (02) + متصفح جذري ← معالجة (03 إن لزم) ← فحص تفاضلي (02 حتى PASS) ← مراجعة الخبير (04 مرحلة 1) ← بوابة ask_question ← تطبيق المُجاز (04 مرحلة 2) ← فحص خاطف (02) ← اعتماد المستخدم.` <br> `{{ROLES_BOOT_ENUM}}` = `المنسّق المركزي (00)، أو منفّذ مسار (01)، أو فاحص جودة مستقل Zero Trust (02)، أو مهندس معالجة (03)، أو مراجع خبير بالمجال بمرحلتين (04)` <br> `{{LEAN_REMEDIATION_CLAUSE}}` = *(empty)* <br> `{{LEAN_QA_EXTRA_OUTPUT}}` = *(empty)* |
| **`LEAN`** | Focused sprints / small creative projects | `00`, `01`, `02` + `PROMPT_CRAFTING_STANDARDS.md` (**NO `03` or `04`**) | `{{ROLES_SUMMARY_LINE}}` = `فاحص الجودة والمراجع (02) قرائي تماماً على الإنتاج ووحده يرقّي العيب إلى VERIFIED_CLOSED، ويعرض التوصيات التحسينية عبر بوابة ask_question قبل تطبيقها بواسطة المنفّذ (01).` <br> `{{WORKFLOW_PIPELINE_LINE}}` = `بناء/معالجة (01) ← فحص مستقل ومراجعة خبيرية Zero Trust (02) + متصفح جذري ← بوابة ask_question عند وجود توصيات تحسينية ← إصلاح/تطبيق المُجاز عبر (01 بوسم FIXED_PENDING_RETEST فقط) ← إعادة فحص تفاضلي (02 حتى PASS) ← اعتماد المستخدم.` <br> `{{ROLES_BOOT_ENUM}}` = `المنسّق المركزي (00)، أو منفّذ/مُصلِح مسار (01)، أو فاحص جودة ومراجع مستقل Zero Trust (02)` <br> `{{LEAN_REMEDIATION_CLAUSE}}` = `  6. عند معالجة عيوب QA في المستوى الرشيق LEAN، حدّث حالة العيب في QA_DEFECTS_INDEX.md إلى FIXED_PENDING_RETEST فقط ويُحظر ترقيته إلى VERIFIED_CLOSED.` <br> `{{LEAN_QA_EXTRA_OUTPUT}}` = ` + سجل التوصيات 06_reports/expert_review/REV_INDEX.md` |

### Complete Project-Level Placeholders Dictionary (`21/21` Covered)
Fill these remaining `16` placeholders from the user's Day-0 inputs & approved blueprint (so ZERO `{{...}}` survive):
- Project identity: `{{PROJECT_NAME}}`, `{{PROJECT_DOMAIN}}`, `{{PROJECT_OBJECTIVE}}`, `{{GOVERNANCE_TIER}}` (`FULL` or `LEAN`), `{{INIT_DATE}}` (`YYYY-MM-DD`).
- Workstreams & gate: `{{PHASE_WALL_SCOPE}}`, `{{WORKSTREAM_1_NAME}}`, `{{WORKSTREAM_1_SCOPE}}`, `{{WORKSTREAM_2_NAME}}`, `{{WORKSTREAM_2_SCOPE}}` *(add rows if 3+ workstreams)*.
- Domain review criteria (`04` in `FULL`): `{{DOMAIN_QUALITY_STANDARD}}`, `{{REVIEW_AXIS_1}}`, `{{REVIEW_AXIS_2}}`, `{{REVIEW_AXIS_3}}`, `{{REVIEW_AXIS_4}}`, `{{REVIEW_AXIS_5}}`.

## 2. Hybrid `.agents/rules/` Architecture (Zero Duplication With `AGENTS.md`)
- `.agents/rules/00-day0-safety.md` provides a lightweight (`< 1 KB`) pre-Day-0 safety shield BEFORE `AGENTS.md` exists and defers to `AGENTS.md` once initialized.
- Keep root `AGENTS.md` as the single `always_on` constitution (`< 12,000` B). Place optional **domain-specific conditional rules** (e.g., brand voice, design tokens, coding style) inside `.agents/rules/<domain-rule>.md` with `trigger: model_decision` so `AGENTS.md` never bloats.

## 3. Verbatim Templates & References (`11` Templates — NEVER Re-Invent)
1. Read [architecture_blueprint.md](./references/architecture_blueprint.md) and [multi_agent_protocols.md](./references/multi_agent_protocols.md).
2. **Instantiate ALL `11` files from `./templates/`** (replace every `{{...}}`; translate cleanly if user selected English while keeping `LOCKED`/`OPEN_BY_USER` and canonical tokens checked by `verify_workspace.py`):
   - [AGENTS.template.md](./templates/AGENTS.template.md) → `AGENTS.md`
   - [HANDOFF.template.md](./templates/HANDOFF.template.md) → `HANDOFF.md`
   - [BOOT_MESSAGE.template.md](./templates/BOOT_MESSAGE.template.md) → `07_handoff/BOOT_MESSAGE.md`
   - [ORCHESTRATOR_PROTOCOL.template.md](./templates/ORCHESTRATOR_PROTOCOL.template.md) → `07_handoff/ORCHESTRATOR_PROTOCOL.md`
   - [SESSION_TRANSITION_PROTOCOL.template.md](./templates/SESSION_TRANSITION_PROTOCOL.template.md) → `07_handoff/SESSION_TRANSITION_PROTOCOL.md` *(zero YAML frontmatter!)*
   - [PROMPT_CRAFTING_STANDARDS.template.md](./templates/PROMPT_CRAFTING_STANDARDS.template.md) → `04_prompts/PROMPT_CRAFTING_STANDARDS.md`
   - [00_central_orchestrator.template.md](./templates/00_central_orchestrator.template.md) → `04_prompts/00_central_orchestrator.md`
   - [01_workstream_builder.template.md](./templates/01_workstream_builder.template.md) → `04_prompts/01_workstream_builder.md`
   - [02_zero_trust_qa.template.md](./templates/02_zero_trust_qa.template.md) → `04_prompts/02_zero_trust_qa.md`
   - *(In `FULL` tier only)* [03_remediation_engineer.template.md](./templates/03_remediation_engineer.template.md) → `04_prompts/03_remediation_engineer.md`
   - *(In `FULL` tier only)* [04_domain_expert_review.template.md](./templates/04_domain_expert_review.template.md) → `04_prompts/04_domain_expert_review.md`
3. Copy [verify_workspace_template.py](./scripts/verify_workspace_template.py) → `05_tools/verify_workspace.py`.

## 4. Day-0 Execution Sequence (Plan-First, Non-Destructive, Clean Root)
1. **Step 0 — Read-Only Inspection & Graceful Tool Check:** Check existing files, `git`, and `python` (offer Graceful Degradation via `ask_question` if `python`/`git` is missing). Plan `Stage-0 Backup` (`99_archive/stage0_backup/`) if folder is non-empty.
2. **Step 1 — Plan-First Blueprint Gate:** Show 1-screen Day-0 Blueprint and confirm via `ask_question` (unless auto-approved).
3. **Step 2 — Materialize & Archive Root Kit Files:** Create all 8 directories, instantiate all templates with `0` leftover `{{...}}`, and if the kit's root files (`BOOTSTRAP_PROMPT.md`, `README_BOOTSTRAP_KIT.md`, `README.md`, or kit `LICENSE`) were unzipped/cloned at root, move them non-destructively into `99_archive/bootstrap_origin/` with real `SHA-256` rows in `99_archive/INDEX.md` (keeping `.agents/` active at root and preserving the kit's license record).
4. **Step 3 — Verify → Commit → Post-Commit Clean Proof:**
   - Run `python -B 05_tools/verify_workspace.py` (writes `06_reports/WORKSPACE_VERIFICATION.md`, exits `0`).
   - Commit locally (`chore(bootstrap): initialize zero-context-loss multi-agent workspace (kit v2.2)`) without `git push`.
   - Run `python -B 05_tools/verify_workspace.py --dry-run --require-clean-git` to prove `git=CLEAN` and `ALL CHECKS PASSED`, deliver the Day-0 Readiness Certificate with clickable links, and **STOP**.
