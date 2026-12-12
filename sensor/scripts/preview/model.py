import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build import ENTRIES, membrane, harness, panel_lead, track_sections, router_inlay, ANTENNAS, fasteners, installed_gasket, seal_section, antenna, m8_fitting, welded_bolts, pin, ROOT, box,cylinder,installed_lid,bracket_mesh,beam_mesh,inclined,main_pcb,load,radar_pcb,padlock
import numpy as np, trimesh as tm
from math import radians, sin,cos
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
parts=load(ROOT/'stl')
scene=tm.Scene()
sections=tm.Scene()
socket=tm.Scene()
slice_box=box([400,240,360],[0,120,100])
def add(name,mesh,color,cut=False,metal=0.04,target=scene):
    m=mesh.copy()
    def put(s,m):
        m.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0])).apply_scale(.001)
        m.visual=TextureVisuals(material=PBRMaterial(name=color,baseColorFactor=list(bytes.fromhex(color))+[255],roughnessFactor=.63,metallicFactor=metal))
        s.add_geometry(m,node_name=name,geom_name=name)
    if cut:
        half=tm.boolean.intersection([m,slice_box])
        if not half.is_empty: put(sections,half)
    if name=='Radar_BarePCB': put(socket,m.copy())
    put(socket if name=='Body_Socket' else target,m)

entries=tm.Scene()
add('Body_Shell',parts['base-three'],'397888',target=entries)
add('Lid_Cover',installed_lid(parts['lid']),'e9ece6',target=entries)
add('Lid_Clamps',fasteners(),'455869',target=entries)
add('Inlay_RouterTree',router_inlay(),'10783e',target=entries)
for i,y in enumerate(ENTRIES):
    add('Entry_Seal'+str(i),membrane(y),'efad40' if i==0 else 'c2cfce',target=entries)
add('Entry_SolarSeal',membrane(ENTRIES[0]),'efad40')
plug,wire=harness()
add('Lead_J1',plug,'fff6dd')
add('Lead_Solar',wire,'dd7136')
add('Body_Shell',parts['base'],'397888',True)
add('Lid_Cover',installed_lid(parts['lid']),'e9ece6',True)
add('Inlay_RouterTree',router_inlay(),'10783e',True)
add('Lid_Clamps',fasteners(),'455869',False,.36)
add('Solar_Screws',fasteners(True),'455869',False,.36)
add('Gasket_Closed',installed_gasket(parts),'ed642e',True)
free=tm.Scene()
add('Gasket_Free',installed_gasket(parts,False),'ed642e',target=free)
add('Bracket_Plate',bracket_mesh(parts),'35475c')
add('Bracket_M10x40',welded_bolts(),'adbdc7',False,.35)
add('Pin_Retainer',pin(),'dba33d',False,.55)
add('M8_Service',m8_fitting(),'a5acb3',False,.55)
for radio in ANTENNAS:
    fitting,whip=antenna(radio)
    add(radio+"_RPSMA",fitting,"dba33d",False,.55)
    add(radio+"_Whip",whip,"303a45" if radio=="LoRa" else "475965")
metal,body=padlock()
add('Lock_Body',body,'ec9b30',False,.28)
add('Lock_Shackle',metal,'eab458',False,.54)
add('Board_PCB',main_pcb(),'128365',True)
z=49.1
for part in ('base','frame'):
    h=tm.load_mesh(ROOT.parent / f'battery-holder/stl/battery-3-protected-two-part-{part}.stl')
    if part=='frame': h.apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,61.5,20.7])
    h.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,0,1]))
    add('Battery_'+part,h.apply_translation([30.75,-47.2,z]),'edb864',True)
for x in [-20,0,20]:
    cell=cylinder(18.5,-34.5,34.5).apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0])).apply_translation([x,-17.2,z+12.45])
    add('Battery_Cell'+str(x),cell,'118194',True)
add('Radar_BarePCB',radar_pcb(),'f4aa2b',True)
add('Body_Socket',parts['radar-test'],'397888')

tracks=tm.Scene()
track, bolt=track_sections(parts)
add('Body_Tracks',track,'397888',target=tracks)
add('Bracket_Heads',bolt,'efa637',target=tracks)


def seal(closed):
    joint=tm.Scene()
    for (name,piece),color in zip(seal_section(parts,closed),('397888','b7c9cf','ed642e')):
        add(name,piece,color,target=joint)
    return joint

def assembly(angle):
    model = scene.copy()
    add('Solar_Lead',panel_lead(angle),'dd7136',target=model)
    for i,y in enumerate([-70.5,70.5]):
        add('Solar_Support'+str(i),beam_mesh(parts,y,angle),'337781',target=model)
    add('Solar_Frame',inclined(box([180,200,6],[0,0,3]),angle),'bbc8ce',metal=.42,target=model)
    add('Solar_Backing',inclined(box([172,192,.4],[0,0,6.2]),angle),'18293a',target=model)
    for i in range(2):
        cells=[box([26.7,22.5,.4],[(c-2.5)*28,(r-3.5)*23.5,6.5]) for c in range(i,6,2) for r in range(8)]
        add('Solar_Cells'+str(i),inclined(tm.util.concatenate(cells),angle),['315384','365e90'][i],target=model)
    return model

for sc,name in [(assembly(25),'MarikoNode.glb'),(sections,'cut.glb'),(socket,'socket.glb'),
                (assembly(15),'15.glb'),(assembly(35),'35.glb'),
                (seal(True),'seal.glb'),(seal(False),'raised.glb'),(free,'free.glb'),(tracks,'tracks.glb'),(entries,'entries.glb')]:
    sc.export(name,include_normals=False)
    g=tm.load_scene(name)
    print(name,len(g.geometry),g.bounds)
