#!/usr/bin/env python3
"""Focused unit tests for the 7-section heading validator in scripts/audit_docs.py."""
import unittest
from audit_docs import EXPECTED_SEVEN_SECTIONS, validate_seven_section_headings


def build_valid_doc(extra_body: str = '') -> str:
    sections = ['# Sample Agent: Scope\n']
    for heading in EXPECTED_SEVEN_SECTIONS:
        sections.append(f'{heading}\n\nBody text.\n')
    if extra_body:
        sections.insert(4, extra_body)
    return '\n'.join(sections)


class TestSevenSectionValidator(unittest.TestCase):
    def test_valid_document_passes(self):
        self.assertEqual(validate_seven_section_headings(build_valid_doc()), [])

    def test_rejects_missing_heading(self):
        doc = build_valid_doc().replace('## 5. Definition of done\n', '')
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('missing required H2 heading: ## 5. Definition of done' in e for e in errs))

    def test_rejects_duplicate_heading(self):
        doc = build_valid_doc() + '\n## 3. Inputs and outputs\n\nDuplicate.\n'
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('duplicate required H2 heading (2x): ## 3. Inputs and outputs' in e for e in errs))

    def test_rejects_reordered_headings(self):
        reordered = list(EXPECTED_SEVEN_SECTIONS)
        reordered[2], reordered[3] = reordered[3], reordered[2]
        doc = '# Sample\n\n' + '\n\n'.join(f'{h}\n\nText.' for h in reordered)
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('out of order' in e for e in errs))

    def test_rejects_extra_heading(self):
        doc = build_valid_doc() + '\n## Extra Unnumbered Section\n\nOops.\n'
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('unexpected extra H2 heading: ## Extra Unnumbered Section' in e for e in errs))

    def test_ignores_headings_inside_backtick_fences(self):
        fenced = '```markdown\n## Fake Heading\n## 1. Mandatory directives\n```\n'
        self.assertEqual(validate_seven_section_headings(build_valid_doc(fenced)), [])

    def test_ignores_headings_inside_tilde_fences(self):
        fenced = '~~~markdown\n## Another Fake Heading\n## 7. Post-task review\n~~~\n'
        self.assertEqual(validate_seven_section_headings(build_valid_doc(fenced)), [])


if __name__ == '__main__':
    unittest.main()
