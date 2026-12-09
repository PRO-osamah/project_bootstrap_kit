# مرجع البنية المعمارية وخارطة التوثيق العالمية (`architecture_blueprint.md` — `v2.2`)

> هذا المرجع محايد تماماً تجاه مجال المشروع؛ يُكيَّف لأي نوع مشروع (تسويق، تصميم، برمجة، تشغيل، أبحاث، محتوى، إلخ) مع الحفاظ الكامل على بنية الذاكرة على القرص ومنع فقدان السياق.

---

## 1. الهيكل الموحّد للمجلدات الثمانية (`Universal 8-Folder Topology`)

```text
<project-root>/
├── AGENTS.md                           # دليل الدخول السريع التلقائي (< 12,000 بايت، صفر @[...])
├── HANDOFF.md                          # مصدر الحقيقة الحي لحالة المشروع، الجدار المرحلي، والقرارات، وKit Version
├── .gitignore                          # استبعاد __pycache__، .DS_Store، ملفات النظام المؤقتة فقط
├── .agents/
│   ├── rules/                          # [النموذج الهجين] درع ما قبل اليوم صفر + قواعد المجال الشرطية لاحقاً
│   │   └── 00-day0-safety.md           # حماية المجلد قبل إنشاء AGENTS.md دون تكراره
│   └── skills/
│       ├── workspace-governance-bootstrap/   # مهارة التأسيس والحوكمة (11 قالباً حرفياً + scripts/)
│       ├── session-transition-manager/       # مهارة التهيئة والتجميد بـ 3 أوضاع
│       ├── role-prompt-architect/            # مهارة صياغة مطالبات الأدوار الداخلية في 04_prompts/
│       └── prompt-master/                    # مهارة صياغة مطالبات أدوات الذكاء الاصطناعي الخارجية (نسخة كاملة)
├── 01_sources/                         # [قراءة فقط دائماً — بيانات خاملة] المدخلات الخام والمراجع
│   └── INDEX.md                        # فهرس المدخلات الخام مع بصمات SHA-256
├── 02_deliverables/                    # المخرجات الفعلية النقية مقسّمة حسب المراحل/المسارات (صفر Meta-Work)
│   └── INDEX.md                        # خريطة مقروءة بشرياً للمخرجات وحالة اعتماد كل مسار
├── 03_templates/                       # مواصفات الجودة، القوالب القابلة لإعادة الاستخدام، ومعايير القبول
│   └── OUTPUT_SPECIFICATION.md         # المعيار الموحّد لما يجب أن يتوافر في كل مخرج
├── 04_prompts/                         # المطالبات الرسمية الحرفية للأدوار (FULL: 00..04 | LEAN: 00..02)
│   ├── INDEX.md
│   ├── PROMPT_CRAFTING_STANDARDS.md
│   ├── 00_central_orchestrator.md
│   ├── 01_workstream_builder.md
│   ├── 02_zero_trust_qa.md
│   ├── 03_remediation_engineer.md      # [في مستوى FULL فقط]
│   └── 04_domain_expert_review.md      # [في مستوى FULL فقط]
├── 05_tools/                           # أدوات التحقق الآلي والتوليد المساعدة
│   ├── INDEX.md
│   └── verify_workspace.py             # الفاحص الآلي الشامل v2.1 (SHA-256 حقيقي + كشف {{PLACEHOLDER}})
├── 06_reports/                         # السجلات التراكمية الدائمة
│   ├── INDEX.md
│   ├── qa_ledger/
│   │   ├── qa_state.json               # ذاكرة الفحص التفاضلي بـ SHA-256 وزوايا الفحص tested_angles
│   │   ├── QA_DEFECTS_INDEX.md         # فهرس العيوب الدائم (QA-001..)
│   │   └── runs/                       # تقارير الجولات QA_RUN_<NNN>_<SCOPE>.md
│   └── expert_review/
│       ├── REV_INDEX.md                # سجل التوصيات النوعية الدائم (REV-001..)
│       └── runs/                       # تقارير المراجعات REV_RUN_<NNN>_<SCOPE>.md
├── 07_handoff/                         # بروتوكولات التشغيل والذاكرة التنفيذية الحية
│   ├── INDEX.md
│   ├── BOOT_MESSAGE.md                 # رسالة الإقلاع الحرفية (4 أقسام ≤ 250 كلمة، قراءة فقط)
│   ├── ORCHESTRATOR_PROTOCOL.md        # ميثاق التنسيق المركزي وبروتوكول الخطوتين والمتصفح
│   ├── SESSION_TRANSITION_PROTOCOL.md  # بروتوكول التهيئة والتجميد بـ 3 أوضاع (صفر YAML frontmatter)
│   ├── EXECUTION_TRACKER.md            # المتتبع الحي للمراحل، الالتزامات، وجولات QA/Review
│   └── DECISIONS_LOG.md                # سجل القرارات الحاكمة الدائم (D-01..D-NN)
└── 99_archive/                         # الأرشيف غير الإتلافي (ممنوع الحذف مطلقاً)
    ├── INDEX.md                        # سجل الأرشفة الإلزامي بالحجم وبصمة SHA-256 الحقيقية
    ├── bootstrap_origin/               # أرشفة BOOTSTRAP_PROMPT.md وREADME_BOOTSTRAP_KIT.md بعد اليوم صفر
    ├── stage0_backup/                  # نسخة احتياطية للملفات الخام قبل تنظيم مجلد غير فارغ
    └── pre_compact_conversations/      # النسخ الاحتياطية المضغوطة أو ملخصات الجلسات قبل /compact
```

---

## 2. قواعد التكييف المحايد للمجال واللغة (`Domain & Language Adaptation`)
1. **المسارات داخل `02_deliverables/`:** تُصمَّم بحسب طبيعة المشروع (تسويق، تصميم، برمجة، أبحاث، عمليات...) مع الحفاظ التام على بقية الهيكل الحوكمي.
2. **المشاريع باللغة الإنجليزية:** عند اختيار الإنجليزية، تُترجم نصوص القوالب الحرفية بدقة مع الإبقاء على `100%` من قيود الحوكمة، وسطر `Phase Gate Status: LOCKED`, والرموز الحاكمة (`99_archive/`, `01_sources/`, `02_deliverables/`, `HANDOFF.md`, `BOOT_MESSAGE.md`, `ask_question`, `git push`, `VERIFIED_CLOSED`, `FIXED_PENDING_RETEST`, `tempfile`, `SHA-256`, `Explicit Activation`, `Read-Only`).
3. **قاعدة منع المتغيرات والمسارات الوهمية:** يُحظر ترك أي `{{PLACEHOLDER}}` غير مستبدل أو أي مسار ملف غير منشأ بعد داخل `` `...` `` أو روابط Markdown، لأن `05_tools/verify_workspace.py` يرفضها برمجياً (`rc=1`).
