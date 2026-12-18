"""Extract display geometry in KiCad coordinates and millimetres."""
import pcbnew as k
from sexp import parse, findall, fp_ref
from partheight import height

def snapshot(path, include_edge=False):
    heights = {fp_ref(f): height(f,path.parent) for f in findall(parse(path.read_text()),'footprint')}
    pcb = k.LoadBoard(str(path))
    items, pads, tracks = {}, [], []

    def mm(v):
        return round(k.ToMM(v),4)

    for f in pcb.GetFootprints():
        ref=f.GetReference()
        back=f.IsFlipped()
        pos=f.GetPosition()
        fab=[g.GetBoundingBox() for g in f.GraphicalItems()
             if g.GetLayer()==(k.B_Fab if back else k.F_Fab) and isinstance(g,k.PCB_SHAPE)]
        if fab:
            rect=fab[0]
            for other in fab[1:]:
                rect.Merge(other)
            xy=rect.GetCenter()
            box=[mm(xy.x),mm(xy.y),mm(rect.GetWidth()),mm(rect.GetHeight())]
        else:
            box=[mm(pos.x),mm(pos.y),0,0]
        if not f.IsDNP():
            items[ref]=[mm(pos.x),mm(pos.y),int(f.GetOrientationDegrees()),int(back),*box,round(heights[ref] or 0,3)]
        for p in f.Pads():
            a=p.GetPosition()
            w,h=map(mm,p.GetSize())
            if round(p.GetOrientationDegrees())%180:
                w,h=h,w
            pads.append([mm(a.x),mm(a.y),w,h,int(back),mm(p.GetDrillSize().x)])
    for t in pcb.GetTracks():
        if not isinstance(t,k.PCB_VIA) and t.GetLayer()==k.F_Cu:
            tracks.append([*map(mm,t.GetStart()),*map(mm,t.GetEnd()),mm(t.GetWidth())])

    result=dict(items=items,pads=pads,tracks=tracks)
    if include_edge:
        # B14 Edge.Cuts is a single loop of short directed segments.
        edges={}
        for g in pcb.GetDrawings():
            if g.GetLayer()!=k.Edge_Cuts:
                continue
            assert g.GetShapeStr()=='Line'
            a,b=tuple(map(mm,g.GetStart())),tuple(map(mm,g.GetEnd()))
            assert a not in edges
            edges[a]=b
        start=min(edges)
        edge=[start]
        while edges:
            edge.append(edges.pop(edge[-1]))
        assert edge.pop()==start
        result['edge']=edge
    return result
