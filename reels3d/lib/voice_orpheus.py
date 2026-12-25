"""Orpheus 3B (Apache-2.0) narration on CPU, one take per paragraph.
python voice_orpheus.py <model.gguf> <snac decoder.onnx> <voice> <outdir> <script.json> [names...]
script.json: {"takes": {"a": "text", ...}}. The owner's pick (Dec 25) is the voice "dan". A name like c:7 sets the seed."""
import sys,json,time,numpy as np,soundfile as sf,onnxruntime as ort
from llama_cpp import Llama
gguf,snac,voice,out,script=sys.argv[1:6];T=json.load(open(script))["takes"]
m=Llama(gguf,n_ctx=4096,n_threads=4,verbose=False);s=ort.InferenceSession(snac)
for name in sys.argv[6:] or list(T):
    k,_,seed=name.partition(":");seed=int(seed or 1);m.reset();m.set_seed(seed)
    ids=[128000,128259]+m.tokenize(f"{voice}: {T[k]}".encode(),add_bos=False,special=False)+[128009,128260,128261,128257]
    t=time.time();c=[]
    for q in m.generate(ids,temp=.6,top_p=.9,repeat_penalty=1.1,top_k=0):
        if q in(128258,128009) or len(c)>2400:break
        if q>=128266:c.append(q-128266)
    n=len(c)//7;c=np.array(c[:n*7]).reshape(n,7)-np.arange(7)*4096;c=c[~((c<0)|(c>4095)).any(1)]
    L=[np.stack([c[:,i] for i in x],1).reshape(1,-1).astype(np.int64) for x in((0,),(1,4),(2,3,5,6))]
    y=s.run(None,{i.name:l for i,l in zip(s.get_inputs(),L)})[0].reshape(-1)
    sf.write(f"{out}/{k}_{seed}.wav",y,24000);print(k,seed,f"{len(y)/24000:.1f}s audio in {time.time()-t:.0f}s",flush=True)
