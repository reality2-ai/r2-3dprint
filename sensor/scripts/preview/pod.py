"""B16E2 service hardware and A2 pod on the 73 mm case. Dimensions in mm.
Four M3 mounting holes shared with the plate drawings.
"""
import json
from pathlib import Path

import numpy as np
import trimesh as tm
import build as b
import compact as c
from r16 import CS, slab, line

box, move = b.box, c.advance
cut, union, join = tm.boolean.difference, tm.boolean.union, tm.util.concatenate
A2 = json.loads(Path(__file__).with_name('vibration-a2.json').read_text())
PCB_SEAT = 6.6  # integral rear rails
PCB_TOP = PCB_SEAT + 1.6
CENTRE = 42-10.4
PLATE = -103.8
MAIN = (-18.5,-78.5,18.5)
REMOTE = (PLATE+10,0,8-10.4)


def cyl(d,z0,z1,x=0,y=0,n=48):
    return tm.creation.cylinder(radius=d/2,height=z1-z0,sections=n).apply_translation([x,y,(z0+z1)/2])


def ring(d,bore,z0,z1):
    return cut([cyl(d,z0,z1),cyl(bore,z0-1,z1+1)])


def rect(w,h,r):
    return CS.square((w-2*r,h-2*r),center=True).offset(r)


def turn(m,axis,angle):
    return m.apply_transform(tm.transformations.rotation_matrix(np.deg2rad(angle),np.eye(3)[axis]))


def socket_cap(d,length):
    # Nominal shank diameter and under-head length, no thread detail.
    diameter,key={3:(5.5,2.5),2.5:(4.5,2)}[d]
    hexagon=cyl(key/np.cos(np.pi/6),d*.5,d+.1,n=6)
    return join([cut([cyl(diameter,0,d),hexagon]),cyl(d,-length,0)])


def cable(points,d):
    return b.lead(np.array(points)*4/d).apply_scale(d/4)


# Local u,v are measured from the A2 centre at plate (104,42).
# Positive depth points out of the plate, towards the removable shell.
def pod(m):
    return m.copy().apply_transform([[0,0,1,PLATE],[1,0,0,0],[0,1,0,CENTRE],[0,0,0,1]])


def sensor_board():
    data=A2
    expected=set(b.corners(11,11))
    # 180 degrees on the component face, then convert KiCad Y-down to V-up.
    offsets=lambda x,y:(14-x,y-14)
    top=PCB_TOP
    board=rect(28,28,2)
    pads,tracks,vias=[],[],[]
    for x,y,w,h,d in data['pads']:
        a,t=offsets(x,y)
        if d:
            board-=CS.circle(d/2,32).translate((a,t))
            if w>d:
                pads.append(move(ring(w,d,top,top+.06),a,t))
        else:
            pads.append(box([w,h,.06],[a,t,top+.03]))
    for x,y,x2,y2,width in data['traces']:
        a,t=offsets((x+x2)/2,(y+y2)/2)
        length=np.hypot(x2-x,y2-y)
        if length>.001:
            strip=box([length,width,.012],[0,0,top+.006])
            tracks.append(move(turn(strip,2,np.rad2deg(np.arctan2(y-y2,x2-x))),a,t))
    for x,y in data['vias']:
        vias.append(cyl(.46,top+.015,top+.035,*offsets(x,y),n=12))
    yield 'Sensor_PCB',slab(board,PCB_SEAT,top),'106a57'
    yield 'Sensor_Tracks',join(tracks),'208672'
    yield 'Sensor_Vias',join(vias),'0c4548'
    yield 'Sensor_Pads',join(pads),'d1aa59'
    small,ends,ceramic=[],[],[]
    for name,(value,x,y,theta) in data['components'].items():
        a,t=offsets(x,y)
        if name.startswith('H'):
            expected.remove((a,t))
        elif name.startswith(('C','R','D')):
            dims=(2,1.25,1) if name=='C11' else (1.6,.8,.65) if name[0]!='D' else (1,.6,.5)
            l,w,h=dims
            (ceramic if name[0]=='C' else small).append(move(turn(box(dims,[0,0,0]),2,theta),a,t,top+h/2+.06))
            for sign in (-1,1):
                ends.append(move(turn(box([.23,w+.02,h+.035],[sign*(l/2-.115),0,0]),2,theta),a,t,top+h/2+.06))
        elif name in ('U3','Q1'):
            small.append(box([1.65,2.9,1.1],[a,t,top+.61]))
        elif name=='U1':
            yield 'ADXL355_Ceramic',move(slab(rect(5.6,6,.35),top+.06,top+2.32),a,t),'ccd2d5'
            yield 'ADXL355_Lid',move(slab(rect(5,5.4,.3),top+2.32,top+2.38),a,t),'a4b2bc'
            yield 'ADXL355_Index',cyl(.47,top+2.38,top+2.41,a+1.9,t+2),'293f51'
        elif name=='U2':
            yield 'LIS2DW12_Package',move(slab(rect(2,2,.13),top+.06,top+.77),a,t),'212c38'
            yield 'LIS2DW12_Index',cyl(.27,top+.77,top+.79,a-.62,t+.62),'e3e4cd'
    assert not expected
    yield 'Sensor_Components',join(small),'242d35'
    yield 'Sensor_Capacitors',join(ceramic),'c58f54'
    yield 'Sensor_Terminations',join(ends),'c3c6c1'


