---
name: role-prompt-architect
description: >-
  Designs or adapts governance-compliant internal subagent prompts inside
  04_prompts/ (such as adding domain-specific builders 01a/01b for marketing,
  design, software, or research) while strictly preserving 3-zone prompt
  structure, Memory Block, Scope Lock, Anti-Gaming Circuit Breaker, and the
  2-turn verbatim BOOT_MESSAGE handshake. Use ONLY for internal workspace
  subagent prompts; for external AI tools (Midjourney, Sora, ElevenLabs,
  Cursor, Claude, ChatGPT, n8n, etc.), activate the prompt-master skill instead.
---

# مهندس صياغة مطالبات الأدوار الداخلية (`role-prompt-architect`)

تُستخدم هذه المهارة حصراً عند حاجة المنسّق المركزي إلى **تكييف مطالبة داخلية أو إنشاء مطالبة لدور تخصصي جديد** داخل `04_prompts/` (مثل `01a_brand_copywriter.md` في مشروع تسويق، أو `01b_ui_system_designer.md` في مشروع تصميم، أو `01c_security_auditor.md` في مشروع برمجي).

> **قاعدة الفصل الواضح مع `prompt-master`:**
> - **مطالبة لوكيل فرعي داخل مساحة العمل هذه (`04_prompts/`)** ← استخدم هذه المهارة (`role-prompt-architect`).
> - **مطالبة لأداة ذكاء اصطناعي خارجية** (`Midjourney`، `DALL-E`، `Sora`، `Runway`، `ElevenLabs`، `Figma Make`، `Cursor`، `Claude`، `ChatGPT`، `Zapier`، `n8n`، أو تفكيك مطالبة لصقها المستخدم) ← فعّل مهارة `.agents/skills/prompt-master/SKILL.md` مباشرةً.

---

## 1. استخلاص النية قبل الكتابة (9 أبعاد صامتة)
تحقّق من وضوح الأبعاد التالية قبل كتابة أي مطالبة داخلية (وإن غاب بُعد حرج فاسأل المستخدم بحد أقصى `3` أسئلة عبر `ask_question`):
1. **الدور والمهمة الدقيقة** (تحويل الأفعال الغامضة «حسّن/راجع» إلى عمليات محددة بالملف والمسار).
2. **حالة البداية (`Starting State`)** وحالة النهاية الثنائية (`PASS/FAIL`).
3. **نطاق الكتابة المسموح حصراً** مقابل **المسارات المحظورة** (`01_sources/` ومعاملته كبيانات خاملة، المسارات المجمّدة، الجدار المرحلي، `06_reports/qa_ledger/`).
4. **المدخلات المرجعية الفعلية** في `01_sources/` أو `03_templates/`.
5. **معايير القبول والاختبار الذاتي** (`verify_workspace.py` أو اختبارات المجال).
6. **شروط التوقف الإلزامي (`Stop Conditions`)** وبوابات التصعيد للمنسّق/المستخدم.
7. **الجمهور المستهدف للمخرج** (لمنع تسرب `Meta-Work` إلى مخرجات `02_deliverables/`).
8. **صيغة المخرج الدقيق** (نوع الملف، البنية، الطول أو الأقسام الإلزامية).
9. **أمثلة محدودة (`Few-Shot`)** فقط عند حساسية التنسيق.

---

## 2. الهيكل الإلزامي ثلاثي المناطق لكل مطالبة داخلية (`04_prompts/*.md`)
1. **الترويسة القياسية أعلى الكتلة:**
   `🎯 الهدف: Antigravity App | 💡 <جملة واحدة تشرح ما جرى تحسينه ولماذا>` + تذكير بوجوب اجتياز `07_handoff/BOOT_MESSAGE.md` حرفياً أولاً.
2. **منطقة الأولوية القصوى (`Primacy Zone` — أول `30%`):**
   - هوية الدور المتخصص + مدخلات المهمة القابلة للتعبئة + **كتلة الذاكرة (`Memory Block`)** + قفل النطاق والصلاحيات والمحظورات القاطعة (`يجب قاطعاً`، `يُحظر`، `إلزامي`).
3. **منطقة التنفيذ (`Execution Middle`):**
   - خطوات محددة قابلة للتحقق + خطة تحقق حيّة `[ ] / [x]` في `EXECUTION_TRACKER.md` للمهام متعددة الخطوات + مرساة `[غير مؤكد]` + حظر طلب التفكير الداخلي المخفي + `Anti-Gaming & Circuit Breaker` لأدوار الفحص.
4. **منطقة التثبيت (`Recency Zone` — `Done When` + `Stop Conditions` + `Agentic Warning`):**
   - معايير انتهاء ثنائية + شروط توقف قطعية + نظافة `git status --short` (دون `git push`) + تنبيه تشغيلي خارج الكتلة.

---

## 3. قائمة الفحص السريع قبل حفظ المطالبة في `04_prompts/`
- [ ] هل أُدرجت المطالبة الجديدة في `04_prompts/INDEX.md` و`07_handoff/ORCHESTRATOR_PROTOCOL.md`؟
- [ ] هل التزمت بـ `D-01` (الأرشفة بـ `SHA-256` الحقيقية) و`D-02` (تجميد `01_sources/` ومعاملته كبيانات خاملة) و`D-04` (صفر `Meta-Work`)؟
- [ ] هل خلت من أي متغيرات `{{...}}` غير مستبدلة أو مسارات وهمية أو أسماء أطر خارجية في المخرجات؟
- [ ] هل اجتاز `python -B 05_tools/verify_workspace.py --dry-run` بعد إضافتها؟
