"""Nominal capture and unchanged-shell checks; no physical load rating."""
from pathlib import Path
import hashlib,json
import study as s
import dovetail as d
from check import check_tree,check_warning,read

def verify():
    # Existing sockets must accept the relieved male throughout insertion,
    # including a small vertical print/alignment allowance at the final seat.
    socket,tail=d.socket(),d.tail()
    for dx in s.np.linspace(0,d.TRAVEL,45):
        for dz in (-.2,0,.2):
            s.b.clear(socket,s.move(tail,dx,0,dz),'hand-fit insertion')
        # The broad back face can sit 0.30 mm closer to the cavity floor
        # throughout insertion, leaving 0.05 mm nominal reserve.
        s.b.clear(socket,s.move(tail,dx,-.3,0),'back-face insertion allowance')
    assert abs(tail.bounds[0,1]-82-d.BACK_RELIEF)<.00001
    assert tail.is_volume and tail.body_count==1
    records=[]
    for board in ('B14','B16'):
        p=s.parts(board);shell=p['Case']
        # The continuous outside face must be genuinely coplanar. A nominal
        # draft approximation previously left 0.0002 mm steps and thin faces.
        vertices=shell.vertices
        error=abs(abs(vertices[:,0])-d.side_plane(vertices[:,2]))
        join=(abs(vertices[:,1])>=67)&(abs(vertices[:,1])<=88.51)
        join &= (vertices[:,2]>=2)&(vertices[:,2]<=62.001)&(error<.001)
        assert join.sum()>20
        assert error[join].max()<.00005,(board,'socket side seam',error[join].max())
        triangles=shell.triangles
        near=(abs(abs(triangles[:,:,0])-d.side_plane(triangles[:,:,2]))<.001).all(1)
        near &= (abs(triangles[:,:,1])>=67).all(1)&(abs(triangles[:,:,1])<=88.51).all(1)
        near &= (triangles[:,:,2]>=2).all(1)&(triangles[:,:,2]<=62.001).all(1)
        assert not (near & (abs(shell.face_normals[:,0])<.99)).any(),(board,'thin face along socket join')
        cheeks=s.tm.boolean.union([d.corner_bridge(),s.rot(d.corner_bridge(),180)])
        for name,fixture in s.fixtures(board,p).items():
            if name!='Case':s.b.clear(cheeks,fixture,'flat cheek versus '+board+' '+name)
        for z in (12,24,40,60):
            x=51-(69.8-z)*s.np.tan(s.np.radians(.75))-.05
            for sx in (-1,1):
                for sy in (-1,1):
                    s.b.filled(shell,s.b.box([.04,.04,.04],[sx*x,sy*75.45,z]),'closed corner void')
        check_tree(shell)
        # Limit the visibility check to the actual housing, with no legacy shoes.
        check_warning({'Case':shell,'Lid':p['Lid']},board)
        old=read(board,legacy=True)
        # No changes to the PCB space, seal, warning or mounting tracks.
        # Socket heels overlap the outside of the dry wall at Y76..79;
        # compare only the protected interior and the complete roof/rim.
        # The full drafted inner cavity, including its rounded corners.
        # New exterior cheeks may fill the outside corner without entering it.
        points=[]
        for z in (2.4,69.8):
            radius=7-(69.8-z)*s.np.tan(s.np.radians(.75))
            for sx,sy,start in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
                for angle in s.np.linspace(start,start+90,33):
                    t=s.np.radians(angle)
                    points.append([sx*44+radius*s.np.cos(t),sy*68+radius*s.np.sin(t),z])
        cavity=s.tm.convex.convex_hull(s.np.array(points))
        protected=s.tm.boolean.union([cavity,s.b.box([240,200,50],[0,0,90])])
        a,b=[s.tm.boolean.intersection([m,protected]) for m in (old,shell)]
        assert abs(a.volume-b.volume)<.02,(board,a.volume-b.volume)
        assert s.tm.boolean.difference([a,b]).volume<.02
        assert s.tm.boolean.difference([b,a]).volume<.02
        assert shell.extents[1]<=177.001
        cheek=d.corner_bridge()
        plane=d.side_plane(cheek.vertices[:,2])
        assert s.np.all(abs(cheek.vertices[:,0])<=plane+.0001)
        assert cheek.bounds[1,1]<=81.601
        # The transition must not flare sideways beyond the holder body.
        neck=s.crop(cheek,[200,5.3,80],[0,78.85,40])
        assert s.tm.boolean.difference([neck,d.socket_bodies()]).volume<.02
        for angle,heading,pair in s.model(p):
            for holder in pair:
                lower=s.crop(holder,[300,300,76],[0,0,38])
                assert lower.bounds[0,0]>=-54 and lower.bounds[1,0]<=54
            for centre in d.CENTRES:
                bounds=d.socket_bodies().bounds
                assert bounds[0,0]>=-54 and bounds[1,0]<=54
            # The linked pair must hit a closed stop in either translation
            # direction. Rotations sample rocking about the foot height.
            for axis in __import__('numpy').eye(3):
                for sign in (-1,1):
                    delta=axis*sign*.6
                    assert sum(s.b.overlap(s.move(m,*delta),shell) for m in pair)>.1
                    rotation=s.tm.transformations.rotation_matrix(
                        __import__('numpy').radians(sign),axis,point=[0,0,d.Z])
                    assert sum(s.b.overlap(m.copy().apply_transform(rotation),shell) for m in pair)>.1
            for panel in (False,True):
                frame=s.place(s.cradle.cradle(panel),angle,heading)
                for holder in pair:
                    side=1 if holder.vertices[:,1].mean()>0 else -1
                    s.b.clear(s.move(holder,side,0,0),shell,'unlinked release')
                    s.b.blocked(s.move(holder,side,0,0),frame,'linked release')
            records.append(dict(board=board,angle=angle,heading=heading))
        print(board,'protected geometry and capture passed',flush=True)
    report=dict(status='Relieved foot CAD capture verified; previous tight print split a case; revised physical fit pending',
        engagement_mm=d.ENGAGEMENT,previous_engagement_mm=7.82,centres_mm=d.CENTRES,
        taper_mm_per_mm=d.TAPER,assembly_travel_mm=d.TRAVEL,
        male_face_relief_mm=d.FIT_CLEARANCE,checked_vertical_insertion_offset_mm=.2,
        male_back_relief_mm=d.BACK_RELIEF,back_gap_mm=.2+d.BACK_RELIEF,
        case_width_mm=177,compatible_with_existing_dovetail_cases=True,
        incompatible_with_earlier_spring_catch_cases=True,
        checks=['protected shell interior and rim unchanged','B16 warning and tree fit','lower posts and sockets inside the main case side planes','socket side joins coplanar within 0.00005 mm with no steep sliver faces','flat drafted side cheeks stay behind the dovetail head','case attachment no wider than the socket body','no vertical triangular voids behind the case corners',
                'linked pair translations +/-0.6 mm and rotations +/-1 degree on all axes',
                'unlinked upright can slide out; both cradles block independent withdrawal'],
        configurations=records,
        limitation='Rigid CAD interference is not a physical fit, structural or wind rating. Secure the cradle and both upper pins before relying on retention.',
        source_sha256={name:hashlib.sha256((d.HERE/name).read_bytes()).hexdigest()
                       for name in ('dovetail.py','limbs.py','joint.py','study.py','motion.py','dovetail_check.py')})
    (d.HERE/'dovetail-validation.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':verify()