def fluted(d,z0,z1,n=32,bore=0):
    core=ring(d,bore,z0,z1) if bore else cyl(d,z0,z1)
    return join([core]+[cyl(.85,z0+.3,z1-.3,d/2*np.cos(a),d/2*np.sin(a),10)
                   for a in np.arange(n)*2*np.pi/n])


def connector(point,key):
    # Local Z points into the case. Model the 37.6 mm body and 56.85 mm
    # mating shell at the case. The other end of the cable is captive.
    body=cut([cyl(10*2,-13,5),box([7,23,9],[12.35,0,2]),box([13.5,11.3,15],[0,0,-6])])
    yield key+'_Socket',move(body,*point),'253743'
    yield key+'_Contacts',move(join([box([.48,.5,8],[(i-3.5)*1.02,5,-7]) for i in range(8)]),*point),'efb345'
    yield key+'_Seal',move(ring(25.4,20,-.95,0),*point),'eb9640'
    yield key+'_Nut',move(cut([cyl(29,-4.3,-.95,n=6),cyl(20,-5,0)]),*point),'485660'
    yield key+'_Back',move(box([16,16,19.6],[0,0,14.8]),*point),'293d4b'
    yield 'Jumper_'+key+'Collar',move(fluted(25.4,-18,-5,bore=20.6),*point),'24475c'
    yield 'Jumper_'+key+'Plug',move(box([12,9.6,14],[0,-.25,-11]),*point),'9eafb7'
    yield 'Jumper_'+key+'Barrel',move(cyl(22,-44,-18),*point),'202e37'
    yield 'Jumper_'+key+'Ring',move(cyl(23,-25,-22),*point),'36c1b1'
    yield 'Jumper_'+key+'Grip',move(fluted(28,-61.85,-44),*point),'374656'


def service(m):
    return move(turn(m,0,90),18.5,-78.5,18.5)


def ports():
    # Both fittings share the same axis height on the service end.
    # CA158. D flat on -X. The retaining nut, protective cap and
    # rear flange are estimated envelopes, not panel cutout dimensions.
    yield 'USB_Bezel',service(cut([cyl(22,0,3.6,n=6),cyl(15.85,-1,4)])),'424b52'
    barrel=cut([cyl(15.7,-2.7,13),box([4,17,18],[-9,0,5]),
                slab(rect(9.75,4.15,2),4,14)])
    yield 'USB_Body',service(barrel),'233440'
    yield 'USB_Flange',service(cyl(20,-8.5,-2.7)),'374656'
    yield 'USB_Liner',service(slab(rect(9.6,4,1.95)-rect(8.8,3.25,1.6),4,13.1)),'dbe2e3'
    yield 'USB_Tongue',service(box([6.8,.67,7],[0,0,9])),'559bb9'
    yield 'Cap_Cover',service(join([fluted(21,4,14,24,bore=16.2),cyl(21,14,17)])),'2f4150'
    yield 'Cap_Tether',service(turn(cable([(9,0,15),(15,0,15),(16,0,12),(16,0,6),(10,0,5.3)],2.4),2,90)),'415564'


def harness(points,diameter):
    m=line(points,diameter)
    centre=m.vertices.reshape(-1,16,3).mean(axis=1)
    length=np.linalg.norm(np.diff(centre,axis=0),axis=1).sum()
    print('Pod study cable centreline, mm',round(length,1))
    if diameter==5.2:
        assert 90<=length<=110
    return m


