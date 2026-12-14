"""Plot the revised shell using the --output prefix from strength.py."""
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, PowerNorm

prefix = sys.argv[1]
data = np.load(prefix+'-across.npz')
x,y,z = data['xyz'].T
pitch = np.min(np.diff(np.unique(z)))
fig,axes = plt.subplots(1,2,figsize=(12,4.8))
fig.subplots_adjust(left=.06,right=.96,top=.73,bottom=.18,wspace=.27)
ink = '#173844'
fig.text(.04,.9,'MarikoNode   /   Shell under uplift and side load',fontsize=18,color=ink,weight='bold')
fig.text(.04,.83,f'80 N up and 40 N along the bridge at 190 mm    •    {pitch:g} mm mesh    •    Maximum along each sightline',color=ink,fontsize=11)
cmap = LinearSegmentedColormap.from_list('shell',['#152f42','#217289','#3aadaa','#f6ce64','#ec704a','#9b2745'])
for ax,coord,mask,values,title,xname,unit in [
    (axes[0],x,x<100,data['displacement'],'Displacement from the side','X (mm)   ·   Bridge on left','mm'),
    (axes[1],y,(x<-51)&(np.abs(y)<69),data['vm'],'Equivalent stress at the tracks','Y (mm)   ·   Bridge view','MPa')]:
    xx,ix = np.unique(coord[mask],return_inverse=True)
    zz,iz = np.unique(z[mask],return_inverse=True)
    field = np.full((len(zz),len(xx)),np.nan)
    np.fmax.at(field,(iz,ix),values[mask])
    width = pitch/2
    im = ax.imshow(field,origin='lower',interpolation='nearest',cmap=cmap,
                   norm=PowerNorm(.5 if unit=='MPa' else 1.,vmin=0),
                   extent=(xx[0]-width,xx[-1]+width,zz[0]-width,zz[-1]+width))
    ax.set_title(title,loc='left',pad=10,color=ink,weight='bold',fontsize=12)
    ax.set_xlabel(xname,color=ink)
    ax.set_ylabel('Height (mm)',color=ink)
    ax.set_facecolor('#eff4f3')
    ax.spines[:].set_visible(False)
    ax.tick_params(labelsize=9,colors=ink)
    bar=fig.colorbar(im,ax=ax,fraction=.048,pad=.03,shrink=.83)
    bar.ax.set_title(unit,color=ink,size=10)
    bar.outline.set_visible(False)
    bar.ax.tick_params(labelsize=9)
fig.text(.04,.04,'Cell-centre stress and mean nodal displacement per cell. Local peaks depend on the mesh and the assumed bolt contact.',size=9,color=ink)
fig.savefig(Path(__file__).resolve().parents[1]/'images/compact-strength.png',dpi=140)
