"""Find Shift-JIS Japanese strings: sjis.py FILE..."""
import re, sys
import io
sys.stdout.reconfigure(encoding="utf-8")
PAT = re.compile(rb'(?:[\x20-\x7e\n]|[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){4,}')
for p in sys.argv[1:]:
    d = open(p, 'rb').read(); hits = []
    for m in PAT.finditer(d):
        try: s = m.group().decode('cp932')
        except UnicodeDecodeError: continue
        k = sum('\u3040' <= c <= '\u30ff' for c in s); j = sum('\u4e00' <= c <= '\u9fff' for c in s)
        if k >= 2 and (k + j) / len(s) > .5: hits.append((m.start(), s))
    print('##', p, len(hits))
    for o, s in hits[:25]: print('  %08x %s' % (o, s.replace('\n', '\\n')[:90]))
