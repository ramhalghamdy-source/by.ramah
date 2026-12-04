"""Professional dark-medical color correction for the ORIGINAL 250-part user GLB.
Uses only Python standard library. Geometry, object names, transforms are unchanged.
"""
from pathlib import Path
import json, struct

p=Path('public/PhantomBand_Sense_v03.glb')
data=p.read_bytes()
magic,version,total=struct.unpack_from('<4sII',data,0)
assert magic==b'glTF' and version==2 and total==len(data)
o=12;chunks=[]
while o<len(data):
    length,ctype=struct.unpack_from('<I4s',data,o);o+=8
    chunks.append((ctype,data[o:o+length]));o+=length
assert chunks[0][0]==b'JSON'
gltf=json.loads(chunks[0][1].rstrip(b' \\t\\n\\r\\0'))
colors={
'housing':'#152b39','face':'#294251','screen':'#0a202c','pod':'#112737',
'fabric':'#536d7c','base':'#45616e','knit':'#66808b','lining':'#92a5ab',
'mesh':'#3b5663','seam':'#38b5ad','strap':'#293c47','edge':'#55b9ae',
'metal':'#adbcc2','contact':'#bdd0d5','emg':'#36bdb0','teal':'#26d4c6',
'tens':'#b5a7a3','tens_tag':'#cc816d','vib':'#a88a68','vibdark':'#3f505b',
'led':'#78e6d4','red':'#ed7064','pcb':'#23856f','gold':'#d6b26d',
'battery':'#5c7380'}
style={}
def put(names,key,rough,metal=0):
    for name in names.split():style[name]=(key,rough,metal)
put('module module.001','housing',.35,.17)
put('module_panel module_face','face',.27,.18)
put('module_screen screen glass','screen',.14,.04)
put('module_bezel pod_bezel','housing',.3,.2)
put('pod','pod',.35,.12)
put('housing_mount','housing',.56,.05)
put('shell shell.001','base',.83,.015)
put('textile','fabric',.89,.005)
put('panel','base',.87,.005)
put('mesh','mesh',.9)
put('microknit body_detail','knit',.93)
put('lining lining.001 soft_lining','lining',.93)
put('strap strap.001 strap.002','strap',.76)
put('strap_edge strap_edge.001','edge',.56,.03)
put('seam light_stitch','seam',.6)
put('metal buckle clasp buckle.001','metal',.28,.75)
put('metal.001 sensor_metal','contact',.2,.85)
put('emg emg.001 sensor','emg',.35,.05)
put('wire wire.001 wire.002','teal',.46,.05)
put('led led.001 led_teal led_green','led',.26)
put('power','teal',.28)
put('warning','red',.4)
put('tens tens.001 tens_edge','tens_tag',.72)
put('tens_contact tens_pad','tens',.82)
put('vib vib.001','vib',.45,.2)
put('vib_case motor','vibdark',.52,.2)
put('motor_cap','metal',.28,.65)
put('usb_port port chip','screen',.4,.16)
put('pcb','pcb',.54,.1)
put('pcb_trace','gold',.31,.65)
put('battery','battery',.6,.09)
put('battery_label','lining',.75)
count=0
for material in gltf.get('materials',[]):
    name=material.get('name','')
    if name not in style:continue
    key,rough,metal=style[name]
    h=colors[key]
    rgb=[round(int(h[k:k+2],16)/255,6) for k in (1,3,5)]
    alpha=.16 if name=='shell' else 1.
    pbr=material.setdefault('pbrMetallicRoughness',{})
    pbr.update(baseColorFactor=[*rgb,alpha],roughnessFactor=rough,metallicFactor=metal)
    material['alphaMode']='BLEND' if alpha<1 else 'OPAQUE'
    material['doubleSided']=True
    material.pop('emissiveFactor',None)
    if name in ('led','led.001','led_teal','led_green'):
        material['emissiveFactor']=[.12,.36,.3]
    elif name=='power':material['emissiveFactor']=[.05,.16,.13]
    elif name in ('wire','wire.001','wire.002'):
        material['emissiveFactor']=[.005,.055,.047]
    count+=1
js=json.dumps(gltf,ensure_ascii=False,separators=(',',':')).encode()
js+=b' '*((4-len(js)%4)%4)
out=bytearray(struct.pack('<4sII',b'glTF',2,12+sum(8+len(c) for _,c in [(b'JSON',js),*chunks[1:]])))
for ctype,chunk in [(b'JSON',js),*chunks[1:]]:
    out.extend(struct.pack('<I4s',len(chunk),ctype))
    out.extend(chunk)
assert len(out)==struct.unpack_from('<I',out,8)[0]
p.write_bytes(out)
print(f'PhantomSense contrast-corrected: {count} materials, {len(gltf.get("meshes",[]))} meshes, {len(out)} bytes')
