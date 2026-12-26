// Shared visual finishes for inspection and presentation. Match component
// names, never the original GLB colour (several unrelated parts share it).
// Printed white ASA has a subtle cream tint in both viewer lighting setups.
const white = {color:0xf3f1eb, metalness:0, roughness:.58, surface:'asa'}
export const accents = {Blue:0x0963c4, Grey:0x777f85, Black:0x202326, Brown:0x874c2c, Green:0x20784a}
const accent = {color:accents.Blue, metalness:0, roughness:.49, surface:'asa'}
const cable = {color:0x393d41, metalness:0, roughness:.52}
const rubber = {color:0x282b2d, metalness:0, roughness:.79}
const connector = {color:0x111419, metalness:0, roughness:.52}
const plate = {color:0xa9b3bc, metalness:.86, roughness:.38}
const steel = {color:0xdbe1e7, metalness:.91, roughness:.27}
const clamp = {color:0x8e9aa6, metalness:.87, roughness:.31}

function finishFor(name){
  // Full inspection groups the same hardware by removable assembly.
  const n=name.replace(/^(Mount|HomeBox|Pod(?=_(Pod_|Hood_|Gasket_|Lugs_|CapFix_))|Link|Wiring16|Battery1[46]|Board1[46]|TestBack|TestBolts)_/,'')
  if(/^(HomeMount|Body_Shell|B1[46]Case|Lid|Lid_Cover|Body_Holder|Box_Unify|Box_Lid|Pod_Sleeve|Hood_Cap|Battery_?(base|frame)|Frame|DFFrame|A\d+D\d+H[01]|Solar_(Support[01]|P105Adapter)|Rail(PV|DF)(Channel|Previous)|Test(Cut)?(Fork|Lugs))$/.test(n))return white
  if(/^(Front_Tree|Tree|Brace|Clip\d+|Lid_Clip\d+|Pin[01]|Test(Cut)?Pin|Solar_(AntennaBrace|CradlePin[01]))$/.test(n))return accent
  if(/^(A\d+D\d+(Lead|Parked)|DFLead|Solar_LeadAway|Jumper_Cable|Lead_(PV|GND|Jacket)|Tail_Main|(LoRa|WiFi)_Tail|BatteryUSBWire\d+|RadarWire_.*|Cap_Tether)$/.test(n))return cable
  // B16Port13 is the panel socket seal in the compact inspection mesh.
  if(/^(Entry_Washer|GlandWasher|MainPort_Seal|B16Port13|Gasket_(Pod|Closed)|Radar_?FaceSeal|Seal)$/.test(n))return rubber
  if(/^(Jumper_(MainPort(Barrel|Grip|Collar|Ring)|A3Boot)|Tail_MainBoot)$/.test(n))return connector
  if(/^(Bracket_Plate|Plate_|Ends_)/.test(n))return plate
  if(/^(Bracket_Strip|Strips_|Jam_)/.test(n))return clamp
  if(/^(Bracket_|Studs_|Nuts_|Bolts_|Pin_(Keeper|Retainer)|Lock_|Lugs_|CapFix_|Board_?(Screw|J18Screw)|M8_Port|LoRa_Port|(LoRa|WiFi)_RPSMA|B1[46]Port[0256]$)/.test(n))return steel
}

export function isAccent(name){
  return finishFor(name)===accent
}

export function applyFinish(name,material){
  const spec=finishFor(name)
  if(!spec)return
  material.color.setHex(spec.color)
  material.metalness=spec.metalness
  material.roughness=spec.roughness
  return spec.surface || 'hardware'
}

// Approximate the soft shadow in the engraved floors. The pod is printed in
// one colour. Both CAD frames have +Y up, but the printed plate faces +Z.
export function shadePodRecesses(part){
  if(!part.name.endsWith('Pod_Sleeve'))return
  const g=part.geometry
  if(!g.boundingBox)g.computeBoundingBox()
  const depth=part.name.startsWith('TestBack_')?'z':'x'
  const pos=g.attributes.position
  const colours=pos.clone()
  for(let i=0;i<pos.count;i++){
    const d=1000*(pos.getComponent(i,depth==='x'?0:2)-g.boundingBox.min[depth])
    const v=1000*(pos.getY(i)-g.boundingBox.min.y)-33.5
    const pulse=v>38 && v<47 && Math.abs(d-13.65)<.01
    const warning=v>-32 && v<-18 && Math.abs(d-32)<.01
    const shade=pulse||warning ? .45 : 1
    colours.setXYZ(i,shade,shade,shade)
  }
  g.setAttribute('color',colours)
  part.material.vertexColors=true
}
