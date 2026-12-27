"""Cross-check an author's event plan against a real GLB and write its clip sheet."""
import argparse
import json
from pathlib import Path
import re
try:
    from .tt_motion import validate, ROLES, require
except ImportError:
    from tt_motion import validate, ROLES, require

def inventory(path, plan):
    figure = not plan.get('prop', False)
    stats = validate(path, figure)
    clips = stats['clips']
    actions = plan['actions']
    require(set(actions) == set(clips), 'Plan/GLB mismatch: '+str(sorted(set(actions)^set(clips))))
    requested = plan.get('required_events', [])
    require(isinstance(requested,list) and len(set(requested))==len(requested),'Expected unique required events')
    ids=set()
    for name,c in clips.items():
        a = actions[name]
        require(isinstance(a,dict), 'Invalid plan for '+name)
        base = ROLES.get(name.rsplit('-',1)[0])
        event = a.get('event','')
        require(isinstance(event,str) and re.fullmatch('[a-z][a-z0-9]*(?:-[a-z0-9]+)*',event),
                'Use a lowercase event ID: '+name)
        require(event not in ids, 'Ambiguous event: '+event)
        ids.add(event)
        if base:
            require(event==base.rsplit('-',1)[0], 'Wrong automatic role: '+name)
        else:
            require(event not in ROLES, 'Reserved base role: '+event)
        for key in ('trigger','target','description'):
            require(isinstance(a.get(key),str) and a[key].strip(),name+' needs '+key)
        if c['mode']=='loop' and not base:
            require(isinstance(a.get('stop'),str) and a['stop'].strip(), name+' needs a stop condition')
        c.update(group='base' if base else 'game', event=event, trigger=a['trigger'],
                 target=a['target'], description=a['description'])
        if a.get('stop'): c['stop']=a['stop']
    require(not set(requested)-ids,'Missing requested events: '+str(sorted(set(requested)-ids)))
    return dict(file=Path(path).name,clips=clips,warnings=stats['warnings'])

def sheet(report):
    def safe(x):
        return str(x).replace('|','&#124;').replace('\n',' ')
    lines=['# '+report['file'],'']+['- '+m for m in report['warnings']]
    for group,title in [('base','Base / Базовые'),('game','Game events / События игры')]:
        rows=[(k,c) for k,c in report['clips'].items() if c['group']==group]
        if not rows:continue
        lines+=['','## '+title,'','| Clip | Seconds | Mode | Event | Trigger | Target | Action | Stop |',
                '|---|---:|---|---|---|---|---|---|']
        for k,c in rows:
            vals=['`'+k+'`',c['seconds'],c['mode'],c['event'],c['trigger'],c['target'],c['description'],c.get('stop','—')]
            lines.append('| '+' | '.join(map(safe,vals))+' |')
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb',type=Path)
    parser.add_argument('plan',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    report=inventory(args.glb,json.loads(args.plan.read_text(encoding='utf-8')))
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'Clips.md').write_text(sheet(report),encoding='utf-8')
    (args.output/'Events.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(args.glb.name, len(report['clips']), 'clips',report['warnings'])
