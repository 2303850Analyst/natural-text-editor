#!/usr/bin/env python3
"""Local editorial diagnostics, not a classifier. Python 3.9+, standard library."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

# Explicit protected text ranges; retain original strings, not normalized rewrites.
FENCE = re.compile(r'(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*(?=\n|\Z)')
INLINE = re.compile(r'(`+)(?!`)([^\n]+?)\1(?!`)')
MATH = re.compile(r'(?s)\$\$.+?\$\$|\\\[.*?\\\]|\\\(.*?\\\)|(?<!\$)\$(?!\$)[^\n$]+\$(?!\$)')
URL = re.compile(r'https?://[^\s<>\[\]«»"`]+', re.I)
DOI = re.compile(r'(?<!\w)10\.\d{4,9}/[-._;()/:A-Z0-9]+', re.I)
CITATION = re.compile(r'\[(?:\d+(?:\s*[-–—,;]\s*\d+)*)\]')
QUOTE = re.compile(r'«[^»\n]+»|“[^”\n]+”|„[^“\n]+“')
NUMBER = re.compile(r'(?<![\w])(?:[+−-])?\d+(?:(?:[.,:/-]|[ \u00a0\u202f](?=\d{3}(?!\d)))\d+)*(?:[ \u00a0\u202f]?[%‰°])?(?!\d)', re.UNICODE)
WORD = re.compile(r'[^\W\d_]+(?:[-’\'][^\W\d_]+)*', re.UNICODE)
INVISIBLE = re.compile(r'[\u00ad\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]')
PHRASES = (
    'в современном мире', 'в условиях стремительного развития', 'стоит отметить',
    'следует отметить', 'важно подчеркнуть', 'необходимо отметить',
    'играет ключевую роль', 'открывает новые горизонты', 'в рамках реализации',
    'осуществление реализации', 'таким образом', 'если хотите, могу',
    'it is important to note', 'in today’s rapidly evolving landscape',
    'in today\'s rapidly evolving landscape', 'opens up new possibilities',
    'serves as a testament to', 'if you would like, i can',
)


def mask(text, pattern, collector=None, category=None, transform=None):
    """Preserve offsets/newlines while hiding protected spans from prose analysis."""
    def replace(match):
        value = match.group(0)
        if transform:
            value = transform(value)
        if collector is not None and value:
            collector[category][value] += 1
        size = len(value)
        matched = match.group(0)
        return ''.join('\n' if c == '\n' else ' ' for c in matched[:size]) + matched[size:]
    return pattern.sub(replace, text)


def trim_url(s):
    s = s.rstrip('.,;:!?')
    # Preserve balanced parentheses in a URL; remove Markdown/prose closer.
    while s.endswith(')') and s.count(')') > s.count('('):
        s = s[:-1]
    return s


def extract(text):
    result = {key: Counter() for key in ('code_block','inline_code','math','url','doi','citation','quote','number')}
    work = text
    for key, pattern, transform in (
        ('code_block', FENCE, None), ('inline_code', INLINE, None),
        ('math', MATH, None), ('url', URL, trim_url), ('doi', DOI, trim_url),
        ('citation', CITATION, None), ('quote', QUOTE, None), ('number', NUMBER, None),
    ):
        work = mask(work, pattern, result, key, transform)
    return result, work


def audit(text):
    # Numbers/citations remain visible in prose metrics; only technical blocks masked.
    prose = mask(mask(mask(mask(text, FENCE), INLINE), MATH), URL, transform=trim_url)
    words = WORD.findall(prose)
    lines = prose.splitlines()
    phrases = []
    for phrase in PHRASES:
        pattern = re.compile(r'(?<!\w)' + re.escape(phrase) + r'(?!\w)', re.I)
        hits = [i for i, line in enumerate(lines, 1) if pattern.search(line)]
        if hits:
            phrases.append({'phrase': phrase, 'lines': hits})
    repeated = {}
    for i, line in enumerate(lines, 1):
        clean = ' '.join(line.casefold().split())
        # Avoid Markdown table, headings, or short list labels.
        if len(WORD.findall(clean)) >= 6 and not clean.startswith(('#', '|', '>', '-', '*', '+')):
            repeated.setdefault(clean, []).append(i)
    duplicates = [numbers for numbers in repeated.values() if len(numbers) > 1]
    return {
        'words_approx': len(words),
        'sentences_approx': len([part for part in re.split(r'[.!?…]+(?=\s|$)', prose) if WORD.search(part)]),
        'editorial_phrase_hints': phrases,
        'duplicate_prose_lines': duplicates,
        'invisible_character_hints': [{'offset': m.start(), 'codepoint': f'U+{ord(m.group()):04X}'} for m in INVISIBLE.finditer(text)],
        'note': 'Heuristic editorial checks only. No AI score, authorship inference or plagiarism check.',
    }


def compare(before, after):
    old, _ = extract(before)
    new, _ = extract(after)
    changes = {}
    for category in old:
        removed = old[category] - new[category]
        added = new[category] - old[category]
        if removed or added:
            changes[category] = {'removed': dict(sorted(removed.items())), 'added': dict(sorted(added.items()))}
    return {'protected_tokens_changed': bool(changes), 'changes': changes,
            'before': audit(before), 'after': audit(after),
            'note': 'Review every change. Exact token comparison cannot verify meaning, attribution, names or truth.'}


def read(path):
    data = Path(path).read_bytes()
    if b'\x00' in data or data.startswith((b'PK\x03\x04', b'%PDF')):
        raise ValueError(f'Not a supported plain text file: {path}')
    return data.decode('utf-8-sig')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    p_audit = commands.add_parser('audit')
    p_audit.add_argument('file')
    p_compare = commands.add_parser('compare')
    p_compare.add_argument('original')
    p_compare.add_argument('edited')
    args = parser.parse_args()
    try:
        result = audit(read(args.file)) if args.command == 'audit' else compare(read(args.original), read(args.edited))
        # ASCII escapes make console output robust in legacy Windows terminal encodings.
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 2 if result.get('protected_tokens_changed') else 0
    except (OSError, ValueError, UnicodeError) as err:
        print(f'Error: {err}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
