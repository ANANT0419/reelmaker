"""Paint one picture with FLUX.2 klein 4B (Apache-2.0) on the CPU. kl.py out.png seed prompt.txt w h [ref ...]; more jobs after '--'.
The model: huggingface_hub.snapshot_download('black-forest-labs/FLUX.2-klein-4B', local_dir=...), then KLEIN=<that folder>. Needs torch (CPU), diffusers, transformers, about 15 GB of memory and an AMX CPU."""
import os,sys,time,gc,torch
from PIL import Image
from diffusers import Flux2KleinPipeline,Flux2Transformer2DModel
D=os.environ.get('KLEIN','/tmp/ai/klein');B=torch.bfloat16;t0=time.time();lg=lambda *a:print(round(time.time()-t0),*a,flush=True)
jobs=[];cur=[]
for a in sys.argv[1:]+['--']:
    if a=='--':jobs.append(cur);cur=[]
    else:cur.append(a)
with torch.inference_mode():
    p=Flux2KleinPipeline.from_pretrained(D,transformer=None,torch_dtype=B);emb=[p.encode_prompt(prompt=open(j[2]).read().strip(),device='cpu')[0] for j in jobs];lg('text')
    p.text_encoder=None;gc.collect()
    p.transformer=Flux2Transformer2DModel.from_pretrained(D,subfolder='transformer',torch_dtype=B);lg('model')
    for j,e in zip(jobs,emb):
        refs=[Image.open(r).convert('RGB') for r in j[5:]] or None
        im=p(prompt_embeds=e,image=refs,width=int(j[3]),height=int(j[4]),num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(int(j[1])),callback_on_step_end=lambda s,i,t,k:(lg('step',i),k)[1]).images[0];im.save(j[0]);lg(j[0])
