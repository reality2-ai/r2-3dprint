// The GLB stores the displacement from flat to bowed at each panel vertex.
// Derive each pose from the flat mesh so reversing the slider is repeatable.
const flat = new WeakMap()
export function bowPanel(geometry, amount) {
    const {position, _bow} = geometry.attributes
    if (!_bow || (!amount && !flat.has(geometry))) return
    if (!flat.has(geometry)) flat.set(geometry, position.array.slice())
    const original = flat.get(geometry)
    for (let i=0; i<original.length; i++) position.array[i]=original[i]+amount*_bow.array[i]
    position.needsUpdate=true
    geometry.boundingSphere=geometry.boundingBox=null
}
