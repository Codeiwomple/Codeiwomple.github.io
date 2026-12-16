(()=>{
const examples = [[{"stock": 285.13109837961144, "free": 315.4610983796115}, {"stock": 267.26619973104647, "free": 339.65619973104646}], [{"stock": 270.4726187018182, "free": 296.0626187018182}, {"stock": 255.05860567945018, "free": 303.65860567945015}]]
const checkpoints = [{"id": "film-A29-512000-3000", "step": "386", "checkpoint": "0", "x": "-0.2582698", "y": "-0.00394459", "vx": "0.014108637", "vy": "-0.038254343", "angle": "0.0215031", "spin": "0.008689832", "leg 0": "0.0", "leg 1": "0.0", "Coast": "0.25021464", "Left": "0.24977872", "Main": "0.25007156", "Right": "0.24993512", "preferred": "Coast"}, {"id": "film-A29-512000-3000", "step": "386", "checkpoint": "128000", "x": "-0.2582698", "y": "-0.00394459", "vx": "0.014108637", "vy": "-0.038254343", "angle": "0.0215031", "spin": "0.008689832", "leg 0": "0.0", "leg 1": "0.0", "Coast": "0.21692671", "Left": "0.230252", "Main": "0.3209917", "Right": "0.23182966", "preferred": "Main"}, {"id": "film-A29-512000-3000", "step": "386", "checkpoint": "256000", "x": "-0.2582698", "y": "-0.00394459", "vx": "0.014108637", "vy": "-0.038254343", "angle": "0.0215031", "spin": "0.008689832", "leg 0": "0.0", "leg 1": "0.0", "Coast": "0.45079485", "Left": "0.004929928", "Main": "0.15855436", "Right": "0.38572088", "preferred": "Coast"}, {"id": "film-A29-512000-3000", "step": "386", "checkpoint": "384000", "x": "-0.2582698", "y": "-0.00394459", "vx": "0.014108637", "vy": "-0.038254343", "angle": "0.0215031", "spin": "0.008689832", "leg 0": "0.0", "leg 1": "0.0", "Coast": "0.19687332", "Left": "0.001192048", "Main": "0.20970313", "Right": "0.5922315", "preferred": "Right"}, {"id": "film-A29-512000-3000", "step": "386", "checkpoint": "512000", "x": "-0.2582698", "y": "-0.00394459", "vx": "0.014108637", "vy": "-0.038254343", "angle": "0.0215031", "spin": "0.008689832", "leg 0": "0.0", "leg 1": "0.0", "Coast": "0.13787104", "Left": "0.01638246", "Main": "0.65821666", "Right": "0.18752977", "preferred": "Main"}]
document.querySelectorAll('.bill').forEach((box, i) => {
  const slider = box.querySelector('input')
  const scores = box.querySelectorAll('output')
  const display = () => {
    const pct = Number(slider.value)
    box.querySelector('strong').textContent = pct + '%'
    const points = examples[i].map(r => r.stock + (r.free - r.stock) * pct / 100)
    scores.forEach((o,k) => {
      o.value = points[k].toFixed(2)
      o.parentElement.classList.toggle('winning', points[k] > points[1-k])
    })
    const diff = points[0] - points[1]
    box.querySelector('.lead').textContent = 'Flight ' + (diff>0?'01':'02') + ' leads by ' + Math.abs(diff).toFixed(2) + ' points.'
  }
  slider.oninput = display
  display()
})
const stepPicker = document.querySelector('.instrument select')
function instruments() {
  const row = checkpoints[stepPicker.value]
  const target = document.querySelector('.instruments')
  target.replaceChildren()
  for (const action of ['Coast','Left','Main','Right']) {
    const bar = document.createElement('div')
    const pct = row[action] * 100
    bar.className = 'gauge' + (action === row.preferred ? ' best' : '')
    bar.innerHTML = '<span>'+ action + '</span><i><i style="width:' + pct + '%"></i></i><span>' + pct.toFixed(2) + '%</span>'
    target.append(bar)
  }
  const label = document.createElement('p')
  label.textContent = 'Highest probability · ' + row.preferred
  target.append(label)
}
stepPicker.onchange = instruments
instruments()
document.querySelectorAll('.flight video').forEach(v => {
  if (v.querySelector('source[media]') && matchMedia('(max-width: 600px)').matches) v.poster = v.poster.replace('.png','-phone.png')
  v.onplay = () => document.querySelectorAll('.flight video').forEach(x => {if(x!==v) x.pause()})
})

})()