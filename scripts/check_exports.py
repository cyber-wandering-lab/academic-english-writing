"""Read-only standard-library checks for paired Word exports."""
import json
import re
import sys
from collections import Counter
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from audit import audit, unique

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def body(path):
    with ZipFile(path) as doc:
        root = ET.fromstring(doc.read('word/document.xml'))
    rows = []
    for p in root.findall(W+'body/'+W+'p'):
        text = ''.join(t.text or '' if t.tag == W+'t' else ' '
                       for t in p.iter() if t.tag in (W+'t', W+'tab', W+'br'))
        if text.strip():
            rows.append(text)
    if not rows:
        raise ValueError('No readable Word body paragraphs')
    return rows

def compact(s):
    return ' '.join(s.split())

def verify(data, clean, aligned):
    issues = audit(data)
    src, eng = data['source'], data['english']
    ids = list(src)
    if any(not re.fullmatch(r'[0-9]+', k) for k in ids):
        raise ValueError('Use numeric IDs for numbered Word exports')
    rows = body(aligned)
    text = compact(' '.join(body(clean)))
    found = []
    for i, row in enumerate(rows):
        m = re.fullmatch(r'(\d+)\s+(.+)',row.strip())
        if not m:
            continue
        k, chinese = m.groups()
        if k not in src:
            if re.search(r'[\u3400-\u9fff]',chinese) and len(k)>=2:
                issues.append([k,'unexpected numbered source'])
            continue
        found.append(k)
        if compact(chinese) != compact(src[k]):
            issues.append([k,'source changed'])
        actual = rows[i+1] if i+1<len(rows) else ''
        if compact(actual) != compact(eng.get(k,'')):
            issues.append([k,'aligned English mismatch'])
        if k in data.get('locked',{}) and actual != data['locked'][k]:
            issues.append([k,'locked export changed'])
    if found!=ids:
        issues.append(['aligned IDs missing, repeated or out of order',found,ids])
    cursor = 0
    counts = Counter(compact(s) for s in eng.values() if s.strip())
    for k in ids:
        s = compact(eng.get(k,''))
        if not s:
            continue
        loc = text.find(s,cursor)
        if loc<0:
            issues.append([k,'clean text missing or out of order'])
        else:
            cursor = loc+len(s)
        if text.count(s)>counts[s]:
            issues.append([k,'possible extra copy in clean text'])
    return issues

if __name__ == '__main__':
    with open(sys.argv[1],encoding='utf-8') as f:
        data = json.load(f,object_pairs_hook=unique)
    flags = verify(data,sys.argv[2],sys.argv[3])
    print(json.dumps({'pairs':len(data['source']),'flags':flags},ensure_ascii=False))
    sys.exit(int(bool(flags)))
