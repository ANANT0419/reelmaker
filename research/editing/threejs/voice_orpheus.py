"""Orpheus 3B (Apache-2.0) narration on CPU: python voice_orpheus.py <model.gguf> <snac decoder.onnx> <out.wav> <voice> <seed> "<text>"
One take for the whole script, so the pitch and pauses carry across sentences."""
import sys,time,numpy as np,soundfile as sf,onnxruntime as ort
from llama_cpp import Llama
gguf,snac,out,voice,seed,text=sys.argv[1:7]
m=Llama(gguf,n_ctx=4096,n_threads=4,verbose=False,seed=int(seed))
ids=[128000,128259]+m.tokenize(f"{voice}: {text}".encode(),add_bos=False,special=False)+[128009,128260,128261,128257]
t=time.time();c=[]
for k in m.generate(ids,temp=.6,top_p=.9,repeat_penalty=1.1,top_k=0):
    if k in(128258,128009) or len(c)>2600:break
    if k>=128266:c.append(k-128266)
n=len(c)//7;c=np.array(c[:n*7]).reshape(n,7)-np.arange(7)*4096;bad=((c<0)|(c>4095)).any(1);c=c[~bad]
a=[c[:,0]],[c[:,1],c[:,4]],[c[:,2],c[:,3],c[:,5],c[:,6]]
L=[np.stack(x,1).reshape(1,-1).astype(np.int64) for x in a]
s=ort.InferenceSession(snac);y=s.run(None,{i.name:l for i,l in zip(s.get_inputs(),L)})[0].reshape(-1)
sf.write(out,y,24000);print(voice,seed,f"{len(y)/24000:.1f}s audio, {time.time()-t:.0f}s, bad {bad.sum()}")
