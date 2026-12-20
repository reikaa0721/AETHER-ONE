// Keep the native select usable. The map shares its value with the pass API.
export function installSeats({tr, el}) {
  const select = el('seat')
  const map = document.createElement('details')
  map.className = 'seatMap'
  map.innerHTML = `
    <summary><span></span><strong aria-live="polite"></strong></summary>
    <div class="seatCabin">
      <div class="seatLayout" role="radiogroup"></div>
      <div class="seatKey"></div>
    </div>`
  select.closest('.pair').after(map)
  const grid = map.querySelector('.seatLayout')
  const radios = []
  for (const {value} of select.options) {
    if (value.endsWith('C')) {
      const row = document.createElement('span')
      row.ariaHidden = 'true'
      row.textContent = value.slice(0,2)
      grid.append(row)
    }
    const label = document.createElement('label')
    label.innerHTML = `
      <input type="radio" name="cabinSeat">
      <span>${value.slice(-1)}</span>`
    const radio = label.firstElementChild
    radio.value = value
    radio.addEventListener('change', () => {
      select.value = value
      select.dispatchEvent(new Event('change', {bubbles:true}))
    })
    radios.push(radio)
    grid.append(label)
  }

  const position = value => /[AD]$/.test(value) ? tr('Window','靠窗') : tr('Aisle','过道')
  function syncSeat() {
    for (const radio of radios) radio.checked = radio.value === select.value
    map.querySelector('strong').textContent = select.value + ' · ' + position(select.value)
  }
  select.addEventListener('change', syncSeat)
  const desktop = matchMedia('(min-width: 800px)')
  desktop.onchange = () => map.open = desktop.matches
  map.open = desktop.matches
  el('booking').addEventListener('close', () => {map.open = desktop.matches})

  // Prepare a high-resolution bitmap while the ticket is on display, so the
  // save action remains a normal link even on mobile browsers.
  const ticket = el('ticket')
  const png = document.createElement('a')
  png.id = 'savePng'
  png.download = 'AETHER-ONE.png'
  png.hidden = true
  el('save').after(png)
  let generation = 0
  function clearPng() {
    generation++
    if (png.hasAttribute('href')) URL.revokeObjectURL(png.href)
    png.removeAttribute('href')
    png.hidden = true
  }
  new MutationObserver(clearPng).observe(ticket, {attributes:true, attributeFilter:['src']})
  ticket.addEventListener('load', () => {
    const version = generation
    const canvas = document.createElement('canvas')
    canvas.width = ticket.naturalWidth * 2
    canvas.height = ticket.naturalHeight * 2
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    ctx.drawImage(ticket, 0, 0, canvas.width, canvas.height)
    canvas.toBlob(blob => {
      if (!blob || version !== generation) return
      png.href = URL.createObjectURL(blob)
      png.hidden = false
    }, 'image/png')
  })

  return () => {
    const title = tr('Seat map','客舱选座')
    map.querySelector('summary span').textContent = title
    grid.setAttribute('aria-label', title)
    map.querySelector('.seatKey').textContent = tr('A / D  ·  Window      B / C  ·  Aisle','A / D  ·  靠窗      B / C  ·  过道')
    for (const radio of radios) radio.setAttribute('aria-label', radio.value + ', ' + position(radio.value))
    png.textContent = tr('Download PNG ↓','下载 PNG ↓')
    syncSeat()
  }
}
