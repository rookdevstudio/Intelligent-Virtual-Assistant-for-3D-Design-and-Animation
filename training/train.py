"""Train a character/word-feature logistic regression model and export portable JSON weights."""
import sys, json, math, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from examples import EXAMPLES, UNKNOWN
from rookvision.mind import features
from sklearn.feature_extraction import DictVectorizer
from sklearn.preprocessing import normalize
from sklearn.linear_model import LogisticRegression
import numpy as np

def main():
    train=[]; test=[]
    for label,items in EXAMPLES.items():
        for t in items[:-2]:
            train.append((t,label))
            for prefix in ('how to ','please ','blender ' if not label.startswith('Desktop') else 'help me '): train.append((prefix+t,label))
        test.extend((t,label) for t in items[-2:])
    # Independent unknown intent category used only for evaluation, not fitted.
    v=DictVectorizer(); raw=v.fit_transform([dict(features(t)) for t,_ in train]); raw.data=np.log1p(raw.data)
    idf=np.log((1+len(train))/(1+np.asarray((raw>0).sum(axis=0)).ravel()))+1
    x=normalize(raw.multiply(idf)); model=LogisticRegression(C=35,max_iter=1500,random_state=42).fit(x,[y for _,y in train]);
    obj={'version':'1.0','labels':model.classes_.tolist(),'features':v.vocabulary_,'idf':idf.round(8).tolist(),'weights':model.coef_.round(7).tolist(),'bias':model.intercept_.round(7).tolist(),'threshold':0.28,'coverage_threshold':0.40}
    path=ROOT/'rookvision/mind_weights.json'; path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    from rookvision.mind import predict,load_model
    load_model.cache_clear(); start=time.perf_counter(); results=[{'text':t,'expected':y,**predict(t)} for t,y in test]; unknown=[{'text':t,**predict(t)} for t in UNKNOWN]; elapsed=time.perf_counter()-start
    report={'classes':len(EXAMPLES),'seed_training_examples':sum(len(v)-2 for v in EXAMPLES.values()),'training_rows':len(train),'held_out_rows':len(test),'correct':sum(r['topic']==r['expected'] for r in results),'rejected_known':sum(r['topic'] is None for r in results),'unknown_rows':len(unknown),'unknown_rejected':sum(r['topic'] is None for r in unknown),'weights_bytes':path.stat().st_size,'mean_inference_ms_including_first_load':round(elapsed*1000/(len(test)+len(unknown)),3),'results':results,'unknown_results':unknown,'limitations':'Manually authored small test set; not real-world validation. Augmented variants used only in training. No neural vision model.'}
    (ROOT/'training/evaluation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8'); (ROOT/'training/dataset.json').write_text(json.dumps({'train':train,'test':test,'unknown_test':UNKNOWN},ensure_ascii=False,indent=2),encoding='utf-8'); print({k:v for k,v in report.items() if k not in ('results','unknown_results')})
if __name__=='__main__':main()
