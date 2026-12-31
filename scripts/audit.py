"""Offline bilingual QA. Python 3.9+, standard library only."""
import json, re, sys, unicodedata
from collections import Counter
from pathlib import Path

CITE = re.compile(r'\[\s*\d+(?:\s*[,–-]\s*\d+)*\s*\]')
UNITS = 'mW/cm2 W/m2 GHz MHz THz kHz Hz mV µV mW µW W nm mm cm mL µL mg µg kg g mM µM °C % min ms h s d J/cm2'.split()
def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError('duplicate key')
    return obj

WORDS = dict(zip('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(),range(1,20)))
for n, word in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split(),2):
    WORDS[word] = n*10
    for one in list(WORDS)[:9]:
        WORDS[word+'-'+one] = n*10 + WORDS[one]
TIME = re.compile(r'(?<![\w-])('+'|'.join(WORDS)+r'|\d+(?:\.\d+)?)[ -](hours?|minutes?|seconds?)\b',re.I)

def duration(m):
    val,unit = m.groups()
    return str(WORDS.get(val.lower(),val))+' '+{'h':'h','m':'min','s':'s'}[unit[0].lower()]

def norm(t):
    t = unicodedata.normalize('NFKC', t).replace('−','-').replace('～','–').replace('~','–')
    t = re.sub(r'(?<=\d)-(?=\d)','–',t)
    return re.sub(r'\s*/\s*','/',t)
def tokens(t,units):
    t = TIME.sub(duration,norm(t))
    t = re.sub(r'(?<=[A-Za-z])-+(?=\d)', ' ', t)
    refs = Counter(re.sub(r'\s','',c) for c in CITE.findall(t))
    t = CITE.sub(' ',t)
    names = sorted({norm(u) for u in UNITS+units},key=len,reverse=True)
    number = r'([<>≤≥±=]?\s*[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?)'
    unit = r'(?:\s*[-‑]?\s*(' + '|'.join(map(re.escape,names)) + r')(?![a-zA-Z]))?'
    rx = number + unit
    return refs,Counter((re.sub(r'\s','',v),u) for v,u in re.findall(rx,t))
def audit(data):
    src,eng=data['source'],data['english']
    if not isinstance(src,dict) or not src or not isinstance(eng,dict):
        raise ValueError('expected two ID maps and nonempty source')
    issues=[]
    for k in sorted(set(src)|set(eng)):
        a,b=src.get(k,''),eng.get(k,'')
        if not a.strip() or not b.strip():
            issues.append([k,'missing or empty'])
            continue
        x,y=tokens(a,data.get('units',[])),tokens(b,data.get('units',[]))
        for label,m,n in zip(['citations','numbers/units'],x,y):
            if m!=n:issues.append([k,label,str(m-n),str(n-m)])
        for term,forms in data.get('terms',{}).items():
            if term in a and not any(re.search(r'(?<!\w)'+re.escape(f)+r'(?!\w)',b,re.I) for f in forms):
                issues.append([k,'term',term])
    for k,v in data.get('locked',{}).items():
        if eng.get(k)!=v:issues.append([k,'protected text changed'])
    return issues
if __name__=='__main__':
    data=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'),object_pairs_hook=unique)
    problems=audit(data)
    print(json.dumps({'source_count':len(data['source']),'flags':problems},ensure_ascii=False,indent=2))
    sys.exit(int(bool(problems)))
