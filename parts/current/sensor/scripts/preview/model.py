import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build import track_sections, router_inlay, ANTENNAS, fasteners, installed_gasket, seal_section, antenna, welded_bolts, ROOT, box, cylinder, installed_lid, bracket_mesh, beam_mesh
import numpy as np, trimesh as tm
from math import radians, sin,cos
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals
import compact as short
import clamp
import p105

parts=short.load(reinforced=True)
import r16, pod
# Both cutaway helpers work in their original coordinates.
section_parts = dict(parts, base=short.shift(parts['base'],-short.TOP_SHIFT),
                     **{'track-test':short.shift(parts['track-test'],short.DROP)})
scene=tm.Scene()
sections=tm.Scene()
socket=tm.Scene()
slice_box=box([400,240,360],[0,120,100])
def add(name,mesh,color,cut=False,metal=0.04,target=scene):
    m=mesh.copy()
    # The panel, lead and cells are added to per-angle scene copies.
    # Compact supports are already at the correct Z in their print meshes.
    if (target is scene or target is entries or name.startswith('Solar_')):
        group = name.split('_')[0]
        if group in ('M8','LoRa','WiFi') and not name.endswith('_Tail'):
            m = short.radio_port(m,group)
        elif group in ('Battery','Board'):
            m.apply_translation([0,0,short.BOARD_SHIFT])
        elif group in ('Lid','Gasket','Inlay'):
            m.apply_translation([0,0,short.TOP_SHIFT])
    palette = {'397888':'256564','e9ece6':'efece1','10783e':'136356',
               '337781':'285255','35475c':'35434c','bbc8ce':'81919a',
               '315384':'233c56','365e90':'294866','dd7136':'d77c39'}
    color = palette.get(color,color)
    def put(s,m):
        m.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0])).apply_scale(.001)
        m.visual=TextureVisuals(material=PBRMaterial(name=color,baseColorFactor=list(bytes.fromhex(color))+[255],roughnessFactor=.63,metallicFactor=metal))
        s.add_geometry(m,node_name=name,geom_name=name)
    if cut:
        half=tm.boolean.intersection([m,slice_box])
        if not half.is_empty: put(sections,half)
    if target is scene and name.startswith('Radar_'): put(socket,m.copy())
    put(socket if name=='Body_Socket' else target,m)

entries=tm.Scene()
add('Body_Shell',parts['base-four'],'397888',target=entries)
add('Lid_Cover',installed_lid(parts['lid']),'e9ece6',target=entries)
add('Lid_Clamps',fasteners(),'455869',target=entries)
add('Inlay_RouterTree',router_inlay(),'10783e',target=entries)
# Separate, exploded hardware reference. The case STLs contain no fittings.
detail=tm.Scene()
for name,mesh,color in short.gland_parts():
    dz={'Locknut':10,'Washer':0,'Body':-9,'Cap':-16}[name]
    add('Entry_'+name,short.shift(mesh,dz),color,target=detail)
add('Entry_Cable',cylinder(p105.CABLE_OD,-43,18),'dd7136',target=detail)
detail.export('pg7.glb',include_normals=False)
for i,xy in enumerate(short.ENTRIES):
    for name,mesh,color in short.gland_parts():
        fitting=short.advance(mesh,*xy)
        add(f'Entry_{name}{i}',fitting,color,target=entries)
    # Short cable samples through the optional four-entry floor.
    add(f'Entry_Cable{i}',cylinder(p105.CABLE_OD if i==0 else 4,-35,17,*xy),'dd7136' if i==0 else '8798a6',target=entries)
add('Body_Shell',parts['base'],'397888',True)
add('Lid_Cover',installed_lid(parts['lid']),'e9ece6',True)
add('Inlay_RouterTree',router_inlay(),'10783e',True)
add('Lid_Clamps',fasteners(),'455869',True,.36)
for dest in [scene,entries]:
    add('Lid_Corners',fasteners(clamps=short.CORNER_CLAMPS),'455869',cut=dest is scene,metal=.36,target=dest)
for side,suffix in [(-1,'M8'),(1,'Radio')]:
    add('Solar_Shoe'+suffix,short.shoe(parts,side),'247974')
    add('Solar_Stop'+suffix,short.slide_lock(side),'dba33d',metal=.55)
