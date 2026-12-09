"""Generate a self-contained interactive acquisition replay from exact results."""
import json
from pathlib import Path
import numpy as np
from tomography import analyze, project

root = Path(__file__).parent
base = {(1,0): [2]*5,(0,1): [2]*5}
first = analyze(5,base)
# Fixed hidden object. Only measured bins are passed to each solver call.
tile = np.array([[1,0,0,1,0],[0,1,1,0,0],[1,0,0,0,1],[0,0,1,1,0],[0,1,0,0,1]], dtype=np.uint8)
def build(obs, depth=0):
    result = analyze(5,obs)
    state = {k:result[k] for k in ['count','occupancy','witnesses','differing_cells']}
    state['choices'] = []
    if result['count']>1 and depth<3:
        for choice in result['choices']:
            d = tuple(choice['direction'])
            bins = project(tile,d)[0].tolist()
            state['choices'].append({**choice, 'bins': bins, 'next': build({**obs,d:bins},depth+1)})
    return state

data = build(base)
page = (root/'template.html').read_text()
(root/'demo.html').write_text(page.replace('/*DATA*/null',json.dumps(data,separators=(',',':'))))
print('Replay first choices:',[(c['angle'],c['next']['count']) for c in data['choices']])
