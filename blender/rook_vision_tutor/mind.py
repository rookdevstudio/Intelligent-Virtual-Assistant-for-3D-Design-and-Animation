"""Small local intent classifier. Standard-library inference; weights trained in training/train.py."""
import json, math, unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

def features(text):
    text=' '.join(unicodedata.normalize('NFKC',str(text)).casefold().split())[:600]
    counts=Counter()
    for word in text.split():
        w=' '+word+' '
        counts['w:'+word]+=2
        for n in (2,3,4):
            for i in range(len(w)-n+1): counts['c:'+w[i:i+n]]+=1
    return counts

@lru_cache(maxsize=1)
def load_model():
    return json.loads((Path(__file__).parent/'mind_weights.json').read_text(encoding='utf-8'))

def predict(text):
    model=load_model(); feats=features(text); vocab=model['features']; x={vocab[k]:math.log1p(v)*model['idf'][vocab[k]] for k,v in feats.items() if k in vocab}; norm=math.sqrt(sum(v*v for v in x.values()))
    if not norm:return {'topic':None,'score':0.0,'coverage':0.0}
    scores=[b+sum(row[i]*v/norm for i,v in x.items()) for row,b in zip(model['weights'],model['bias'])]
    best=max(range(len(scores)),key=scores.__getitem__); exp=[math.exp(s-scores[best]) for s in scores]; score=1/sum(exp)
    coverage=sum(v for k,v in feats.items() if k in vocab)/max(1,sum(feats.values()))
    # Scores are classifier softmax, not calibrated probabilities. Reject ambiguous/novel prompts.
    topic=model['labels'][best] if score>=model['threshold'] and coverage>=model['coverage_threshold'] else None
    return {'topic':topic,'score':round(score,4),'coverage':round(coverage,4)}
