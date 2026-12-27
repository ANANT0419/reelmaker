"""Word timings from any narration take: python words.py take.wav timeline.json script.json (faster-whisper; also checks the words are right)."""
import sys,json,re,difflib,numpy as np,soundfile as sf
from math import gcd
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
S=json.load(open(sys.argv[3]))["sentences"]
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=2)
a,r=sf.read(sys.argv[1],dtype='float32');g=gcd(r,16000);a=resample_poly(a,16000//g,r//g).astype('float32')
# optional 4th argument: seconds to cut at (in pauses), for a track where Whisper skips a stretch
cuts=[0]+[float(x) for x in sys.argv[4].split(",")]+[len(a)/16000] if len(sys.argv)>4 else [0,len(a)/16000];w=[]
for c0,c1 in zip(cuts,cuts[1:]):
    seg,_=m.transcribe(a[int(c0*16000):int(c1*16000)],word_timestamps=True,beam_size=5,initial_prompt=" ".join(S))
    for s in seg:
        for x in s.words:x.start+=c0;x.end+=c0;w.append(x)
print(" ".join(x.word.strip() for x in w))
wav=a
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
# a one-word sentence Whisper skipped ("Hello?"): take the sound between its neighbours
e=lambda x,y:np.flatnonzero(np.sqrt(np.convolve(wav[int(x*16000):int(y*16000)]**2,np.ones(480)/480,'same'))>.012)/16000
for q,(i,k,t) in enumerate(A):
    if T[q] is None and len(S[i].split())==1:
        x=T[q-1][1]+.1 if q and T[q-1] else 0;y=T[q+1][0]-.03 if q+1<len(A) and T[q+1] else len(wav)/16000;on=e(x,y)
        if len(on):T[q]=[x+on[0],x+on[-1]];print("from the sound:",t,T[q])
out=[]
for i,s in enumerate(S):
    W=[[t,round(T[q][0],3),round(T[q][1],3)] for q,(si,k,t) in enumerate(A) if si==i and T[q]];out.append(dict(s=W[0][1],e=W[-1][2],text=s,words=W));print(W[0][1],W[-1][2],s)
json.dump(out,open(sys.argv[2],"w"),indent=0)
