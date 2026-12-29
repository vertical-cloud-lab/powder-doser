#!/usr/bin/env python3
"""Run: python poster_review/measure.py [directory with input PNGs] [output directory].
Requires NumPy and Pillow. Colors are from the poster brief, not pixel samples.
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# Full-severity Machado–Oliveira–Fernandes matrices, as reproduced by Colour Science.
CVD = {
    'deuteranopia': [[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.011820,.042940,.968881]],
    'protanopia': [[.152286,1.052583,-.204868],[.114503,.786281,.099216],[-.003882,-.048116,1.051998]],
    'tritanopia': [[1.255528,-.076749,-.178779],[-.078411,.930809,.147602],[.004733,.691367,.303900]],
}
# Ottosson's linear-sRGB-to-Oklab coefficients.
RGB_LMS = np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
LMS_LAB = np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
PALETTES = {'white': ('#ffffff','#ec4647','#257de0','#00b894'), 'plum': ('#31092d','#eb6263','#338ced','#00a888')}


def rgb(h):
    return np.array([int(h[i:i+2],16) for i in (1,3,5)]) / 255


def hx(v):
    return '#'+''.join(f'{x:02x}' for x in np.rint(v*255).astype(int))


def decode(v):
    return np.where(v <= .04045,v/12.92,((v+.055)/1.055)**2.4)


def encode(v):
    return np.where(v <= .0031308,12.92*v,1.055*v**(1/2.4)-.055)


def simulate(v,matrix):
    return np.clip(decode(v) @ np.array(matrix).T,0,1)


def oklab(v):
    return np.cbrt(v @ RGB_LMS.T) @ LMS_LAB.T


def lum(v):
    return decode(v) @ np.array([.2126,.7152,.0722])


def contrast(a,b):
    lo,hi = sorted((lum(a),lum(b)))
    return float((hi+.05)/(lo+.05))


def measure(src, output):
    output.mkdir(parents=True,exist_ok=True)
    distances=[]
    for palette, colors in PALETTES.items():
        for name, matrix in CVD.items():
            simulated=simulate(np.stack([rgb(h) for h in colors]),matrix)
            lab=oklab(simulated[1:])
            pairs={f'{"ABC"[i]}–{"ABC"[j]}':float(np.linalg.norm(lab[i]-lab[j])*100)
                   for i,j in itertools.combinations(range(3),2)}
            distances.append(dict(palette=palette,deficiency=name,oklab_x100=pairs,
                flagged_under_10=[pair for pair,value in pairs.items() if value < 10],
                simulated_hex=dict(zip(('background','A','B','C'),[hx(c) for c in encode(simulated)]))))
    tint=.2*rgb('#ec4647')+.8*rgb('#ffffff')  # alpha mix in encoded sRGB, no pre-rounding
    tests=[('#191919','#ffffff'),('#666666','#ffffff'),('#ffffff','#31092d'),
           ('#c9b8c7','#31092d'),('#fbe2a3','#31092d'),('#c9b8c7','#1d0519'),('#191919','20% red tint')]
    ratios=[dict(text=fg,background=bg,ratio=contrast(rgb(fg),tint if bg=='20% red tint' else rgb(bg)))
            for fg,bg in tests]
    badge_test={h:contrast(rgb('#ffffff'),rgb(h)) for h in PALETTES['white'][1:]}
    coverage=[]
    for f in sorted(src.glob('p[1-4]*100dpi.png')):
        im = np.asarray(Image.open(f).convert('RGB'))
        deviation=255-im.min(axis=-1)
        masks={f'ink_pct_threshold_{t}': float((deviation>=t).mean()*100) for t in (1,8,16,32,64)}
        coverage.append(dict(panel=f.name,pixels=int(deviation.size),**masks,
                             empty_pct_threshold_16=100-masks['ink_pct_threshold_16']))
    poster=Image.open(src/'poster_landscape_54x36in.png').convert('RGB')
    poster.resize((600,round(600*poster.height/poster.width)),Image.Resampling.LANCZOS).save(output/'poster_600px.png')
    return dict(palette_distances=distances,contrast=ratios,red_tint_rounded_hex=hx(tint),
                optional_white_on_badge=badge_test,card_coverage=coverage,poster_source_size=poster.size)


if __name__=='__main__':
    src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
    out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('poster_review')
    results=measure(src,out)
    (out/'measurements.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
