"""Build the 73 mm MarikoNode and gauge a shoulder-mounted factory SEN0676."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import trimesh as tm

import build as b
from build import box, cylinder, clear, filled, blocked, ROOT

BASES = ("base", "base-lora", "base-three", "base-lora-three")
FILES = {key: "compact"+key[4:] for key in BASES}
FILES.update({key: "compact-"+key for key in ["lid","carrier","shoe","shoe-m8","key-test","receiver-test",
                  "joint-shoe","joint-deck","joint-foot", *b.BEAMS.values()]})
FILES.update({"port-test": "compact-port-test", "antenna-test": "compact-antenna-test",
              "track-test": "compact-track-test", "radar-test": "compact-seat-test"})
RIM = 69.8
PCB = 40.7
PORT = 49.5
CONNECTORS = (("M8",-20,-1), ("LoRa",20,1), ("WiFi",-20,1))
DROP = 4.4
LOCK_Z = 7
# Offsets from the common hardware models, relative to the same floor plane.
TOP_SHIFT = RIM - b.RIM
BOARD_SHIFT = PCB - 46.7


def shift(mesh, dz, dy=0):
    return mesh.copy().apply_translation([0, dy, dz])


def radio_port(mesh, side):
    return shift(mesh, PORT-b.PORT_Z, side)


def harness():
    plug = shift(b.harness()[0], BOARD_SHIFT)
    wire = b.lead([(54,40.9),(47,40.9),(46.5,46),(38,59),(-30.5,59),(-30.5,51.3)])
    return plug, wire


def annulus(outer, inner, bottom, top):
    return tm.boolean.difference([cylinder(outer,bottom,top), cylinder(inner,bottom-1,top+1)])


def hardware():
    # Inspection envelopes from the DFRobot drawing. The rear opening
    # and hollow front show the PCB location. No thread teeth modelled.
    yield "FaceSeal", annulus(52,49,4,5), "df6824"
    nut = tm.creation.cylinder(radius=34, height=8, sections=6).apply_translation([0,0,-4])
    yield "Nut", tm.boolean.difference([nut,cylinder(47.81,-9,1)]), "acb5be"
    flange = tm.creation.cylinder(radius=35, height=18.5, sections=6).apply_translation([0,0,14.25])
    body = tm.boolean.union([flange, cylinder(52.65,23,32), cylinder(47.803,-12,5.5)])
    body = tm.boolean.difference([body,cylinder(36.6,-10,12.3),cylinder(48.95,12.3,33)])
    yield "Housing", body, "445166"
    yield "PCB", shift(b.radar_pcb(),12.3-b.RADAR_SEAT), "efad40"
    dome = tm.creation.icosphere(subdivisions=4).apply_scale([18.3,18.3,9.65])
    dome.apply_translation([0,0,-12])
    yield "Lens", tm.boolean.intersection([dome,box([40,40,10],[0,0,-17])]), "879bad"


def load(directory):
    parts = {}
    for key, filename in FILES.items():
        m = tm.load_mesh(directory/(filename+".stl"))
        if not m.is_volume or m.body_count != 1:
            raise ValueError(filename+" must be a single watertight solid")
        size = {"joint-shoe":[32,26,23.5], "joint-deck":[32,27,12],"joint-foot":[32,11,12],
                "key-test":[10.6,30.2,18.1],"receiver-test":[20,17,52],
                "carrier":[160,176,20],"shoe":[106,71.2,23.5],"shoe-m8":[106,71.2,23.5],
                "lid": [127,176,9.2], "beam": [106,94.246,12],
                "beam-15": [106,71.806,12], "beam-35": [106,116.838,12],
                "port-test": [32,18.79,36], "antenna-test": [32,18.79,36],
                "track-test": [17,34,62.6], "radar-test": [76,76,4]}.get(key, [152,177,RIM])
        np.testing.assert_allclose(m.extents,size,atol=.002)
        np.testing.assert_allclose(m.bounds[0,2],0,atol=.002)
        parts[key] = m
    return parts


def keeper_pin():
    shaft = b.end_axis(cylinder(6,-81,69),-82,LOCK_Z)
    head = b.end_axis(cylinder(12,69,73),-82,LOCK_Z)
    drill = cylinder(3.5,LOCK_Z-5,LOCK_Z+5,-82,-74)
    return tm.boolean.difference([tm.boolean.union([shaft,head]),drill])


def keeper_lock():
    # Model the closed shackle and body separately so the bore stays visible.
    bend = tm.creation.torus(6,1.5,major_sections=96,minor_sections=32)
    bend.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[0,1,0]))
    bend = tm.boolean.intersection([bend,box([4,16,10],[0,0,5])])
    bend.apply_translation([-82,-80,12.5])
    legs = [cylinder(3,-4,12.5,-82,y) for y in (-74,-86)]
    return tm.boolean.union([bend,*legs]),box([14,23,29],[-82,-80,-18.5])


def check_mount(parts):
    case = parts["base"]
    track = parts["track-test"]
    # Full roof thickness over the entire head path. Only the two remote
    # outside corners of the 34 mm wide track are rounded.
    filled(track,box([17,28,10],[0,0,57.6]),"10 mm bearing roof")
    filled(track,box([14,34,10],[1.5,0,57.6]),"full-width roof at root")
    keeper = keeper_pin()
    lock, body = keeper_lock()
    assert keeper.is_volume and keeper.body_count==1 and lock.is_volume
    np.testing.assert_allclose(keeper.bounds,[[-88,-81,1],[-76,73,13]])
    np.testing.assert_allclose(lock.bounds,[[-83.5,-87.5,-4],[-80.5,-72.5,20]],atol=.005)
    clear(keeper,lock,'shackle through pin')
    clear(keeper,body,'lock body below pin')
    clear(keeper,cylinder(3.48,0,24,-82,-74),'cross-drill')
    blocked(shift(keeper,0,1),lock,'shackle retains pin')
    # Swept volumes from the antenna end, with 0.25 mm radial allowance
    # for the shaft. The head stays outside the eye throughout insertion.
    path = b.end_axis(cylinder(6.5,-81,219),-82,LOCK_Z)
    head_path = b.end_axis(cylinder(12,69,223),-82,LOCK_Z)
    # Free shackle leg drops through the vertical hole, pivot leg outside.
    drop = box([3,15,32],[-82,-80,14])
    for key in BASES:
        for sign in (-1,1):
            base = parts[key]
            profile = track.copy().apply_translation([-60.5,37*sign,0])
            region = box([17,34,62.6],[-60.5,37*sign,31.3])
            diff = b.overlap(base,region)+profile.volume-2*b.overlap(base,profile)
            np.testing.assert_allclose(diff,0,atol=.04,rtol=0)
            filled(base,box([17,14,24],[-60.5,61*sign,12]),"joined lug")
            clear(base,shift(b.pin(6.98,61*sign-8,61*sign+8),LOCK_Z-10),"lug bore")
        for item in (path,head_path,lock,body,drop):
            clear(base,item,'pin and padlock access')
        blocked(base,shift(keeper,0,-2),'head stops travel towards M8')
        blocked(base,shift(lock,0,5.5),'shackle stops travel towards antennas')
        for side in (-1,1):
            eye = box([19,14,24],[-82,61*side,12])
            contact = tm.boolean.intersection([base,eye])
            blocked(shift(contact,1),keeper,'pin catches each rising eye')
    for plate in b.PLATES:
        wall = shift(b.bracket_mesh(parts,plate),-DROP)
        studs = shift(b.welded_bolts() if plate=="welded-plate" else b.stud_mesh(),-DROP)
        clear(case,wall,"plate")
        heads = shift(b.bridge_heads(plate),-DROP)
        clear(heads,case,"compact bridge fixing clearance")
        for travel in (0,.5,3,10,20,35,50,57,65,90):
            clear(studs,shift(case,travel),"slide")
        blocked(studs,shift(case,-1),"bearing stops")
        for m in (path,head_path,lock,body,drop):
            for ob in (studs,heads,wall):
                clear(ob,m,"full pin travel and padlock fit")
        for side in (-1,1):
            lower = tm.boolean.intersection([studs,box([14,18,16],[-82,37*side,15.6])])
            clear(lower,shift(keeper,.59),'running gap under lower stud')
            blocked(lower,shift(keeper,1.5),'retention beneath each lower stud')
    print("Passed full pin insertion, both axial stops, shackle and both lower studs on both plates.")


def check(parts):
    lid = shift(b.installed_lid(parts['lid']),TOP_SHIFT)
    gasket = shift(b.installed_gasket(parts),TOP_SHIFT)
    screws = shift(b.fasteners(),TOP_SHIFT)
    pcb = shift(b.pcb_gauge(),BOARD_SHIFT)
    insertion = shift(b.pcb_gauge(95),BOARD_SHIFT)
    # 21.7 mm cells/holder, 0.8 tape, and 5 mm reserved above the pack.
    pack = box([61.5,72,27.5],[0,-17.2,56.05])
    clear(pack,lid,"5 mm pack headroom")
    np.testing.assert_allclose(RIM-(PCB+1.6+22.5),5)
    trial = parts['radar-test']
    filled(trial,annulus(75.9,49.04,.001,3.999),"trial shoulder")
    clear(trial,cylinder(48.96,-1,5),"trial bore")
    # A Ø70 insertion gauge conservatively bounds all six flange corners.
    radar = cylinder(70,5,32)
    clear(radar,shift(pcb,-2.5),"board leads above radar")
    plug,wire = harness()
    for item in (plug,wire,shift(b.membrane(26.25),TOP_SHIFT)):
        for obs in (pcb,pack,lid,gasket,screws):
            clear(item,obs,"solar harness")
    for key in BASES:
        case = parts[key]
        # Compare the actual end walls with the print samples above their feet.
        # The LoRa and Wi-Fi holes are mirror images across the centreline.
        for name,x,side in CONNECTORS:
            if name=="WiFi" and "lora" in key:
                continue
            sample = parts['port-test' if side<0 else 'antenna-test'].copy()
            sample.apply_transform(np.diag([-x/20,-side,1,1]))
            sample.apply_translation([x,side*78,RIM-36])
            zone = box([27.9,22.8,34],[x,side*78.5,RIM-16.9])
            section = tm.boolean.intersection([case,zone])
            # Allow for STL rounding when moving the sample back onto the case.
            delta = section.volume + b.overlap(sample,zone) - 2*b.overlap(sample,section)
            np.testing.assert_allclose(delta,0,atol=.08,err_msg=name+" sample profile")
        for item in (lid,gasket,screws,corner_screws(),pack,insertion,
                     b.ring(22.36,27.64,RIM-3.19,RIM+.1),
                     cylinder(70,5,90),cylinder(48.96,-13,5),plug,wire):
            clear(case,item,key+" stack")
        filled(case,trial,"reinforced radar land")
        filled(case,b.ring(22.3,27.7,RIM-4.2,RIM-3.21),"continuous gasket floor")
        if 'lora' in key:
            filled(case,b.end_axis(cylinder(8,75,77),-20,PORT),"blank Wi-Fi position")
        for _,m,_ in hardware():
            clear(case,m,"installed radar")
        for x,y in b.PCB_MOUNTS.values():
            clear(case,cylinder(2.62,PCB-9.9,PCB+.1,x,y),"board pilot")
            filled(case,annulus(6.9,3.8,PCB-.1,PCB).apply_translation([x,y,0]),"board seat")
        for y in b.ENTRIES:
            if y==26.25 or key.endswith("-three"):
                clear(case,shift(b.membrane(y),TOP_SHIFT),"membrane")
            else:
                filled(case,shift(b.across(16.7,52,53.64,y),TOP_SHIFT),"spare pad")
        for x,y in b.CLAMPS:
            clear(case,cylinder(6.1,-25,RIM-9,x,y),"lid driver")
        for radio,x,side in CONNECTORS:
            if radio=="WiFi" and "lora" in key:
                continue
            service = radio=="M8"
            face,land = 79,2.4
            rear = face-14
            exit_path = b.end_axis(cylinder(8,rear-(10 if service else 12),rear),x,PORT,side)
            seat = annulus(18.9,8.48 if service else 6.58,face-land,face)
            filled(case,b.end_axis(seat,x,PORT,side),radio+" connector land")
            nut_access = b.end_axis(cylinder(18,68,face-land),x,PORT,side)
            clear(case,nut_access,"nut recess")
            clear(case,b.end_axis(cylinder(8.36 if service else 6.46,75,86),x,PORT,side),"bore")
            plug_space = b.end_axis(cylinder(24,80.01,125),x,PORT,side)
            # Gauge both limits of the pocket, then check a 30° turn is blocked.
            corners,per_flat = (11,.30) if service else (13,.20)
            pocket = corners + 2*per_flat/np.cos(np.deg2rad(30))
            gauge = b.hex_prism(pocket-.03,79,80)
            clear(case,b.end_axis(gauge,x,PORT,side),radio+" hex clearance")
            hex_wall = tm.boolean.difference([cylinder(13.9 if service else 15.9,79.01,79.99),
                                              b.hex_prism(pocket+.03,79,80)])
            filled(case,b.end_axis(hex_wall,x,PORT,side),radio+" anti-rotation lip")
            turned = b.hex_prism(corners,79,80,angle=0)
            blocked(case,b.end_axis(turned,x,PORT,side),radio+" anti-rotation")
            fittings = [b.m8_fitting(land)] if service else b.antenna(radio,land)
            installed = [radio_port(o,side) for o in fittings]
            # Fit bulkheads after the PCB. Their tails overhang the edges.
            blocked(installed[0],insertion,radio+" insertion order")
            if not service:
                clear(*installed,radio+" coupling")
            for m in [exit_path,plug_space,*installed]:
                for obstacle in (case,lid,gasket,pcb,pack,screws):
                    clear(m,obstacle,key+" "+radio)
        print("Passed",key,"ports, lid, fasteners, wiring, PCB, pack and factory radar gauges.")
    # Shared checks expect the taller lid plane. Translate the installed
    # geometry together, leaving the original print meshes untouched.
    common = parts.copy()
    for name in b.BEAMS.values():
        common[name] = parts[name].copy().apply_translation([0,TOP_SHIFT,0])
    b.check_logo(common,b.installed_lid(parts["lid"]))
    check_solar(parts)
    check_mount(parts)


RISE = 29
TURNS = (0,90,-90)


def turn(obj, degrees):
    return obj.copy().apply_transform(tm.transformations.rotation_matrix(np.deg2rad(degrees),[0,0,1]))


def corner_screws():
    # M3 × 10. Keep the same 6.8 mm engagement without the old 6 mm feet.
    return shift(b.fasteners(True,foot=0),TOP_SHIFT)


def shoe(parts, side):
    m = parts['shoe' if side==1 else 'shoe-m8'].copy()
    m.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    return turn(shift(m,0,99),0 if side==1 else 180)


def deck(parts):
    return shift(parts['carrier'],90)


def m3_head(seat):
    cap = cylinder(5.5,seat,seat+3)
    socket = b.hex_prism(2.5/np.cos(np.pi/6),seat+1.5,seat+4)
    return tm.boolean.difference([cap,socket])


def slide_lock(side):
    # Ø2.6 root is a gauge for the threaded portion of the M3 × 18.
    return b.end_axis(tm.boolean.union([cylinder(2.6,81,89),cylinder(3,88.55,99),
                                      m3_head(99)]),43.5,57.5,side)


def deck_locks(feet=False):
    """M3 retainers, with a 2.6 mm thread root through the tapped part."""
    if feet:
        pin=tm.boolean.union([cylinder(3,92,96.8),cylinder(2.6,96.8,108),m3_head(108)])
        return tm.util.concatenate([pin.copy().apply_translation([46.5,y,0]) for y in [-70.5,70.5]])
    pin=tm.boolean.union([cylinder(3,81,88.2),cylinder(2.6,88.2,99),m3_head(99)])
    return tm.util.concatenate([b.end_axis(pin.copy(),0,94,s) for s in (-1,1)])


def advance(m,x=0,y=0,z=0):
    return m.copy().apply_translation([x,y,z])


def joint_samples(parts):
    runner=advance(parts['joint-shoe'].copy().apply_transform(
        tm.transformations.rotation_matrix(np.pi/2,[1,0,0])),0,99,78)
    ring=advance(parts['joint-deck'],0,74.5,90)
    foot=advance(parts['joint-foot'].copy().apply_transform(
        tm.transformations.rotation_matrix(-np.pi/2,[1,0,0])),0,64.5,108)
    return runner,ring,foot


def check_joint_samples(parts):
    runner,ring,foot=joint_samples(parts)
    # Same orientation and offsets as the production interfaces. The short
    # deck has the foot socket relocated along the track for the coupon.
    filled(shoe(parts,1),runner,'sample lower rail')
    filled(advance(shift(b.beam_mesh(parts,70.5),RISE),-37),foot,'sample key')
    filled(deck(parts),ring,'sample sockets')
    for dx in (0,5,16,30):
        clear(runner,advance(ring,dx),'trial lower slide')
        clear(ring,advance(foot,dx),'trial upper slide')
    for a,bearing,lock in [(runner,ring,deck_locks()),(ring,foot,advance(deck_locks(True),-37))]:
        clear(a,lock,'sample thread')
        clear(bearing,lock,'sample retainer')
        blocked(a,shift(bearing,1),'sample unfastened uplift')


def check_deck(tray,shoes,fittings):
    locks=deck_locks()
    # Installed from the open side, with the loose cable below the tray.
    for dx in [0,.2,*range(1,137,3)]:
        m=advance(tray,dx)
        for ob in [*shoes,*fittings]:
            clear(m,ob,f'carrier travel at {dx} mm')
    clear(tray,locks,'tip clearance')
    clear(shift(tray,.5),locks,'lower lip engages before screw')
    blocked(advance(tray,1),locks,'carrier withdrawal stop')
    for side,runner in zip((-1,1),shoes):
        clear(runner,shift(tray,.49),'carrier lift clearance')
        blocked(runner,shift(tray,.55),'lip holds without retainer')
        blocked(runner,advance(tray,-.1),'carrier end stop')
        for ob in fittings:
            clear(ob,b.end_axis(cylinder(7,99,190),0,94,side),'carrier lock driver')


def check_support(beam,rotation,ring,locks,shoes,fittings):
    """Feed the second pattern from the antenna end for either side pitch."""
    axis=np.array([0,1,0] if rotation else [1,0,0])
    clear(beam,locks,'foot pilot')
    clear(shift(beam,.55),ring,'upper running clearance')
    clear(shift(locks,.6),ring,'foot retainer rises with key')
    blocked(shift(beam,.7),ring,'foot cannot lift without retainer')
    blocked(advance(beam,*(-.15*axis)),ring,'foot closed stop')
    blocked(advance(locks,*axis),ring,'foot withdrawal stop')
    # With the retainer entirely withdrawn the key exits through the open end.
    clear(advance(beam,*(143*axis)),ring,'spacer fully out')
    for d in [0,.2,*range(1,143,4)]:
        m=advance(beam,*(d*axis))
        for ob in [ring,*shoes,*fittings]:
            clear(m,ob,f'foot travel at {d} mm')


def panel_wire(angle):
    # Centre exit on the trial panel. Turn in the gap under the carrier,
    # with the external drip loop separate from the removable hardware.
    z = 102+33+90*np.sin(np.deg2rad(angle))
    wire=b.lead([(54,40.9),(64,40.9),(76,16),(96,16),(96,81),(72,81),
                 (16,81),(0,81),(0,108),(0,z)])
    v=wire.vertices
    v[:,1]-=26.25*np.clip((72-v[:,0])/56,0,1)*np.clip((v[:,2]-55)/20,0,1)
    return wire


def check_solar(parts):
    case=parts['base']
    lid=shift(b.installed_lid(parts['lid']),TOP_SHIFT)
    cover=tm.util.concatenate([lid,corner_screws(),shift(b.fasteners(),TOP_SHIFT)])
    tray=deck(parts)
    check_joint_samples(parts)
    anchors=deck_locks()
    shoes=[shoe(parts,s) for s in (-1,1)]
    coupon=parts['receiver-test'].copy().apply_translation([42,80,10])
    key=parts['key-test'].copy().apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
    key.apply_translation([43.3,99,32.8])
    filled(case,tm.boolean.intersection([coupon,box([18,12,48],[42,83,37])]),'socket coupon')
    filled(shoes[1],key,'front key coupon')
    clear(key,coupon,'slider sample')
    clear(coupon,slide_lock(1),'trial stop pilot')
    blocked(shift(key,1),coupon,'trial uplift')
    fittings=[radio_port(b.m8_fitting(2.4),-1)]
    for radio in b.ANTENNAS:
        fittings.extend(radio_port(p,1) for p in b.antenna(radio,2.4))
    for _,x,s in CONNECTORS:
        fittings.append(b.end_axis(cylinder(24,80.01,125),x,PORT,s))
    check_deck(tray,shoes,fittings)
    print('Passed assembly slides, free lift and both lower rail stops.')
    for side,runner in zip((-1,1),shoes):
        lock=slide_lock(side)
        clear(case,lock,'blind side lock')
        clear(runner,lock,'M3 lock shank')
        clear(shift(runner,.7),lock,'key seats before lock shank')
        blocked(runner.copy().apply_translation([1,0,0]),lock,'stop withdrawal')
        blocked(case,runner.copy().apply_translation([-.25,0,0]),'closed slide end')
        blocked(case,shift(runner,1),'uplift shoulder')
        blocked(case,shift(runner,0,2*side),'dovetail return')
        for ob in [runner,cover,case,*fittings]:
            clear(anchors,ob,'M3 carrier locks')
            clear(tray,ob,'independent carrier')
        for ob in fittings:
            clear(ob,b.end_axis(cylinder(7,99,180),43.5,57.5,side),'lock driver')
        # Lower outboard, push inward, then slide 14.5 mm towards the bridge.
        path=[(14.5,10,z) for z in (80,50,30,20,10,5)]
        path.extend((14.5,y,0) for y in range(10,0,-1))
        path.extend((x,0,0) for x in np.linspace(14.5,0,30))
        for x,y,z in path:
            step=runner.copy().apply_translation([x,y*side,z])
            for obstacle in [case,cover,*fittings]:
                clear(step,obstacle,f'slide {side} at {x},{y},{z}')
    for angle in b.BEAMS:
        wire=panel_wire(angle)
        plane=lambda m: shift(b.inclined(m,angle),TOP_SHIFT+RISE)
        panel=plane(box([180,200,6],[0,0,3]))
        beams=[shift(b.beam_mesh(parts,y,angle),RISE) for y in (-70.5,70.5)]
        for beam,y in zip(beams,(-70.5,70.5)):
            np.testing.assert_allclose(beam.bounds[0,2],97,atol=.001)
            clear(beam,shift(panel,.002),'panel seat')
            for x in (-24,24):
                clear(beam,plane(cylinder(4.5,-11,1,x,y)),'M4 panel bolt')
                clear(beam,plane(cylinder(8,-12,-8.01,x,y)),'M4 panel head')
                filled(beam,plane(box([2,4,.5],[x+5,y,-.35])),'panel land')
        for ob in [tray,cover,case,*shoes,anchors]:
            clear(wire,ob,'solar harness')
        for rotation in TURNS:
            bolts=turn(deck_locks(True),rotation)
            supports=[turn(beam,rotation) for beam in beams]
            for support,y in zip(supports,(-70.5,70.5)):
                check_support(support,rotation,tray,bolts,shoes,fittings)
                driver=turn(cylinder(7,108.1,207,46.5,y),rotation)
                clear(support,driver,'foot driver before panel fitting')
                clear(support,wire,'lead past support')
            clear(bolts,wire,'lead past feet')
            for m in [turn(panel,rotation),*supports,bolts]:
                for ob in [tray,anchors,*shoes,cover,*fittings,box([50,450,500],[-133,0,180])]:
                    clear(m,ob,f'{angle}° tilt at {rotation}°')
            print(f'Passed {angle}° tilt at {rotation}° with sealed lid, sockets, wire and bridge.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only',action='store_true')
    args = parser.parse_args()
    parts = b.load(ROOT/'stl')
    if args.check_only:
        parts.update(load(ROOT/'stl'))
        check(parts)
        return
    with tempfile.TemporaryDirectory() as work:
        for key,name in FILES.items():
            subprocess.run([os.getenv('OPENSCAD','openscad'),'--hardwarnings','-o',
                            str(Path(work)/(name+'.stl')),'-D',f'part="{key}"',
                            str(ROOT/'src/compact.scad')],check=True)
        parts.update(load(Path(work)))
        check(parts)
        for key,name in FILES.items():
            parts[key].export(ROOT/'stl'/(name+'.stl'))


if __name__=='__main__':
    main()
