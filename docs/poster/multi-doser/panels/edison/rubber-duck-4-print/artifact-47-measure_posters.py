from pathlib import Path
import sys
import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import gaussian_filter, uniform_filter, label, find_objects

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('poster_review_measurements')
out.mkdir(parents=True,exist_ok=True)
files={ '_'.join(p.stem.split('_')[1:3]):p for p in sorted(root.glob('poster*.png')) }
assert set(files)=={'landscape_A','landscape_B','portrait_A','portrait_B'}, files
imgs={k:np.asarray(Image.open(p).convert('RGB')) for k,p in files.items()}
small={k:Image.fromarray(a).resize((600,400) if k.startswith('landscape') else (400,533), Image.Resampling.LANCZOS) for k,a in imgs.items()}
def lab(a):
 s=np.asarray(a,dtype=np.float32)/255
 s=np.where(s<=0.04045,s/12.92,((s+.055)/1.055)**2.4)
 xyz=(s@np.array([[.4124564,.2126729,.0193339],[.3575761,.7151522,.1191920],[.1804375,.0721750,.9503041]],dtype=np.float32))/[.95047,1,1.08883]
 f=np.where(xyz> (6/29)**3, np.cbrt(xyz), xyz/(3*(6/29)**2)+4/29)
 x,y,z=np.moveaxis(f,-1,0); return np.stack((116*y-16,500*(x-y),200*(y-z)),axis=-1)
def contrast(i, scales=(.7,1.5,3.0)):
 a=lab(i); layers=[]
 for s in scales:
  dog=gaussian_filter(a,(s,s,0),mode='reflect')-gaussian_filter(a,(3*s,3*s,0),mode='reflect')
  layers.append(np.sqrt(np.sum((dog*np.array([1,.5,.5]))**2,axis=-1)))
 return np.mean(layers,axis=0)
def peaks(s,win=45,n=8):
 score=uniform_filter(s,win,mode='constant'); r=win//2
 score[:r,:]=-np.inf; score[-r:,:]=-np.inf; score[:,:r]=-np.inf; score[:,-r:]=-np.inf
 ans=[]
 for _ in range(n):
  y,x=np.unravel_index(score.argmax(),score.shape); ans.append((int(x),int(y),round(float(score[y,x]),3)))
  score[max(0,y-win+1):y+win,max(0,x-win+1):x+win]=-np.inf
 return ans
maps={k:contrast(i) for k,i in small.items()}

from scipy.ndimage import label
rects={'plum_left': (0,0,1200,1120),'title_row':(0,1120,2400,1442),'grid_all':(0,1442,2400,3200)}
cards=[(167,1442,1165,2280),(1236,1442,2234,2280),(167,2328,1165,3166),(1236,2328,2234,3166)]
empty_rows=[]
for k in ['portrait_A','portrait_B']:
 a=imgs[k]; card_m=np.zeros(a.shape[:2],bool)
 for x0,y0,x1,y1 in cards: card_m[y0:y1,x0:x1]=True
 sub=(0,1006 if k.endswith('A') else 890,1200,1120)
 for reg,(x0,y0,x1,y1) in {**rects,'below_YT_box':sub,'grid_card_faces':rects['grid_all'],'grid_margins_and_gutters':rects['grid_all']}.items():
  data=a[y0:y1,x0:x1]; mask=np.ones(data.shape[:2],bool); g=card_m[y0:y1,x0:x1]
  if reg=='grid_card_faces': mask=g
  if reg=='grid_margins_and_gutters': mask=~g
  color=np.array([49,9,45] if reg in ['plum_left','below_YT_box'] else [255,255,255]); d=np.max(abs(data.astype(np.int16)-color),axis=-1)[mask]; n=len(d)
  empty_rows.append(dict(poster=k,region=reg,native_bounds_xyxy=str((x0,y0,x1,y1)),region_pixels=n,region_sq_in=n*.015**2,exact_pct=100*(d==0).mean(),within8_pct=100*(d<=8).mean(),within16_pct=100*(d<=16).mean(),within8_sq_in=(d<=8).sum()*.015**2))

