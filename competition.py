import re
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction import DictVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.metrics import balanced_accuracy_score, confusion_matrix

RULES = {
'negation': r"\b(?:not|never|no|neither|nor|nothing|cannot)\b|n['’]t\b",
'contrast': r"\b(?:but|yet|whereas|however|although|nevertheless|rather than)\b",
'contrast_pair': r"\bnot\b[^.!?;]{1,120}\bbut\b",
'simile_marker': r"\b(?:as if|as though|like)\b",
'metaphor_candidate': r"\b(?:is|are|was|were)\s+(?:a|an)\s+[a-z]+(?:\s+[a-z]+){0,2}",
'parenthesis': r"\([^)]*\)", 'ellipsis': r"\.{3}|…",
'question': r"\?", 'exclamation': r"!",
'enumeration': r"\b[\w-]+,\s+[\w-]+,\s+(?:(?:and|or)\s+)?[\w-]+",
'polysyndeton': r"\b(and|or)\b[^.!?]{1,80}\b\1\b[^.!?]{1,80}\b\1\b",
'epizeuxis': r"\b([a-z]+)[, ]+\1\b",
'semicolon': r";", 'dash': r"[–—]", 'number': r"\b\d+(?:\.\d+)?\b"}
def words(s):
    return re.findall(r"[a-z]+(?:['’][a-z]+)?",s.lower())
def features(text):
    s=[x.strip() for x in re.findall(r'[^.!?…]+(?:[.!?…]+|$)',text) if x.strip()]
    w=[words(x) for x in s]
    n=max(1,len(words(text)))
    hits=[{} for _ in s]
    def add(i,j,f,k=1):
        for t in range(i,j+1): hits[t][f]=hits[t].get(f,0)+k
    for i,x in enumerate(s):
        for f,p in RULES.items():
            k=len(list(re.finditer(p,x,re.I|re.ASCII)))
            if k:add(i,i,f,k)
        if len(w[i])>=30:add(i,i,'long_sentence')
    for i,(a,b) in enumerate(zip(w,w[1:])):
        if a and b:
            if a[0]==b[0]:add(i,i+1,'anaphora')
            if a[-1]==b[-1]:add(i,i+1,'epiphora')
            if a[-1]==b[0]:add(i,i+1,'anadiplosis')
            if len(a)>=2 and len(b)>=2 and a[:2]==b[:2]:add(i,i+1,'parallel_opening')
        if i+2<len(w) and len(a)<len(b)<len(w[i+2]):add(i,i+2,'length_gradation')
    d={'words':n,'sentences':len(s),'mean_sentence':n/max(1,len(s)),'sentence_std':float(np.std([len(x) for x in w])) if w else 0}
    for i,h in enumerate(hits):
        for f,k in h.items():
            for key in ['coverage:'+f,'position:'+str(min(3,4*i//max(1,len(s))))+':'+f]:
                d[key]=d.get(key,0)+100*k/n
        for f in sorted(h):
            for g in sorted(h):
                if f<g:
                    key='co:'+f+':'+g
                    d[key]=d.get(key,0)+1/max(1,len(s))
        if i:
            for f in hits[i-1]:
                for g in h:
                    key='next:'+f+':'+g
                    d[key]=d.get(key,0)+1/max(1,len(s)-1)
    return d

def run(root):
    train=pd.read_csv(root/'train.csv')
    test=pd.read_csv(root/'test.csv')
    X=[features(t) for t in train.text]
    T=[features(t) for t in test.text]
    model=make_pipeline(DictVectorizer(),StandardScaler(with_mean=False),LogisticRegression(C=0.1,max_iter=1500))
    pred=cross_val_predict(model,X,train.model,groups=train.prompt_id,cv=GroupKFold(5))
    print('Grouped balanced accuracy:',balanced_accuracy_score(train.model,pred))
    labels=sorted(train.model.unique())
    pd.DataFrame(confusion_matrix(train.model,pred,labels=labels),index=labels,columns=labels).to_csv('confusion.csv')
    model.fit(X,train.model)
    out=pd.DataFrame({'id':test.id,'model':model.predict(T)})
    out.to_parquet('submission.parquet',index=False)
    print(out.head())
if __name__=='__main__':
    run(Path('/kaggle/input/name-that-llm'))