def parts(case):
    # Local +Z points into the case along +Y after rotation. Orient
    # the external plug towards -Y.
    for key,m,tint in connector((0,0,0),'MainPort'):
        yield key,move(turn(m,0,-90),*MAIN),tint
    px,py,pz=REMOTE
    yield 'Jumper_Cable',harness([(-18.5,-140.35,18.5),(-18.5,-194,18.5),
          (-62,-196,-62),(px,-117,-88),(px,py,-88),(px,py,pz-36)],5.8),'e28430'
    # The existing straight Wi-Fi lead would run through E2's L4.
    # Trial 2.4 mm coax turning upward above L4, with the bulkhead unchanged.
    yield 'WiFi_Tail',move(turn(cable([(0,0,0),(0,0,1),(0,5,6),(0,5,12)],2.4),0,90),
                           c.WIFI_X,65,c.PORT),'db8233'
    yield 'Body_Shell',case,'256564'
    yield from ports()
    # Connect the rear E2 jack before lowering the board. Panel location
    # and cable bend remain illustrative pending a physical trial.
    yield 'Tail_MainPlug',box([21,11.7,6.45],[4.62,-60.25,34.975]),'bed2d7'
    yield 'Tail_MainLatch',box([4.5,4.2,1.5],[5,-60.25,38.95]),'b7c9d1'
    yield 'Tail_MainBoot',box([8,10,7],[19.12,-60.25,34.975]),'455963'
    yield 'Tail_Main',harness([(-18.5,-53.9,18.5),(-18.5,-42,18.5),(-23,-37,35),
          (31,-37,35),(31,-60.25,34.975),(23.12,-60.25,34.975)],5.2),'479dc0'


def export(case,original,bracket,add):
    # Start from the R16 reference and the existing case's lid and steel hardware.
    study=tm.load_scene('r16.glb')
    study.delete_geometry('Body_Base')
    study.delete_geometry('Lead_Panel')
    for name,m in original.geometry.items():
        if name.startswith(('Lid_','Inlay_','LoRa_','WiFi_','Lock_','Pin_','Bracket_')) and name not in ('Bracket_Plate','WiFi_Tail'):
            study.add_geometry(m.copy(),node_name=name,geom_name=name)
    plate=next(m for name,m,_ in bracket if name=='Bracket_Plate')
    items={name:(m,tint) for name,m,tint in parts(case)}
    for name,(m,tint) in items.items():
        if not m.is_volume:
            raise ValueError(name)
        add(name,m,tint,target=study)
    for one,others in [('Body_Shell',('Tail_Main','Tail_MainBoot','Tail_MainPlug','MainPort_Socket','MainPort_Back')),
                       ('Tail_Main',('USB_Body','Tail_MainBoot','MainPort_Back')),
                       ('Jumper_Cable',('Body_Shell',)),
                       ('USB_Body',('Body_Shell','Cap_Cover')),
                       ('Body_Shell',('Cap_Tether','USB_Bezel','USB_Flange','MainPort_Nut','MainPort_Seal'))]:
        for other in others:
            b.clear(items[one][0],items[other][0],one+' vs '+other)
    for name,(m,_) in items.items():
        if name.startswith(('Tail_Main','Jumper','MainPort')):
            b.clear(m,cyl(72,-160,32),name+' vs radar')
    # Keep the centre lid screw accessible with the sockets installed.
    driver = cyl(6.1, -25, c.RIM-9, 0, -81.5)
    for name,(m,_) in items.items():
        if name.startswith(('MainPort_', 'USB_', 'Cap_', 'Jumper_')):
            b.clear(m, driver, name+' vs lid driver')
        if name.startswith('Jumper_MainPort'):
            for travel in np.linspace(0,34,9):
                shifted=m.copy().apply_translation([0,-travel,0])
                for fixed in ('Body_Shell','MainPort_Socket','MainPort_Nut','USB_Body','Cap_Cover','Cap_Tether'):
                    b.clear(shifted,items[fixed][0],name+' withdrawal vs '+fixed)
    # Imported board uses glTF axes in metres. Check the display harness
    # against the populated board back in enclosure millimetres.
    for name,mesh in study.geometry.items():
        if not name.startswith('Board_'):
            continue
        part=turn(mesh.copy().apply_scale(1000),0,90)
        for key in ('WiFi_Tail','MainPort_Back','Tail_Main','Tail_MainBoot','Tail_MainPlug'):
            b.clear(part,items[key][0],name+' vs '+key)
    # Check the solar fitting seated against both antenna installations.
    # Removing only the tails still leaves the bulkheads across the lift.
    def world(key):
        return turn(study.geometry[key].copy().apply_scale(1000),0,90)
    for radio in ('WiFi','LoRa'):
        nut=world(radio+'_RPSMA')
        assert b.overlap(nut,c.shift(world('Board_R16'),8))>30
        for key in study.geometry:
            if key.startswith(('Lead_','Board_J18')):
                part=world(key)
                b.clear(part,nut,key+' vs '+radio)
                b.clear(part,world(radio+'_Tail'),key+' vs '+radio+' tail')
    import pod_slide
    pod_slide.export(study,plate,add)
    study.export('pod.glb',include_normals=False)
    return study
