// Recess cutter, read from +Z with +Y up. Fixed strokes keep the same
// counters and spacing on machines with different fonts. All sizes in mm.
module sensor_warning(depth=0.4) {
    lines=["SENSOR ONLY", "NO ETHERNET", "NO PoE"];
    // Stroke centres in a 1.7 x 3 mm grid, 0.64 mm strokes on 3 mm pitch.
    function strokes(c) =
        c=="S" ? [[[1.7,3],[.35,3],[0,2.65],[0,1.85],[.35,1.5],[1.35,1.5],[1.7,1.15],[1.7,.35],[1.35,0],[0,0]]] :
        c=="E" ? [[[1.7,3],[0,3],[0,0],[1.7,0]],[[0,1.5],[1.45,1.5]]] :
        c=="N" ? [[[0,0],[0,3],[1.7,0],[1.7,3]]] :
        c=="O" ? [[[0,.4],[0,2.6],[.4,3],[1.3,3],[1.7,2.6],[1.7,.4],[1.3,0],[.4,0],[0,.4]]] :
        c=="R" || c=="P" ? concat([[[0,0],[0,3],[1.35,3],[1.7,2.65],[1.7,1.85],[1.35,1.5],[0,1.5]]],
                                   c=="R" ? [[[.6,1.5],[1.7,0]]] : []) :
        c=="L" ? [[[0,3],[0,0],[1.7,0]]] :
        c=="Y" ? [[[0,3],[.85,1.5],[1.7,3]],[[.85,1.5],[.85,0]]] :
        c=="T" ? [[[0,3],[1.7,3]],[[.85,3],[.85,0]]] :
        c=="H" ? [[[0,0],[0,3]],[[1.7,0],[1.7,3]],[[0,1.5],[1.7,1.5]]] :
        c=="o" ? [[[0,.35],[0,1.7],[.35,2.05],[1.35,2.05],[1.7,1.7],[1.7,.35],[1.35,0],[.35,0],[0,.35]]] :
        assert(c==" ") [];
    translate([0,0,-depth]) linear_extrude(depth+.12)
        for (i=[0:2]) let(line=lines[i])
            for (j=[0:len(line)-1])
                translate([(j-(len(line)-1)/2)*3-.85,(1-i)*4.8-1.5])
                    for (path=strokes(line[j]), k=[1:len(path)-1])
                        hull() for (p=[path[k-1],path[k]]) translate(p) circle(r=.32,$fn=12);
}