add('Solar_Carrier',short.deck(parts),'324e57')
for screw in short.deck_locks().split():
    suffix = 'M8' if screw.centroid[1] < 0 else 'RF'
    add('Solar_Anchor'+suffix,screw,'dba33d',metal=.48)
add('Solar_Feet',short.deck_locks(True),'dba33d',metal=.48)
add('Gasket_Closed',installed_gasket(parts),'ed642e',True)
free=tm.Scene()
add('Gasket_Free',installed_gasket(parts,False),'ed642e',target=free)
# Keep the case centred on the solar rotation axis. The clamped plate
# sits TAKEUP further behind it. Reuse the same solids in every view.
def bracket_parts(released=False):
    origin = -clamp.TAKEUP
    travel = origin - (clamp.RELEASE if released else 0)
    yield 'Bracket_Plate',short.advance(bracket_mesh(parts),origin,z=-short.DROP),'35475c'
    yield 'Bracket_M10x40',short.advance(welded_bolts(),origin,z=-short.DROP),'b4c4c8'
    for i,y in enumerate((-37,37)):
        yield f'Bracket_Strip{i}',short.advance(clamp.strip(y),travel),'5aa7d1'
        for j,z in enumerate(clamp.CENTRES):
            yield f'Bracket_Nut{i}{j}',short.advance(clamp.nut(y,z),travel),'f5b13d'


bracket=tm.Scene()
for name,m,tint in bracket_parts():
    add(name,m,tint,cut=True,metal=.36)
    add(name,m,tint,metal=.36,target=bracket)
# The two strips touch the rail backs, each nut touches its strip.
# Guard against applying the plate drop or 0.8 mm take-up twice.
def x_limits(item):
    return bracket.geometry[item].bounds[:,0]*1000
assert len(bracket.geometry)==8
for side in range(2):
    lo,hi = x_limits(f'Bracket_Strip{side}')
    np.testing.assert_allclose([lo,hi],[-72,-69],atol=.001)
    for row in range(2):
        np.testing.assert_allclose(x_limits(f'Bracket_Nut{side}{row}'),[lo-5,lo],atol=.001)
bracket.export('bracket.glb',include_normals=False)
# Same welded assembly, with the removable RAK holder in place of the shell.
import rak_cage
rak=bracket.copy()
for name,m,tint in rak_cage.preview_parts():
    add(name,m,tint,metal=.36 if name.startswith('Bolts') else .04,target=rak)
add('Pin_Retainer',short.keeper_pin(),'dba33d',metal=.55,target=rak)
shackle,lock=short.keeper_lock()
add('Lock_Body',lock,'ec9b30',metal=.28,target=rak)
add('Lock_Shackle',shackle,'cfdae1',metal=.54,target=rak)
rak.export('rak.glb',include_normals=False)
add('Pin_Retainer',short.keeper_pin(),'dba33d',False,.55)
add('LoRa_Tail',short.b.end_axis(cylinder(4,53,short.RADIO_FACE-14),20,short.PORT,1),'db8233')
for radio in ANTENNAS:
    fitting,whip=antenna(radio,2.4)
    add(radio+"_RPSMA",fitting,"dba33d",False,.55)
    add(radio+"_Whip",whip,"303a45" if radio=="LoRa" else "475965")
metal,body=short.keeper_lock()
add('Lock_Body',body,'ec9b30',False,.28)
add('Lock_Shackle',metal,'cfdae1',False,.54)
def add_holder(cells,x0,y0,pad):
    # Coordinates below are relative to the PCB top. add() shifts Battery
    # objects with the PCB when adding them to the compact case.
    z=r16.TOP+pad-short.BOARD_SHIFT
    prefix='Battery_B14_' if cells==2 else 'Battery_'
    width=20*cells+1.5
    for part in ('base','frame'):
        h=tm.load_mesh(ROOT.parent / f'battery-holder/stl/battery-{cells}-protected-two-part-{part}.stl')
        if part=='frame':
            h.apply_transform(np.diag([1,-1,-1,1])).apply_translation([0,width,20.7])
        h.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,0,1]))
        add(prefix+part,h.apply_translation([x0+width/2,y0-30,z]),'edb864',True)
    for i in range(cells):
        x=20*i-10*(cells-1)
        cell=cylinder(18.5,-34.5,34.5).apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
        add(prefix+'Cell'+str(x),cell.apply_translation([x+x0,y0,z+12.45]),'118194',True)


