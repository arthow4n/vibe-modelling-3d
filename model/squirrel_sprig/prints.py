"""Side view of the deposited lines, including tree and potential short spans."""
import json
import numpy as np
from matplotlib.figure import Figure
from matplotlib.collections import LineCollection


def plate_figure(body,tail,out):
    page = Figure(figsize=(10.5,5.25), facecolor='#faf7f0')
    ax,ay = page.subplots(1,2,gridspec_kw={'width_ratios':[1.,1.4]})
    for pane,part,(data,tags),title in [(ax,'body',body,'Body   /   PETG'),(ay,'tail',tail,'Brush   /   TPU 95A')]:
        xy=np.stack([data[:,:2],data[:,2:4]],axis=1)
        if part=='body':
            xy[:,:,1]=data[:,4,None]
        roles = np.asarray(tags)[data[:,8].astype(int)]
        colours={'Support':'#168581','Support interface':'#175c5d','Brim':'#7a746d'}
        special=np.isin(roles,list(colours))
        for selection,tone in [(~special,'#ac663c')]+[(roles==role,col) for role,col in colours.items()]:
            pane.add_collection(LineCollection(xy[selection],colors=tone,lw=.46,alpha=.72))
        risky=[s for s in json.loads((out/f'{part}-paths.json').read_text())
               if s['kind']=='open' and s['mm']>1.]
        if risky:
            pane.scatter([i['xy'][0] for i in risky],[i['z'] for i in risky],
                edgecolor='#a32932',facecolor='#fce7b0',s=18,linewidths=.8,zorder=3)
        pane.autoscale()
        pane.set_aspect('equal')
        pane.set_title(title,fontsize=12,weight='bold',loc='left',color='#352e27',pad=10)
        pane.tick_params(labelsize=8,colors='#65584a',length=3)
        pane.set_facecolor('#faf7f0')
        pane.spines[:].set_visible(False)
        pane.set_ylabel('Height above bed (mm)' if part=='body' else 'Along bed (mm)',fontsize=9)
    page.subplots_adjust(bottom=.15,top=.88,left=.09,right=.96,wspace=.27)
    page.text(.06,.04,'Side view    •    Teal shows support. Rings mark spans over 1 mm.',size=9)
    page.text(.66,.04,'Bed view    •    No support paths.',size=9)
    page.savefig(out/'deposition.webp',format='webp',dpi=180)
