import { accents, isAccent } from './finishes.js'

// Each viewer owns its own cloned materials, including the weathered ones.
// Only update their base colour so geometry, lighting and camera stay put.
export function colourSelector(parts, render){
    const palette=document.querySelector('#accents')
    const targets=parts.filter(p=>isAccent(p.name))
    const current=document.createElement('span')
    palette.append(current)
    const buttons=Object.entries(accents).map(([name,hex])=>{
        const button=document.createElement('button')
        button.title=name
        button.setAttribute('aria-label',name)
        button.style.setProperty('--swatch','#'+hex.toString(16).padStart(6,'0'))
        button.onclick=()=>{
            select(name)
            render()
            // File URLs may not permit rewriting the query string.
            if(/^https?:$/.test(location.protocol)){
                const url=new URL(location.href)
                if(name==='Blue')url.searchParams.delete('colour')
                else url.searchParams.set('colour',name.toLowerCase())
                history.replaceState(history.state,'',url)
            }
        }
        palette.append(button)
        return button
    })
    function select(name){
        for(const p of targets)p.material.color.setHex(accents[name])
        for(const button of buttons)button.setAttribute('aria-pressed',button.title===name)
        current.textContent=name
    }
    const requested=new URLSearchParams(location.search).get('colour')?.toLowerCase()
    select(Object.keys(accents).find(name=>name.toLowerCase()===requested)||'Blue')
    return ()=>{palette.hidden=!targets.some(p=>p.visible)}
}
