"""CAD preview from the checked print meshes. Requires VTK and build dependencies."""
from math import cos, radians, sin

import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray

import numpy as np
import trimesh as tm

from build import ENTRIES, membrane, harness, panel_lead, track_sections, router_inlay, ANTENNAS, PORT_Z, fasteners, installed_gasket, seal_section, antenna, m8_fitting, welded_bolts, pin, ROOT, beam_mesh, box, cylinder, bracket_mesh, inclined, installed_lid, load, main_pcb, radar_pcb, padlock

window = vtk.vtkRenderWindow()
window.SetOffScreenRendering(1)
window.SetSize(1680, 1440)
window.SetMultiSamples(0)
parts = load(ROOT / "stl")
shell, cover, dark = "427283", "e1e9e6", "384651"


def view(bounds, centre, eye, scale):
    scene = vtk.vtkRenderer()
    window.AddRenderer(scene)
    scene.SetViewport(*bounds)
    scene.UseSSAOOn()
    scene.SetSSAORadius(5)
    scene.SetSSAOBias(0.05)
    scene.SetSSAOKernelSize(128)
    scene.SSAOBlurOn()
    scene.SetBackground(.956, .968, .972)
    camera = scene.GetActiveCamera()
    camera.SetFocalPoint(0, 0, centre)
    camera.SetPosition(*eye)
    camera.SetViewUp(0, 0, 1)
    camera.ParallelProjectionOn()
    camera.SetParallelScale(scale)
    lights = vtk.vtkLightKit()
    lights.SetKeyLightAzimuth(-42)
    lights.SetKeyLightElevation(55)
    lights.SetKeyToFillRatio(3)
    lights.MaintainLuminanceOn()
    lights.AddLightsToRenderer(scene)
    return scene


def add(scene, mesh, color, offset=(0, 0, 0)):
    points = vtk.vtkPoints()
    points.SetData(numpy_to_vtk(np.asarray(mesh.vertices + offset), deep=True))
    poly = vtk.vtkPolyData()
    poly.SetPoints(points)
    cells = vtk.vtkCellArray()
    cells.SetData(3, numpy_to_vtkIdTypeArray(mesh.faces.ravel().astype(np.int64), deep=True))
    poly.SetPolys(cells)
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputData(poly)
    normals.SetFeatureAngle(32)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normals.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    paint = actor.GetProperty()
    paint.SetColor(*(v/255 for v in bytes.fromhex(color)))
    paint.SetAmbient(.24)
    paint.SetDiffuse(.81)
    paint.SetSpecular(.10)
    paint.SetSpecularPower(24)
    scene.AddActor(actor)
    scene.ResetCameraClippingRange()


def stack(scene):
    add(scene, parts["base"], shell)
    add(scene, installed_lid(parts["lid"]), cover, [0, 0, 348])
    add(scene, router_inlay(), "10783e", [0, 0, 360])
    add(scene, installed_gasket(parts,False), "ed642e", [0,0,295])
    add(scene, main_pcb(), "20846f", [0, 0, 208])
    # Unflip the printed contact frame, then turn the cell axes along Y.
    z = 310
    for part in ("base", "frame"):
        path = ROOT.parent / f"battery-holder/stl/battery-3-protected-two-part-{part}.stl"
        holder = tm.load_mesh(path)
        if part == "frame":
            holder.apply_transform(np.diag([1, -1, -1, 1])).apply_translation([0, 61.5, 20.7])
        holder.apply_transform(tm.transformations.rotation_matrix(radians(90), [0, 0, 1]))
        add(scene, holder, "efbc6a", [30.75, -47.2, z])
    for x in (-20, 0, 20):
        cell = cylinder(18.5, -34.5, 34.5)
        cell.apply_transform(tm.transformations.rotation_matrix(radians(90), [1, 0, 0]))
        add(scene, cell, "167c87", [x, -17.2, z+12.45])
    radar(scene, 150)


def radar(scene, lift=0):
    add(scene, radar_pcb(), "e59f32", [0, 0, lift])


def mounted(scene):
    add(scene, parts["base"], shell)
    add(scene, installed_lid(parts["lid"]), cover)
    add(scene, router_inlay(), "10783e")
    add(scene, fasteners(), dark)
    add(scene, fasteners(True), dark)
    radar(scene)
    add(scene, bracket_mesh(parts), "364357")
    add(scene, welded_bolts(), "adbdc7")
    add(scene, pin(), "cf932e")
    add(scene, m8_fitting(), "a5acb3")
    add(scene, membrane(ENTRIES[0]), "efad40")
    add(scene, panel_lead(25), "dd7136")
    for radio in ANTENNAS:
        fitting, whip = antenna(radio)
        add(scene, fitting, "cf932e")
        add(scene, whip, "303a45" if radio=="LoRa" else "475965")
    for y in (-70.5, 70.5):
        add(scene, beam_mesh(parts, y), "437d87")
    add(scene, inclined(box([180, 200, 6], [0, 0, 3])), "bbc8ce")
    add(scene, inclined(box([172, 192, .4], [0, 0, 6.2])), "1a2a42")
    for col in range(6):
        for row in range(8):
            cell = box([26.7, 22.5, .4], [(col-2.5)*28, (row-3.5)*23.5, 6.5])
            add(scene, inclined(cell), "315384" if col % 2 else "335989")
    metal, body = padlock()
    add(scene, metal, "c2994b")
    add(scene, body, "efac46")


