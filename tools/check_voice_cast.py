"""Validate the corrected cast metadata and cue shape. No remote writes."""
from pathlib import Path
import json,re,sys
src=Path(sys.argv[1] if len(sys.argv)>1 else '.')
policy=json.loads((src/'tools/voice-policy-2027-01-02.json').read_text())
for course in policy['completed']:
 assert len(list((src/course).glob('modulo-*/index.html')))>=51,course
 for n in range(1,51):
  s=(src/course/f'modulo-{n:02d}/index.html').read_text()
  m=re.search(r'const\s+D\s*=\s*',s);d=json.JSONDecoder().raw_decode(s[m.end():])[0]
  last=0.
  for row in d['storia']:
   name=row['who'];actual=row.get('sid');cue=row.get('c',row.get('cue'))
   if course.startswith('greek/'):expected=policy['greek_cast'][name]
   elif course.startswith('spanish/'):expected=policy['spanish_cast'][name]
   else:expected=policy['russian_corrected_cast'].get(name)
   if expected is not None:
    assert actual==expected and 'speed 1.0' in row['voice'],(course,n,name,actual,expected)
   else:assert row['voice']==policy['russian_retained'][name],(course,n,name,row['voice'])
   assert last<=cue[0]<cue[1],(course,n,name,cue);last=cue[1]
 print(course,'50 chapters cast and cue validation OK')
