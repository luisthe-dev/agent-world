#!/usr/bin/env python3
"""Check local Markdown links/anchors, routing parity, portability, contracts, and version policy."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

PINNED_FRAMEWORK = re.compile(
    r'\b(?:Laravel|NestJS|Next\.js|React|TypeScript|PHP|Dart|Flutter|Expo(?: SDK)?|'
    r'React Native|NativeWind|Reanimated|Riverpod|Node(?:\.js)?|PostgreSQL|'
    r'Tailwind(?: CSS)?|Prisma|TanStack Query|Expo Router)\s+v?\d+(?:\.\d+){0,2}(?:\+|/\d+(?:\.\d+){0,2})?\b',
    re.IGNORECASE,
)
PINNED_IMAGE = re.compile(
    r'\b(?:node|postgres|redis|php):\d+(?:\.\d+)*(?:-[a-z0-9.-]+)?\b',
    re.IGNORECASE,
)
HOST_PATH = re.compile(r'(?:/home/[A-Za-z0-9._-]+/|file:///)')

EXPECTED_SEVEN_SECTIONS = [
    '## 1. Mandatory directives',
    '## 2. Role, mandate, and boundaries',
    '## 3. Inputs and outputs',
    '## 4. Operating workflow and quality gates',
    '## 5. Definition of done',
    '## 6. References, tools, and skills',
    '## 7. Post-task review',
]


def extract_h2_headings(content: str) -> list[str]:
    """Return all H2 headings outside backtick (```) and tilde (~~~) fenced code blocks."""
    headings: list[str] = []
    in_fence = False
    fence_char = ''
    fence_len = 0

    for line in content.splitlines():
        stripped = line.lstrip()
        if not in_fence:
            m = re.match(r'^(`{3,}|~{3,})', stripped)
            if m:
                in_fence = True
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                continue
            if re.match(r'^##\s+', line):
                headings.append(line.strip())
        else:
            close_m = re.match(rf'^{re.escape(fence_char)}{{{fence_len},}}\s*$', stripped)
            if close_m:
                in_fence = False
                fence_char = ''
                fence_len = 0
    return headings


def validate_seven_section_headings(content: str, doc_label: str = '<doc>') -> list[str]:
    """Validate that content has exactly one of each of the 7 standard H2 headings in order."""
    actual = extract_h2_headings(content)
    errs: list[str] = []

    expected_set = set(EXPECTED_SEVEN_SECTIONS)
    counts: dict[str, int] = {}
    for h in actual:
        counts[h] = counts.get(h, 0) + 1

    for req in EXPECTED_SEVEN_SECTIONS:
        c = counts.get(req, 0)
        if c == 0:
            errs.append(f'{doc_label}: missing required H2 heading: {req}')
        elif c > 1:
            errs.append(f'{doc_label}: duplicate required H2 heading ({c}x): {req}')

    for h in actual:
        if h not in expected_set:
            errs.append(f'{doc_label}: unexpected extra H2 heading: {h}')

    if not errs and actual != EXPECTED_SEVEN_SECTIONS:
        errs.append(
            f'{doc_label}: H2 headings out of order; expected {EXPECTED_SEVEN_SECTIONS}, got {actual}'
        )
    return errs


def label(path: Path) -> Path:
    return path.relative_to(ROOT.parent)


def slugify(heading: str) -> str:
    slug = heading.strip().lower()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[\s]+', '-', slug)
    return slug


_anchor_cache: dict[Path, set[str]] = {}


def get_anchors(path: Path) -> set[str]:
    if path not in _anchor_cache:
        anchors: set[str] = set()
        for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
            match = re.match(r'^#{1,6}\s+(.*)', line)
            if match:
                anchors.add(slugify(match.group(1)))
        _anchor_cache[path] = anchors
    return _anchor_cache[path]


def run_audit() -> list[str]:
    errors: list[str] = []
    # Only reusable source belongs in this audit; private profiles and local
    # runtime reports may contain intentionally machine-specific context.
    markdown_files = [ROOT / name for name in ('AGENTS.md', 'PROJECT_INDEX.md', 'README.md') if (ROOT / name).is_file()]
    master_specs = set((ROOT / 'agents').glob('*_agent_md.md'))
    markdown_files.extend(sorted(master_specs))
    for directory in ('references', 'templates', 'agents-skills'):
        markdown_files.extend(path for path in (ROOT / directory).rglob('*.md') if '.git' not in path.parts and '__pycache__' not in path.parts)

    for md in markdown_files:
        if '.git' in md.parts:
            continue
        content = md.read_text(encoding='utf-8', errors='replace')
        lines = content.splitlines()
        for number, line in enumerate(lines, 1):
            if PINNED_FRAMEWORK.search(line) or PINNED_IMAGE.search(line):
                errors.append(
                    f'{label(md)}:{number}: hardcoded framework/package version; resolve it at implementation time'
                )

        is_master_spec = md in master_specs
        is_reference = 'references' in md.parts and md.is_relative_to(ROOT)
        if is_master_spec or is_reference:
            for number, line in enumerate(lines, 1):
                if HOST_PATH.search(line):
                    errors.append(
                        f'{label(md)}:{number}: host-specific path in prose; use portable placeholder or relative link'
                    )

        if is_master_spec:
            for required in ('**Owns:**', '**Collaborates on:**', '**Escalates:**'):
                if required not in content:
                    errors.append(f'{label(md)}: missing required role contract field: {required}')
            errors.extend(validate_seven_section_headings(content, str(label(md))))

        if md == ROOT / 'AGENTS.md':
            for number, line in enumerate(lines, 1):
                if line.lstrip().startswith('|'):
                    for target in re.findall(r'`(references/[^`]+\.md)`', line):
                        if not (ROOT / target).is_file():
                            errors.append(f'{label(md)}:{number}: missing routing reference: {target}')

        for target in re.findall(r'\]\(([^)]+)\)', content):
            if target.startswith(('http://', 'https://', 'mailto:')):
                continue
            if target.startswith('file:') or target.startswith('/'):
                errors.append(f'{label(md)}: nonportable local link: {target}')
                continue
            if target.startswith('#'):
                anchor = target[1:]
                if anchor and anchor not in get_anchors(md):
                    errors.append(f'{label(md)}: broken local anchor #{anchor}')
                continue
            file_part, _, anchor = target.partition('#')
            path = (md.parent / file_part).resolve()
            if not path.exists():
                errors.append(f'{label(md)}: missing link target: {target}')
            elif anchor and path.is_file() and path.suffix == '.md':
                if anchor not in get_anchors(path):
                    errors.append(f'{label(md)}: broken anchor #{anchor} in {target}')

    route_text = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
    index_text = (ROOT / 'PROJECT_INDEX.md').read_text(encoding='utf-8')

    for target in re.findall(r'\[`[^`]+`\]\(([^)]+)\)', route_text):
        if not (ROOT / target).exists():
            errors.append(f'AGENTS.md: missing routing target: {target}')

    for spec in sorted(master_specs):
        target = spec.relative_to(ROOT).as_posix()
        if f']({target})' not in route_text:
            errors.append(f'AGENTS.md: unrouted master specification: {target}')
        if f']({target})' not in index_text:
            errors.append(f'PROJECT_INDEX.md: unindexed master specification: {target}')

    return errors


if __name__ == '__main__':
    errs = run_audit()
    if errs:
        print('\n'.join(errs))
        raise SystemExit(1)
    print(
        'Documentation links, anchors, routing parity, portability, master-spec contracts, '
        'universal seven-section structure, and version policy are valid.'
    )
