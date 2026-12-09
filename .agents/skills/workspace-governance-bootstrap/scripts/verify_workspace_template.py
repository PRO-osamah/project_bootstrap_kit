"""Universal Workspace Governance & Handoff Integrity Verifier v2.2 (`05_tools/verify_workspace.py`).

100% domain-agnostic, Python stdlib only (no external packages required).
Hardened Meta-QA Verification Suite:
  1. Required 8-folder skeleton + core files + `.gitignore` + `05_tools/verify_workspace.py` (`FULL` & `LEAN`).
  2. `AGENTS.md` byte budget (< 12,000 bytes UTF-8) & zero `@[...](...)` inclusion syntax.
  3. Substantive content & mandatory anchor-token verification across ALL critical governance files (AR/EN).
  4. Leftover `{{PLACEHOLDER}}` leak detector & zero YAML frontmatter leaked into `07_handoff/`.
  5. `LEAN`-tier phantom role guard across `AGENTS.md`, `00_central_orchestrator.md`,
     `ORCHESTRATOR_PROTOCOL.md`, `BOOT_MESSAGE.md`, and `04_prompts/INDEX.md`.
  6. Phase Hard Wall canonical status parser in `HANDOFF.md` (`LOCKED` vs `OPEN_BY_USER`).
  7. Dual link audit (code-fence aware): BOTH backticked repo paths AND Markdown `[label](path)` links.
  8. Real cryptographic `SHA-256` archive verification on every file in `99_archive/`.
  9. `.agents/skills/*/SKILL.md` YAML frontmatter AND `.agents/rules/*.md` budget/syntax integrity.
 10. `06_reports/qa_ledger/qa_state.json` schema & strict value-type integrity (`dict`/`list`).
 11. Workspace-wide secret/credential leak scan + path-length (`MAX_PATH < 250`) guard.
 12. Optional `--check-git` and strict `--require-clean-git` repository hygiene verification.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

REQUIRED_DIRS = (
    '01_sources',
    '02_deliverables',
    '03_templates',
    '04_prompts',
    '05_tools',
    '06_reports',
    '06_reports/qa_ledger',
    '06_reports/qa_ledger/runs',
    '06_reports/expert_review',
    '06_reports/expert_review/runs',
    '07_handoff',
    '99_archive',
)

COMMON_REQUIRED_FILES = (
    '.gitignore',
    'AGENTS.md',
    'HANDOFF.md',
    '01_sources/INDEX.md',
    '02_deliverables/INDEX.md',
    '03_templates/OUTPUT_SPECIFICATION.md',
    '04_prompts/INDEX.md',
    '04_prompts/PROMPT_CRAFTING_STANDARDS.md',
    '04_prompts/00_central_orchestrator.md',
    '04_prompts/01_workstream_builder.md',
    '04_prompts/02_zero_trust_qa.md',
    '05_tools/INDEX.md',
    '05_tools/verify_workspace.py',
    '06_reports/INDEX.md',
    '06_reports/qa_ledger/qa_state.json',
    '06_reports/qa_ledger/QA_DEFECTS_INDEX.md',
    '06_reports/expert_review/REV_INDEX.md',
    '07_handoff/INDEX.md',
    '07_handoff/BOOT_MESSAGE.md',
    '07_handoff/ORCHESTRATOR_PROTOCOL.md',
    '07_handoff/SESSION_TRANSITION_PROTOCOL.md',
    '07_handoff/EXECUTION_TRACKER.md',
    '07_handoff/DECISIONS_LOG.md',
    '99_archive/INDEX.md',
)

FULL_ONLY_FILES = (
    '04_prompts/03_remediation_engineer.md',
    '04_prompts/04_domain_expert_review.md',
)

SUBSTANTIVE_RULES: dict[str, tuple[int, tuple[tuple[str, ...], ...]]] = {
    'AGENTS.md': (400, (('99_archive/',), ('01_sources/',), ('HANDOFF.md',))),
    'HANDOFF.md': (300, (('الجدار المرحلي', 'Phase Gate'), ('07_handoff/', 'DECISIONS_LOG.md'))),
    '07_handoff/BOOT_MESSAGE.md': (400, (('قراءة فقط', 'Read-Only', 'read-only'), ('AGENTS.md',), ('HANDOFF.md',))),
    '07_handoff/ORCHESTRATOR_PROTOCOL.md': (
        400,
        (('BOOT_MESSAGE.md',), ('inherit',), ('ask_question',)),
    ),
    '07_handoff/SESSION_TRANSITION_PROTOCOL.md': (
        500,
        (('بطلب صريح', 'Explicit Activation'), ('/compact',), ('SHA-256',)),
    ),
    '04_prompts/00_central_orchestrator.md': (
        500,
        (('BOOT_MESSAGE.md',), ('ask_question',), ('git push',)),
    ),
    '04_prompts/01_workstream_builder.md': (
        400,
        (('01_sources/',), ('02_deliverables/',), ('99_archive/',)),
    ),
    '04_prompts/02_zero_trust_qa.md': (
        500,
        (('Hard Read-Only', 'قراءة فقط', 'ممنوع التعديل'), ('VERIFIED_CLOSED',), ('tempfile',)),
    ),
    '04_prompts/03_remediation_engineer.md': (
        400,
        (('FIXED_PENDING_RETEST',), ('VERIFIED_CLOSED',), ('99_archive/',)),
    ),
    '04_prompts/04_domain_expert_review.md': (
        400,
        (('ask_question', 'بوابة', 'Approval Gate'), ('REV-', 'REV_INDEX.md')),
    ),
}

PATH_PREFIXES = (
    '01_sources/',
    '02_deliverables/',
    '03_templates/',
    '04_prompts/',
    '05_tools/',
    '06_reports/',
    '07_handoff/',
    '99_archive/',
    '.agents/',
)

TEXT_SCAN_EXTS = {
    '.md', '.txt', '.json', '.yaml', '.yml', '.py', '.js', '.ts', '.tsx',
    '.jsx', '.html', '.css', '.csv', '.toml', '.ini', '.env', '.sh', '.ps1',
}

SECRET_PATTERNS = (
    re.compile(r'AIza[0-9A-Za-z\-_]{35}'),
    re.compile(r'sk-[A-Za-z0-9]{20,}'),
    re.compile(r'ghp_[A-Za-z0-9]{36}'),
    re.compile(r'AKIA[0-9A-Z]{16}'),
    re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
)

PLACEHOLDER_RE = re.compile(r'\{\{[A-Z0-9_]+\}\}')


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest().lower()


def detect_tier(handoff_text: str, agents_text: str) -> str:
    pat = re.compile(
        r'^\s*-\s*\*\*(?:مستوى الحوكمة[^:]*|Governance Tier[^:]*):\*\*\s*`?(FULL|LEAN)`?\b',
        re.M | re.I,
    )
    for src in (handoff_text, agents_text):
        m = pat.search(src)
        if m:
            return m.group(1).lower()
    return 'full'


def parse_phase_wall(handoff_text: str) -> tuple[str, str]:
    m = re.search(r'^\s*-\s*\*\*حالة الجدار المرحلي[^:]*:\*\*\s*(.+)$', handoff_text, re.M)
    if not m:
        m = re.search(r'^\s*-\s*\*\*Phase Gate Status[^:]*:\*\*\s*(.+)$', handoff_text, re.M | re.I)
    if not m:
        return 'MISSING', ''
    val = m.group(1).strip()
    upper_val = val.upper()
    is_open = ('OPEN_BY_USER' in upper_val) or ('مفتوح ومعتمد بإقرار المستخدم الصريح' in val)
    is_locked = ('LOCKED' in upper_val) or ('مقفل' in val)
    if is_open and not is_locked:
        return 'OPEN_BY_USER', val
    if is_locked:
        return 'LOCKED', val
    return 'MISSING', val


def strip_non_text_code_fences(md_text: str) -> str:
    out_lines: list[str] = []
    in_code_fence = False
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith('```'):
            if not in_code_fence:
                lang = s[3:].strip().lower()
                if lang not in ('', 'text', 'txt', 'markdown', 'md'):
                    in_code_fence = True
                    continue
            else:
                in_code_fence = False
                continue
        if not in_code_fence:
            out_lines.append(line)
    return '\n'.join(out_lines)


def is_placeholder_path(token: str) -> bool:
    return any(ch in token for ch in ('<', '>', '*', '{', '}', '...', '|', ' '))


def extract_backtick_repo_paths(md_text: str) -> list[str]:
    clean = strip_non_text_code_fences(md_text)
    found: list[str] = []
    for raw in re.findall(r'`([^`\n]+)`', clean):
        token = raw.strip()
        if not token.startswith(PATH_PREFIXES) or is_placeholder_path(token):
            continue
        found.append(token.split('#', 1)[0])
    return found


def extract_markdown_rel_links(md_text: str) -> list[str]:
    clean = strip_non_text_code_fences(md_text)
    found: list[str] = []
    for raw_target in re.findall(r'\[[^\]]+\]\(([^)\n]+)\)', clean):
        target = raw_target.strip().strip('<>').split(' ', 1)[0]
        if not target or target.startswith(('#', 'http://', 'https://', 'mailto:', 'file://', 'tel:')):
            continue
        target = target.split('#', 1)[0].split('?', 1)[0]
        if not target or is_placeholder_path(target):
            continue
        found.append(target)
    return found


def check_skills(failures: list[str]) -> int:
    skills_root = ROOT / '.agents' / 'skills'
    if not skills_root.exists():
        return 0
    count = 0
    for skill_md in sorted(skills_root.glob('*/SKILL.md')):
        count += 1
        txt = skill_md.read_text('utf-8')
        if not txt.startswith('---'):
            failures.append(f'Skill missing YAML frontmatter: {skill_md.relative_to(ROOT).as_posix()}')
            continue
        parts = txt.split('---', 2)
        if len(parts) < 3:
            failures.append(f'Skill malformed YAML frontmatter: {skill_md.relative_to(ROOT).as_posix()}')
            continue
        fm = parts[1]
        if not re.search(r'^\s*name:\s*\S+', fm, re.M):
            failures.append(f'Skill frontmatter missing name: {skill_md.relative_to(ROOT).as_posix()}')
        if not re.search(r'^\s*description:\s*\S+', fm, re.M):
            failures.append(f'Skill frontmatter missing description: {skill_md.relative_to(ROOT).as_posix()}')
    return count


def check_rules(failures: list[str]) -> int:
    """Validate optional Hybrid `.agents/rules/*.md` files (< 12,000 B UTF-8, zero @[...] inclusions)."""
    rules_root = ROOT / '.agents' / 'rules'
    if not rules_root.is_dir():
        return 0
    count = 0
    for rule_md in sorted(rules_root.glob('*.md')):
        count += 1
        r_bytes = rule_md.stat().st_size
        r_txt = rule_md.read_text('utf-8')
        rel = rule_md.relative_to(ROOT).as_posix()
        if r_bytes >= 12000:
            failures.append(f'Rule file exceeds 12,000 bytes budget: {rel} ({r_bytes} B)')
        at_refs = re.findall(r'@\[[^\]]+\]\([^)]+\)', r_txt)
        if at_refs:
            failures.append(f'Rule file contains forbidden @[...] inclusion syntax: {rel} ({at_refs})')
    return count


def check_archive_integrity(failures: list[str]) -> tuple[int, int]:
    arch_root = ROOT / '99_archive'
    idx_p = arch_root / 'INDEX.md'
    if not arch_root.is_dir() or not idx_p.is_file():
        return 0, 0
    idx_lines = idx_p.read_text('utf-8').splitlines()
    archived_files = [
        p for p in sorted(arch_root.rglob('*'))
        if p.is_file() and p != idx_p and p.name != '.gitkeep'
    ]
    bad_cnt = 0
    for f in archived_files:
        rel_full = f.relative_to(ROOT).as_posix()
        rel_sub = f.relative_to(arch_root).as_posix()
        actual_sha = sha256_file(f)
        matched_exact = False
        path_found = False
        for line in idx_lines:
            if rel_full in line or rel_sub in line:
                path_found = True
                if actual_sha in line.lower():
                    matched_exact = True
                    break
        if not matched_exact:
            bad_cnt += 1
            if path_found:
                failures.append(
                    f'Archive SHA-256 mismatch (tampered or stale hash) in 99_archive/INDEX.md for {rel_full}: '
                    f'expected {actual_sha}'
                )
            else:
                failures.append(f'Archived file missing path+SHA-256 row in 99_archive/INDEX.md: {rel_full}')
    return len(archived_files), bad_cnt


def scan_workspace_secrets_and_paths(failures: list[str], max_path_len: int) -> tuple[int, int]:
    scanned = 0
    long_paths: list[str] = []
    secret_hits: list[str] = []
    skip_dirs = {'.git', '99_archive', '__pycache__', 'node_modules', '.venv', 'venv'}
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(ROOT).parts
        if any(part in skip_dirs for part in rel_parts):
            continue
        if max_path_len > 0 and len(str(p)) >= max_path_len:
            long_paths.append(f'{p.relative_to(ROOT).as_posix()} ({len(str(p))} chars)')
        if p.suffix.lower() not in TEXT_SCAN_EXTS and p.name not in ('.env', '.gitignore'):
            continue
        if p.resolve() == pathlib.Path(__file__).resolve():
            continue
        scanned += 1
        try:
            content = p.read_text('utf-8', errors='ignore')
        except OSError:
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(content):
                secret_hits.append(p.relative_to(ROOT).as_posix())
                break
    if secret_hits:
        failures.append(f'Potential secret detected in ({len(secret_hits)}): ' + ', '.join(secret_hits[:10]))
    if long_paths:
        failures.append(f'Windows MAX_PATH risk (>={max_path_len} chars) in ({len(long_paths)}): ' + ', '.join(long_paths[:5]))
    return scanned, len(long_paths)


def check_git_state(failures: list[str], require_clean: bool = False) -> str:
    if not (ROOT / '.git').exists():
        failures.append('Git repository not initialized (.git directory missing)')
        return 'NO_GIT'
    try:
        res = subprocess.run(
            ['git', 'status', '--short'],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if res.returncode != 0:
            failures.append(f'git status failed: {res.stderr.strip()}')
            return 'GIT_ERR'
        dirty = [ln for ln in res.stdout.splitlines() if ln.strip()]
        if dirty and require_clean:
            failures.append(f'Git working tree is not clean ({len(dirty)} uncommitted changes)')
        return 'CLEAN' if not dirty else f'DIRTY({len(dirty)})'
    except OSError as exc:
        failures.append(f'git executable unavailable: {exc}')
        return 'GIT_MISSING'


def main() -> int:
    parser = argparse.ArgumentParser(description='Universal workspace governance verifier v2.2.')
    parser.add_argument(
        '--tier',
        choices=('auto', 'full', 'lean'),
        default='auto',
        help='Governance tier to enforce (default: auto-detect from HANDOFF.md/AGENTS.md).',
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Verify without writing 06_reports/WORKSPACE_VERIFICATION.md.',
    )
    parser.add_argument(
        '--check-git',
        action='store_true',
        help='Verify Git repository initialization and report working tree status.',
    )
    parser.add_argument(
        '--require-clean-git',
        action='store_true',
        help='Enforce Git initialization AND zero uncommitted/untracked files (fails if dirty).',
    )
    parser.add_argument(
        '--max-path',
        type=int,
        default=250,
        help='Maximum safe path length in characters (default: 250 for Windows safety; 0 disables).',
    )
    args = parser.parse_args()

    failures: list[str] = []

    agents_p = ROOT / 'AGENTS.md'
    handoff_p = ROOT / 'HANDOFF.md'
    agents_txt = agents_p.read_text('utf-8') if agents_p.is_file() else ''
    handoff_txt = handoff_p.read_text('utf-8') if handoff_p.is_file() else ''

    tier = detect_tier(handoff_txt, agents_txt) if args.tier == 'auto' else args.tier
    required_files = list(COMMON_REQUIRED_FILES) + (list(FULL_ONLY_FILES) if tier == 'full' else [])

    # 1. Required directories & files
    for rel_d in REQUIRED_DIRS:
        if not (ROOT / rel_d).is_dir():
            failures.append(f'Missing required directory: {rel_d}')
    for rel_f in required_files:
        if not (ROOT / rel_f).is_file():
            failures.append(f'Missing required file ({tier}): {rel_f}')

    # 2. AGENTS.md byte budget (< 12,000 bytes UTF-8) & zero @[...]
    agents_bytes = agents_p.stat().st_size if agents_p.is_file() else 0
    if agents_p.is_file():
        at_refs = re.findall(r'@\[[^\]]+\]\([^)]+\)', agents_txt)
        if agents_bytes >= 12000:
            failures.append(f'AGENTS.md exceeds 12,000 bytes budget: {agents_bytes} B')
        if at_refs:
            failures.append(f'AGENTS.md contains forbidden @[...] inclusion syntax: {at_refs}')

    # 3. Substantive content & mandatory anchor tokens
    for rel_f, (min_bytes, token_groups) in SUBSTANTIVE_RULES.items():
        if rel_f not in required_files:
            continue
        fp = ROOT / rel_f
        if not fp.is_file():
            continue
        f_bytes = fp.stat().st_size
        if f_bytes < min_bytes:
            failures.append(f'Stub/too-short governance file: {rel_f} ({f_bytes} B < {min_bytes} B)')
            continue
        ftxt = fp.read_text('utf-8')
        for group in token_groups:
            if not any(tok in ftxt for tok in group):
                failures.append(f'Missing mandatory governance anchor in {rel_f}: expected one of {group}')

    # 4. Leftover {{PLACEHOLDER}} leak detector & YAML frontmatter leak guard in 07_handoff/
    placeholder_leaks: list[str] = []
    for rel_f in required_files:
        if not rel_f.endswith('.md'):
            continue
        fp = ROOT / rel_f
        if not fp.is_file():
            continue
        ftxt = fp.read_text('utf-8')
        leaks = sorted(set(PLACEHOLDER_RE.findall(ftxt)))
        if leaks:
            placeholder_leaks.append(f'{rel_f}: {leaks}')
        if rel_f.startswith('07_handoff/') and ftxt.startswith('---\n'):
            failures.append(f'Skill YAML frontmatter leaked into handoff doc: {rel_f}')
    if placeholder_leaks:
        failures.append('Unreplaced template placeholders detected: ' + '; '.join(placeholder_leaks[:10]))

    # 5. LEAN-tier phantom role reference guard (expanded to BOOT_MESSAGE & 04_prompts/INDEX.md)
    if tier == 'lean':
        lean_check_files = (
            'AGENTS.md',
            '04_prompts/00_central_orchestrator.md',
            '04_prompts/INDEX.md',
            '07_handoff/ORCHESTRATOR_PROTOCOL.md',
            '07_handoff/BOOT_MESSAGE.md',
        )
        for rel_f in lean_check_files:
            fp = ROOT / rel_f
            if not fp.is_file():
                continue
            ftxt = fp.read_text('utf-8')
            for phantom in ('03_remediation_engineer.md', '04_domain_expert_review.md'):
                if phantom in ftxt:
                    failures.append(f'LEAN tier phantom role reference in {rel_f}: {phantom}')

    # 6. Phase Hard Wall check in HANDOFF.md
    wall_status = 'MISSING'
    if handoff_p.is_file():
        wall_status, _ = parse_phase_wall(handoff_txt)
        if wall_status == 'MISSING':
            failures.append('HANDOFF.md missing canonical Phase Gate / الجدار المرحلي status line')

    # 7. qa_state.json schema & strict value-type check
    qa_state_p = ROOT / '06_reports' / 'qa_ledger' / 'qa_state.json'
    if qa_state_p.is_file():
        try:
            qa_obj = json.loads(qa_state_p.read_text('utf-8'))
            if not isinstance(qa_obj, dict):
                failures.append('qa_state.json root must be a JSON object')
            else:
                for key in ('schema_version', 'features', 'tested_angles'):
                    if key not in qa_obj:
                        failures.append(f'qa_state.json missing required key: {key}')
                if 'features' in qa_obj and not isinstance(qa_obj['features'], dict):
                    failures.append('qa_state.json key "features" must be a JSON object (dict)')
                if 'tested_angles' in qa_obj and not isinstance(qa_obj['tested_angles'], list):
                    failures.append('qa_state.json key "tested_angles" must be a JSON array (list)')
        except json.JSONDecodeError as exc:
            failures.append(f'qa_state.json invalid JSON: {exc}')

    # 8. Workspace skills & Hybrid rules checks
    skills_count = check_skills(failures)
    rules_count = check_rules(failures)

    # 9. Dual link audit: backticked repo paths + Markdown [label](relative/path) links
    path_docs = [ROOT / p for p in required_files if p.endswith('.md') and (ROOT / p).is_file()]
    paths_checked = 0
    broken_paths: list[str] = []
    for doc in path_docs:
        txt = doc.read_text('utf-8')
        for rel in extract_backtick_repo_paths(txt):
            paths_checked += 1
            if not (ROOT / rel).exists():
                broken_paths.append(f'{doc.relative_to(ROOT).as_posix()} -> `{rel}`')
        for rel_link in extract_markdown_rel_links(txt):
            paths_checked += 1
            resolved = (doc.parent / rel_link).resolve()
            if not resolved.exists():
                broken_paths.append(f'{doc.relative_to(ROOT).as_posix()} -> ({rel_link})')
    if broken_paths:
        failures.append(f'Broken links/paths ({len(broken_paths)}): ' + '; '.join(broken_paths[:10]))

    # 10. Real cryptographic SHA-256 archive integrity
    archived_cnt, bad_arch_cnt = check_archive_integrity(failures)

    # 11. Workspace-wide secret scan & MAX_PATH guard
    scanned_cnt, long_path_cnt = scan_workspace_secrets_and_paths(failures, max_path_len=args.max_path)

    # 12. Optional Git check / strict clean-git check
    if args.check_git or args.require_clean_git:
        git_tag = check_git_state(failures, require_clean=args.require_clean_git)
    else:
        git_tag = 'SKIPPED'

    summary_line = (
        f'tier={tier.upper()} | AGENTS={agents_bytes}B | rules={rules_count} | skills={skills_count} | '
        f'placeholders={len(placeholder_leaks)} | paths_checked={paths_checked} | broken={len(broken_paths)} | '
        f'archive={archived_cnt}(bad={bad_arch_cnt}) | secrets_scanned={scanned_cnt} | '
        f'long_paths={long_path_cnt} | wall={wall_status} | git={git_tag}'
    )
    print(summary_line)

    if not args.dry_run:
        report_p = ROOT / '06_reports' / 'WORKSPACE_VERIFICATION.md'
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        status_txt = 'PASS' if not failures else 'FAIL'
        lines = [
            '# تقرير التحقق الآلي من سلامة مساحة العمل (`06_reports/WORKSPACE_VERIFICATION.md`)',
            '',
            f'- **التاريخ:** `{now}`',
            f'- **الحكم:** `{status_txt}`',
            f'- **الملخص:** `{summary_line}`',
            '',
        ]
        if failures:
            lines.append('## الأخطاء المرصودة')
            lines.extend([f'- {err}' for err in failures])
        else:
            lines.append('جميع فحوص الحوكمة والقواعد والمهارات والمتغيرات والروابط والأرشيف التشفيري والأسرار وجدار المرحلة ناجحة (`0` أخطاء).')
        report_p.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')

    if failures:
        for err in failures:
            print(f'[FAIL] {err}', file=sys.stderr)
        return 1

    print('VERIFY WORKSPACE: ALL CHECKS PASSED!')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
