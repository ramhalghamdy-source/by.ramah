"""PhantomSense finish upgrade applied to the original user-exported 250-piece GLB."""
from pathlib import Path
from copy import copy
from PIL import Image, ImageDraw, ImageFilter
import trimesh

f=Path('public/PhantomBand_Sense_v03.glb')
scene=trimesh.load(f,force='scene')
P=trimesh.visual.material.PBRMaterial
navy=(35,53,68,255); panel=(57,70,82,255); cyan=(124,244,234,255)
teal=(0,207,197,255); silver=(233,238,242,255); white=(245,248,250,255)
def m(n,c,r=.5,me=0,e=None):
    d=dict(name=n,baseColorFactor=c,roughnessFactor=r,metallicFactor=me,doubleSided=True)
    if e is not None:d['emissiveFactor']=e
    return P(**d)

woven=Image.new('RGBA',(512,512),silver);d=ImageDraw.Draw(woven)
for y in range(0,512,8):
    v=235 if y//8%2==0 else 225
    d.line((0,y,512,y),fill=(v,v+3,v+6,255),width=2)
for x in range(0,512,14):
    v=228 if x//14%2==0 else 220
    d.line((x,0,x,512),fill=(v,v+2,v+5,95),width=1)
fabric=m('clinical textile',silver,.87,.015)
fabric.baseColorTexture=woven.filter(ImageFilter.GaussianBlur(.4))
def choose(n,k):
    n=n.lower();k=(k or '').lower()
    if any(a in k for a in ('screen','glass')) or 'display' in n or 'window' in n:return m('screen',navy,.07,.02,[.02,.06,.07])
    if any(a in k for a in ('module_panel','module_face','faceplate','bezel')) or 'bezel' in n:return m('polymer faceplate',panel,.26,.12)
    if any(a in k for a in ('module','pod')):return m('navy polymer',navy,.35,.1)
    if 'textile' in k or 'shell' in k:return copy(fabric)
    if any(a in k for a in ('microknit','mesh','panel','body_detail')):return m('mesh',(214,221,227,255),.9)
    if 'lining' in k:return m('comfort lining',white,.93)
    if 'strap' in k and 'edge' not in k:return m('woven strap',panel,.7,.03)
    if any(a in k for a in ('edge','seam','stitch')) or 'welt' in n or 'piping' in n:return m('teal stitch',teal,.54,0,[.05,.12,.12])
    if any(a in k for a in ('metal','buckle','clasp')):return m('metal',(170,180,188,255),.23,.88)
    if 'wire' in k or 'route' in n:return m('signal channel',teal,.31,0,[.04,.13,.13])
    if 'sensor_metal' in k or 'silver electrode' in n:return m('silver electrode',(210,218,224,255),.15,.94)
    if 'emg' in k or 'sensor' in k:return m('EMG sensor',cyan,.34,0,[.02,.05,.05])
    if 'vib' in k or 'motor' in k:
        if 'ring' in n or 'indicator' in n:return m('haptic ring',teal,.25,0,[.05,.09,.09])
        return m('haptic housing',panel,.28,.35)
    if 'tens' in k or 'tens' in n:
        if 'tag' in n or 'coding' in n:return m('pad tag',(255,120,95,255),.45)
        return m('clinical contact pad',white,.8)
    if 'led' in k or 'status led' in n:return m('indicator',cyan,.09,0,[.35,.95,.85])
    if 'power' in k or 'pause key' in n:return m('power',teal,.2,0,[.12,.3,.28])
    if 'warning' in k or 'stop key' in n:return m('emergency stop',(255,90,98,255),.2,0,[.13,.02,.02])
    if 'pcb_trace' in k:return m('gold PCB trace',(212,180,76,255),.3,.8)
    if 'pcb' in k:return m('PCB',(24,130,118,255),.45,.05)
    if 'chip' in k:return m('chip',(25,28,33,255),.35,.09)
    if 'battery' in k:return m('battery',(102,117,128,255),.6,.12)
    if 'port' in k:return m('connector',(42,46,52,255),.33,.55)
    return None
for name,g in scene.geometry.items():
    old=getattr(getattr(g.visual,'material',None),'name',None)
    new=choose(name,old)
    if new:g.visual.material=new
f.write_bytes(scene.export(file_type='glb'))
print('PhantomSense realistic finish: %s pieces, %s bytes'%(len(scene.geometry),f.stat().st_size))
