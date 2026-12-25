"""Word timings from any narration take: python words.py take.wav timeline.json (faster-whisper; also checks the words are right)."""
import sys,json,re,difflib,soundfile as sf
from math import gcd
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
S=["This eleven-thousand-ton building is turning, and everyone inside is still working.","It sits on four thousand rollers, pushed by giant ratchet jacks.","Each push moves it three-eighths of an inch.","The pipes and phone lines bend with it.","A month later, it had turned ninety degrees.","And the phones never stopped."]
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2)
a,r=sf.read(sys.argv[1],dtype='float32');g=gcd(r,16000);a=resample_poly(a,16000//g,r//g).astype('float32')
seg,_=m.transcribe(a,word_timestamps=True,beam_size=5,initial_prompt=" ".join(S))
w=[x for s in seg for x in s.words];print(" ".join(x.word.strip() for x in w))
n=lambda t:re.sub(r"[^a-z0-9]","",t.lower())
# match on letters, so "11,000-ton" style spellings only cost the words they touch
A=[(i,k,t) for i,s in enumerate(S) for k,t in enumerate(s.split())];a=[n(x[2]) for x in A];b=[n(x.word) for x in w]
T=[None]*len(A)
for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if op=='equal':
        for d in range(i2-i1):T[i1+d]=[w[j1+d].start,w[j1+d].end]
    elif i2>i1 and j2>j1:
        s,e=w[j1].start,w[j2-1].end;L=[len(a[q]) for q in range(i1,i2)];c=s
        for q,l in zip(range(i1,i2),L):T[q]=[c,c+(e-s)*l/sum(L)];c=T[q][1]
        print("respelled:",a[i1:i2],b[j1:j2])
miss=[A[q][2] for q in range(len(A)) if T[q] is None];print("missing:",miss)
out=[]
for i,s in enumerate(S):
    W=[[t,round(T[q][0],3),round(T[q][1],3)] for q,(si,k,t) in enumerate(A) if si==i and T[q]];out.append(dict(s=W[0][1],e=W[-1][2],text=s,words=W));print(W[0][1],W[-1][2],s)
json.dump(out,open(sys.argv[2],"w"),indent=0)
