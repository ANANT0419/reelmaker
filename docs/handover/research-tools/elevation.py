import sys, urllib.request, io, numpy as np
from scipy.io import netcdf_file
def grid(s,n,w,e,ds="ETOPO_2022_v1_15s",var="z"):
    u=f"https://coastwatch.pfeg.noaa.gov/erddap/griddap/{ds}.nc?{var}%5B({s}):1:({n})%5D%5B({w}):1:({e})%5D"
    b=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (research)"}),timeout=120).read()
    f=netcdf_file(io.BytesIO(b),mmap=False); 
    return f.variables['latitude'][:].copy(), f.variables['longitude'][:].copy(), f.variables[var][:].copy().astype(float)
if __name__=="__main__":
    lat,lon,r=map(float,sys.argv[1:4]); la,lo,z=grid(lat-r,lat+r,lon-r,lon+r)
    i=np.abs(la-lat).argmin(); j=np.abs(lo-lon).argmin()
    print(f"point {z[i,j]:.1f} m; box min {z.min():.0f} max {z.max():.0f}; 3x3 {z[i-1:i+2,j-1:j+2].round(0).tolist()}")