add_holder(3,0,-17.2,.8)
for name,mesh,color in short.hardware():
    add('Radar_'+name,mesh,color,True)
    add('Radar_'+name,mesh,color,target=entries)
add('Body_Socket',parts['radar-test'],'397888')

tracks=tm.Scene()
# Right-hand plan cut through the upper nut on the +Y track.
pieces = [(n,short.shift(m,short.DROP),tint) for n,m,tint in bracket_parts()
          if n in ('Bracket_M10x40','Bracket_Strip1','Bracket_Nut11')]
cuts = track_sections(section_parts, [m for _,m,_ in pieces])
add('Body_Tracks',next(cuts),'397888',target=tracks)
for (name,_,tint),piece in zip(pieces,cuts):
    add(name,piece,tint,target=tracks)


def seal(closed):
    joint=tm.Scene()
    for (name,piece),color in zip(seal_section(section_parts,closed),('397888','b7c9cf','ed642e')):
        add(name,piece,color,target=joint)
    return joint

def assembly(angle, extra_leads=False):
    model = scene.copy()
    for turn,suffix in [(0,'Away'),(-90,'M8'),(90,'RF')]:
        if not turn or extra_leads:
            add('Solar_Lead'+suffix,p105.cable(angle,turn,short.SOLAR),'dd7136',target=model)
    for i,y in enumerate([-70.5,70.5]):
        support = beam_mesh(parts,y,angle)
        support = short.shift(support,short.RISE)
        add('Solar_Support'+str(i),support,'337781',target=model)
    for label,part,tint in p105.display_parts():
        if label=='Bolts':
            # Separate side screws for the exploded view. Each consists
            # of a head, shank and threaded end on the same side.
            for side,suffix in [(-1,'M8'),(1,'RF')]:
                screw=part.submesh([part.triangles_center[:,1]*side>0],append=True)
                add('Solar_P105Bolt'+suffix,p105.fit(screw,angle),tint,metal=.36,target=model)
        else:
            add('Solar_P105'+label,p105.fit(part,angle),tint,target=model)
    add('Solar_BeamBolts',p105.fit(p105.beam_bolts(),angle),'dd9e31',metal=.5,target=model)
    for node,mesh in bracket.geometry.items():
        if node=='Bracket_Plate': continue  # four A3 taps
        np.testing.assert_array_equal(model.geometry[node].vertices,mesh.vertices)
    # Verify the exported assembly coordinates, including the per-angle copies.
    lid_top = model.geometry['Lid_Cover'].bounds[1,1]
    np.testing.assert_allclose(model.geometry['Solar_Carrier'].bounds[1,1],lid_top+(short.RISE+8)/1000,atol=2e-6)
    normal = np.array([sin(radians(angle)),cos(radians(angle)),0])
    panel_floor = (model.geometry['Solar_P105Adapter'].vertices@normal).min()
    for i in range(2):
        beam = model.geometry['Solar_Support'+str(i)]
        np.testing.assert_allclose(beam.bounds[0,1],lid_top+(short.RISE-5)/1000,atol=2e-6)
        np.testing.assert_allclose((beam.vertices@normal).max(),panel_floor+.006,atol=2e-6)
    return model

import bracket_fit
import b14
inserts=b14.export(scene, add)
import pod_a3
# Same pod as the case views, rotated to the printed plate datum.
back=tm.Scene()
fitted=[]
for n,m,t in pod_a3.units():
    label='TestBolts' if n.startswith('Lugs_') else 'TestBack'
    fitted.append((label+'_'+n,short.advance(m,0,6,8),t))
    add(label+'_'+n,bracket_fit.spin(m,.25,(1,0,0)),t,target=back)
