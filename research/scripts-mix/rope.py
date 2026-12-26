import numpy as np, sys
def run(V,r,h,L,d,lin,m,CdA,N=40,T=1500):
    # jet circles radius r height h speed V; rope L, diameter d, lin kg/m; end mass m
    w=V/r; ds=L/N; ml=lin*ds; M=np.full(N,ml); M[-1]+=m; g=9.81
    x=np.zeros((N+1,3)); s=np.linspace(0,1,N+1)
    x[:,0]=r*(1-s*.8); x[:,2]=h-s*L*.95; 
    # steady rotating frame: relax with positions in rotating coords, true velocity = w x r + rel
    v=np.zeros((N+1,3)); k=2.0e5/ds*5; dt=0.004
    c=2*np.sqrt(k*ml)*.3; damp=.3
    for i in range(int(T/dt)):
        dx=np.diff(x,axis=0); l=np.linalg.norm(dx,axis=1); e=dx/l[:,None]
        dv=(np.diff(v,axis=0)*e).sum(1); t=np.maximum(k*(l-ds)+c*dv,0)
        F=np.zeros((N+1,3)); F[1:]-=t[:,None]*e; F[1:-1]+=(t[1:,None]*e[1:])
        air=v.copy(); air[:,0]-=w*x[:,1]; air[:,1]+=w*x[:,0]
        rho=1.225*np.exp(-np.maximum(x[:,2],0)/8500)
        a_=air[1:]; e_=e; vn=a_-(a_*e_).sum(1)[:,None]*e_
        F[1:]-=.5*rho[1:,None]*1.1*d*ds*np.linalg.norm(vn,axis=1)[:,None]*vn
        F[-1]-=.5*rho[-1]*CdA*np.linalg.norm(air[-1])*air[-1]
        A=F[1:]/M[:,None]; A[:,2]-=g
        A[:,0]+=w*w*x[1:,0]+2*w*v[1:,1]; A[:,1]+=w*w*x[1:,1]-2*w*v[1:,0]
        v[1:]+=A*dt; v[1:]*=(1-damp*dt*.1); x[1:]+=v[1:]*dt
        if not np.isfinite(x[-1]).all(): return 'blew up'
    R=np.hypot(x[-1,0],x[-1,1]); return dict(bank=round(np.degrees(np.arctan(V*V/r/g))),tipR=round(R,1),tipspeed=round(R*w,2),drop=round(h-x[-1,2]),tension=round(t[0]),relv=round(np.linalg.norm(v[-1]),2))
V,r,L,m=map(float,sys.argv[1:]); print(V,r,L,m,run(V,r,L,L,.012,.09,m,.7,T=400))
