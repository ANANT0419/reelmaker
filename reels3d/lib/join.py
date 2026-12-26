"""Join narration takes into one voice track: trims silences to a set length, joins with a gap, speeds up without changing pitch.
python join.py out.wav <speed> <max pause s> <gap s> take1.wav take2.wav ...   (gap: one number, or one per join: .4,.9,.3)"""
import sys,subprocess,numpy as np,soundfile as sf
out,speed,mp=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);G=[float(g) for g in sys.argv[4].split(',')];parts=[]
for n_,f in enumerate(sys.argv[5:]):
    a,r=sf.read(f);a=a/np.abs(a).max()*.85;h=int(.01*r);e=np.sqrt(np.convolve(a**2,np.ones(h*3)/(h*3),'same'))[::h];q=e<.012
    on=np.flatnonzero(~q);s,t=max(0,on[0]-3),min(len(q),on[-1]+8);keep=np.ones(len(a),bool);keep[:s*h]=False;keep[t*h:]=False
    i=s
    while i<t:                                   # shorten long silences from their middle
        if q[i]:
            j=i
            while j<t and q[j]:j+=1
            x=(j-i)*.01-mp
            if x>0:m=(i+j)/2;keep[int((m-x*50)*h):int((m+x*50)*h)]=False
            i=j
        else:i+=1
    b=a[keep];n=int(.008*r);b[:n]*=np.linspace(0,1,n);b[-n:]*=np.linspace(1,0,n);parts+=[b,np.zeros(int(G[min(n_,len(G)-1)]*r))]
sf.write('/tmp/join.wav',np.concatenate(parts[:-1]),r)
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/join.wav','-af',f'rubberband=tempo={speed}:formant=preserved:pitchq=quality',out],check=True)
a,r=sf.read(out);print(round(len(a)/r,2),'s')