back.export('a3-bracket.glb',include_normals=False)
for whole in (False,True):
    kit=tm.Scene()
    for name,mesh,tint in [*bracket_fit.preview_parts(),*fitted]:
        if whole and name.startswith('Ends_'):
            continue
        if whole and name=='Plate_Centre':
            mesh=tm.load_mesh(bracket_fit.OUTPUT/'plate.stl')
        add(name,bracket_fit.spin(mesh,.25,(1,0,0)),tint,target=kit)
    kit.export('bracket-full.glb' if whole else 'bracket-fit.glb',include_normals=False)
seat = tm.Scene()
for name, mesh, tint in bracket_fit.socket_section():
    add(name, mesh, tint, target=seat)
seat.export('bracket-seat.glb', include_normals=False)
# Trial mount and matched cutaways through one lip. Hold the plate
# fixed to show the 0.8 mm take-up when switching between sections.
for mode in ('clamp','clamp-b14','loose','tight'):
    clamped = mode!='loose'
    whole = mode.startswith('clamp')
    mount = tm.Scene()
    dx = 0 if clamped else -clamp.TAKEUP
    window = box([65,26,69],[-81-clamp.TAKEUP,-31,30])
    def mount_piece(name,mesh,tint):
        if not whole:
            mesh=tm.boolean.intersection([mesh,window])
            if mesh.is_empty:
                return
        add(name,mesh,tint,metal=.03 if name.startswith('Body') else .36,target=mount)
    shell = parts['base-b14' if mode=='clamp-b14' else 'base']
    mount_piece('Body_Base',short.advance(shell,dx),'397888')
    for piece in bracket_parts(released=not clamped):
        mount_piece(*piece)
    if whole:
        add('Pin_Retainer',short.advance(short.keeper_pin(),dx),'dba33d',metal=.55,target=mount)
        metal,body=short.keeper_lock()
        add('Lock_Body',short.advance(body,dx),'ec9b30',metal=.28,target=mount)
        add('Lock_Shackle',short.advance(metal,dx),'cfdae1',metal=.54,target=mount)
    mount.export(mode+'.glb',include_normals=False)
# Show the actual three test coupons, including their relocated lock.
trial=tm.Scene()
runner,ring,foot=short.joint_samples(parts)
for key,m,tint in [('Shoe',runner,'216863'),('Deck',ring,'506980'),('Foot',foot,'76c7ac')]:
    add('Solar_Trial'+key,short.shift(m,0,-80),tint,target=trial)
for key,pair,dx in [('Side',short.deck_locks(),0),('Top',short.deck_locks(True),-37)]:
    fastener=max(pair.split(),key=lambda obj:obj.centroid[1])
    add('Solar_Trial'+key,short.advance(fastener,dx,-80),'e8a331',metal=.48,target=trial)
trial.export('joints.glb',include_normals=False)

# All case views use the same printed base, populated board and ports.
# The RAK cage uses the same steel plate without the sensor fitted.
r16.export(parts['base'],add)
full=pod.export(parts["base"],scene,bracket_parts(),add)
scene.delete_geometry('Bracket_Plate')
for name,m in full.geometry.items():
    if name in scene.geometry: continue
    scene.add_geometry(m.copy(),node_name=name,geom_name=name)
    if name.startswith(('Board_', 'Entry_', 'Lead_', 'RadarWire_')):
        world=pod.turn(m.copy().apply_scale(1000),0,90)
        if world.bounds[1,1]>0:
            half=world if world.bounds[0,1]>=0 else tm.boolean.intersection([world,slice_box],check_volume=False)
            if not half.is_empty: add(name,half,m.visual.material.name,target=sections)
assembly(25).export('fitted.glb',include_normals=False)
b14.add_variant(scene, inserts, parts['base'], parts['base-b14'], add)
# Trial two-cell placement clear of the B14 terminal blocks.
add_holder(2,-6.7,-26.7,2)

for sc,name in [(assembly(25,True),'MarikoNode.glb'),(sections,'cut.glb'),(socket,'socket.glb'),
                (assembly(15,True),'15.glb'),(assembly(45,True),'45.glb'),
                (seal(True),'seal.glb'),(seal(False),'raised.glb'),(free,'free.glb'),(tracks,'tracks.glb'),(entries,'entries.glb')]:
    sc.export(name,include_normals=False)
    g=tm.load_scene(name)
    print(name,len(g.geometry),g.bounds)