def dot_counts(k, img):
    if k.startswith('portrait'): x0,y0,x1,y1,split,ly=205,3008,1125,3069,1040,3034
    else: x0,y0,x1,y1,split,ly=995,1268,1608,1308,1550,1288
    crop=img[y0:y1,x0:x1]; dark=np.max(crop,axis=2)<165
    dark[:ly-y0,:split-x0]=False
    ll,_=label(dark); dots=[]
    for sl in find_objects(ll):
        sy,sx=sl; dy,dx=sy.stop-sy.start,sx.stop-sx.start
        if 5<=dx<=16 and 5<=dy<=16:
            flat=ll[sy,sx]; rgb=crop[sy,sx][flat==ll[(sy.start+sy.stop)//2,(sx.start+sx.stop)//2]]
            dots.append((x0+(sx.start+sx.stop)/2,y0+(sy.start+sy.stop)/2,int(rgb.min())))
    return dots

# Label-independent peak picking is supplemented with named content regions, to avoid counting a billboard twice.
rois={}
for k in small:
 if k.startswith('landscape'):
  A=k.endswith('A')
  rois[k]={'Billboard copy':(9,55 if A else 78,218,176 if A else 153),'P0 pictograph':(20,185 if A else 161,206,348 if A else 325),'Formal title and credits':(239,9,469,50),'Project QR':(378,353,415,391),'BYU logo':(508,354,585,389),'P1 cost card':(243,56,410,200),'P2 chemistry card':(418,56,584,200),'P4 first concept render':(341,241,398,301),'P3 hardware render':(421,241,502,339)}
 else:
  A=k.endswith('A')
  rois[k]={'Billboard copy':(8,19 if A else 39,180,124 if A else 105),'P0 pictograph':(200,8,385,171),'Formal title and credits':(9,191,209,235),'Project QR':(223,197,252,227),'BYU logo':(328,199,390,225),'P1 cost card':(28,241,194,380),'P2 chemistry card':(207,241,372,380),'P4 first concept render':(126,427,183,486),'P3 hardware render':(211,427,290,524)}
peak_rows=[]; roi_rows=[]
for k,s in maps.items():
 for win in [33,45,57]:
  for rank,(x,y,v) in enumerate(peaks(s,win,3),1):
   tags=[tag for tag,(x0,y0,x1,y1) in rois[k].items() if x0<=x<x1 and y0<=y<y1]
   peak_rows.append(dict(poster=k,window_px=win,rank=rank,x=x,y=y,score=v,at='; '.join(tags) or 'Other'))
 score=uniform_filter(s,45,mode='constant'); r=22
 score[:r,:]=-np.inf; score[-r:,:]=-np.inf; score[:,:r]=-np.inf; score[:,-r:]=-np.inf
 for tag,(x0,y0,x1,y1) in rois[k].items():
  a=score[y0:y1,x0:x1]; y,x=np.unravel_index(a.argmax(),a.shape)
  roi_rows.append(dict(poster=k,region=tag,x=x0+x,y=y0+y,score=float(a[y,x]),roi_bounds_xyxy=str((x0,y0,x1,y1))))

from PIL import ImageDraw, ImageFont
from matplotlib import colormaps
peak_df=pd.DataFrame(peak_rows)
roi_df=pd.DataFrame(roi_rows).sort_values(['poster','score'],ascending=[True,False])
peak_df.to_csv(out/'saliency_peaks.csv',index=False)
roi_df.to_csv(out/'saliency_regions.csv',index=False,float_format='%.4f')
pd.DataFrame(empty_rows).to_csv(out/'portrait_background.csv',index=False,float_format='%.4f')
rows=[]
try:
    import zxingcpp
except ImportError:
    zxingcpp=None
for k,im in imgs.items():
    ds=dot_counts(k,im)
    codes=(zxingcpp.read_barcodes(im,formats=zxingcpp.BarcodeFormat.QRCode) if zxingcpp else [])
    rows.append({'poster':k,'P4_dot_count':len(ds),'P4_black_dots':sum(v<60 for x,y,v in ds),'decoded_QR_targets':'; '.join(x.text for x in codes) if zxingcpp else 'not tested: zxing-cpp absent'})
pd.DataFrame(rows).to_csv(out/'image_checks.csv',index=False)
for k,i in small.items():
    i.save(out/(k+'_3m_mockup.png'))
    cmap=colormaps['magma']
    a=np.asarray(cmap(np.clip(maps[k]/30,0,1),bytes=True))[...,:3]
    heat=Image.fromarray(a)
    combo=Image.new('RGB',(i.width*2+12,i.height+31),'white')
    combo.paste(i,(0,26)); combo.paste(heat,(i.width+12,26))
    d=ImageDraw.Draw(combo)
    title='Landscape' if k.startswith('landscape') else 'Portrait'
    d.text((4,6),f'{title} {k[-1]} | 3 m mock-up',fill='#252525')
    d.text((i.width+16,6),'Local contrast | common display scale, 0 to 30',fill='#252525')
    for r in peak_df[(peak_df.poster==k)&(peak_df.window_px==45)].itertuples():
        x,y=int(r.x)+i.width+12,int(r.y)+26
        d.rectangle((x-22,y-22,x+22,y+22),outline='#71ecf2',width=1)
        d.ellipse((x-3,y-3,x+3,y+3),fill='#71ecf2')
        d.text((x-20,y-20),str(r.rank),fill='#71ecf2',stroke_width=1,stroke_fill='black')
    combo.save(out/(k+'_saliency.png'))
