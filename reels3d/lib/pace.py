"""Set the pause after every sentence by hand, so the cut can hold where it should.
python pace.py out.wav <speed> <max pause inside a sentence> script.json raw.wav raw_timeline.json
raw.wav is any join.py track of the takes, raw_timeline.json its words.py timeline. script.json holds "gap" (the usual pause, s)
and "gaps": {"sentence number": seconds}, both as heard in the finished track. Run words.py once more on the result."""
import sys,json,subprocess,numpy as np,soundfile as sf
out,sp,mp=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])*float(sys.argv[2]);J=json.load(open(sys.argv[4]));a,r=sf.read(sys.argv[5]);T=json.load(open(sys.argv[6]))
h=int(.01*r);e=np.sqrt(np.convolve(a**2,np.ones(h*3)/(h*3),'same'))[::h];q=e<.012;n=len(T)
def split(x,y):                                   # the quietest moment between two sentences
    i,j=int((x-.08)*100),int((y+.08)*100);return i+int(np.argmin(np.convolve(e[i:j],np.ones(5)/5,'same')))
B=[0]+[split(T[i]['e'],T[i+1]['s']) for i in range(n-1)]+[len(q)]
L=[]
for i in range(n):
    on=np.flatnonzero(~q[B[i]:B[i+1]])+B[i];s,t=max(B[i],on[0]-3),min(B[i+1],on[-1]+7);keep=np.ones((t-s)*h,bool);k=s
    while k<t:
        if q[k]:
            j=k
            while j<t and q[j]:j+=1
            x=(j-k)*.01-mp
            if x>0:m=(k+j)/2-s;keep[int((m-x*50)*h):int((m+x*50)*h)]=False
            k=j
        else:k+=1
    b=a[s*h:t*h][:len(keep)];b=b[keep[:len(b)]].copy();f=int(.008*r);b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f)
    g=float(J.get("gaps",{}).get(str(i),J.get("gap",.25))) if i<n-1 else 0;L+=[b,np.zeros(int(max(0,g-.1)*sp*r))]
sf.write('/tmp/pace.wav',np.concatenate(L),r);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/pace.wav','-af',f'rubberband=tempo={sp}:formant=preserved:pitchq=quality',out],check=True)
a,r=sf.read(out);print(round(len(a)/r,2),'s')