def save(name):
    window.Render()
    capture = vtk.vtkWindowToImageFilter()
    capture.SetInput(window)
    capture.Update()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(ROOT / f"images/{name}.png"))
    writer.SetInputConnection(capture.GetOutputPort())
    writer.Write()


stack(view([0, 0, .45, 1], 212, [240, -380, 365], 293))
inside = view([.45, .5, 1, 1], 30, [105, -95, 600], 140)
add(inside, parts["base"], shell)
add(inside, installed_gasket(parts,False), "ed642e")
sample = view([.45, 0, 1, .5], 25, [155, -300, 330], 50)
add(sample, parts["radar-test"], shell)
radar(sample, 18)
save("fit")
window.GetRenderers().RemoveAllItems()
window.SetSize(1920, 1050)
mounted(view([0, 0, .56, 1], 98, [480, 330, 250], 186))
side = view([.56, .5, 1, 1], 100, [0, -600, 100], 135)
mounted(side)
add(side, box([18, 270, 315], [-120, 0, 80]), "c5ccc9")
rail = view([.56, 0, 1, .50], 28, [300, -240, 240], 114)
rail.GetActiveCamera().SetFocalPoint(-80, 0, 28)
add(rail, bracket_mesh(parts), "425368")
add(rail, welded_bolts(), "adbdc7")
save("mount")

# Cross-section through the integrated dielectric surface and bare board.
window.GetRenderers().RemoveAllItems()
window.SetSize(1440, 820)
section = view([0, 0, 1, 1], 23, [450, 0, 23], 30)
slice_box = box([.6, 158, 65], [0, 0, 19])
add(section, tm.boolean.intersection([parts["base"], slice_box]), shell)
add(section, tm.boolean.intersection([main_pcb(), slice_box]), "20846f")
add(section, tm.boolean.intersection([radar_pcb(), slice_box]), "efad40")
# A thin reference plane shows both the lens tip and the floor on the bed.
add(section, box([.6, 130, 1.5], [0, 0, -.75]), "87949c")
save("section")

window.GetRenderers().RemoveAllItems()
window.SetSize(1100, 780)
outside=view([0, 0, 1, 1], 9, [125,-270,-255], 40)
light=vtk.vtkLight()
light.SetPosition(130,-120,-210)
light.SetFocalPoint(0,0,4)
light.SetIntensity(1.2)
outside.AddLight(light)
add(outside, parts['radar-test'], shell)
save("lens")


window.GetRenderers().RemoveAllItems()
window.SetSize(1680, 900)
for i,closed in enumerate((False,True)):
    joint = view([i/2,0,(i+1)/2,1], 3 if not closed else 0, [80,-440,90], 19)
    for (_,mesh),colour in zip(seal_section(parts,closed),(shell,cover,"ed642e")):
        add(joint,mesh,colour)
save("seal")


window.GetRenderers().RemoveAllItems()
window.SetSize(1120, 920)
clamped = view([0,0,1,1], 85, [0,-90,620], 103)
add(clamped, parts["base"], shell)
add(clamped, installed_lid(parts["lid"]), cover)
add(clamped, router_inlay(), "10783e")
add(clamped, fasteners(), dark)
save("lid")

# Look at the two outside walls before the fittings are installed.
window.GetRenderers().RemoveAllItems()
window.SetSize(1560, 540)
for i,(x,y) in enumerate([(-20,-78),(0,78)]):
    z = PORT_Z
    end = view([i/2,0,(i+1)/2,1], z, [x+80, y*6, z+44], 30)
    end.GetActiveCamera().SetFocalPoint(x, y, z)
    end.UseSSAOOff()
    light = vtk.vtkLight()
    light.SetPosition(x-140, y*3, z+120)
    light.SetFocalPoint(x, y, z)
    light.SetIntensity(.9)
    end.AddLight(light)
    # Highlight only the annular contact faces at the bottom of each hex.
    base = parts["base"]
    at_wall = np.all(np.isclose(base.triangles[:,:,1], y, atol=.001), axis=1)
    centres = base.triangles_center
    seats = at_wall & (np.hypot(abs(centres[:,0])-20, centres[:,2]-z) < 7)
    add(end, base.submesh([~seats], append=True), shell)
    add(end, base.submesh([seats], append=True), "edb864")
save("ports")

window.GetRenderers().RemoveAllItems()
window.SetSize(1440, 760)
cuts = view([0, 0, 1, 1], 0, [0,-400,0], 22)
cuts.UseSSAOOff()
track, bolt = track_sections(parts)
add(cuts, track, shell)
add(cuts, bolt, "e9a238")
save("tracks")

# Look straight at the three membrane seats, then show the internal route.
window.GetRenderers().RemoveAllItems()
window.SetSize(1700, 830)
wall = view([0,0,.5,1], 45, [450,30,100], 97)
add(wall,parts["base-three"],shell)
add(wall,installed_lid(parts["lid"]),cover)
add(wall,router_inlay(),"10783e")
for i,y in enumerate(ENTRIES):
    add(wall,membrane(y),"c2cfce" if i else "efad40")
top = view([.5,0,1,1], 48, [165,-80,690], 110)
add(top,parts["base"],shell)
add(top,main_pcb(),"20846f")
add(top,membrane(ENTRIES[0]),"efad40")
plug,wire=harness()
add(top,plug,"fff6dd")
add(top,wire,"dd7136")
save("entries")
