"""Pin word timings to the real pauses at commas (measured from the voice), so captions and cuts land on the words."""
import json
P={0:(2.22,2.66),1:(5.54,5.78),4:(11.96,12.12)}
tl=json.load(open('/tmp/t3/tl.json'))
for i,(a,b) in P.items():
    w=tl[i]['words'];k=next(j for j,x in enumerate(w) if x[0].endswith(','))+1
    for part,s,e in((w[:k],tl[i]['s'],a),(w[k:],b,tl[i]['e'])):
        s0,e0=part[0][1],part[-1][2]
        for x in part:x[1],x[2]=[round(s+(q-s0)/(e0-s0)*(e-s),3) for q in x[1:]]
json.dump(tl,open('timeline.json','w'),indent=0)
