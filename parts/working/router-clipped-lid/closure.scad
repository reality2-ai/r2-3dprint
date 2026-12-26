// Shared sensor-clip router. Production geometry is the single source of truth.
use <../../current/router-heltec/src/router_heltec_case.scad>
part="closed";
if(part=="base") base();
else if(part=="lid") lid();
else if(part=="clip") lid_clip_print();
else if(part=="parameters") echo(CLOSURE=router_closure_spec());
else if(part=="closed") assembly(0);
else if(part=="open") assembly(22);
else if(part=="envelopes") {hardware(); cable_envelopes();}
