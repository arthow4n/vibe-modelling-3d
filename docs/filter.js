// The case and trial thumbnails launch different assemblies. Keep the
// title and Open review on the selected build, including after Back.
for (const card of document.querySelectorAll('#archive article')) {
  if (!card.querySelector('.still[href*="#play=all&start="]')) continue
  const links = card.querySelectorAll('h3 a, a.open')
  function followSelection() {
    const chosen = card.querySelector('input:checked + label + a.still')
    if (chosen) for (const link of links) link.href = chosen.getAttribute('href')
  }
  card.addEventListener('change',followSelection)
  window.addEventListener('pageshow',followSelection)
  followSelection()
}

const search = document.querySelector('#filter')
const category = document.querySelector('.tools select')
const groups = [...document.querySelectorAll('.family')]
// Read the same text whether or not a row is currently displayed. Keep
// name, trial and finished object separate even when the cells touch.
const rows = new Map()
for (const item of document.querySelectorAll('.family li')) {
  const cells = [...item.querySelectorAll('h4,p,dd,.files')].map(cell => cell.textContent)
  rows.set(item, [item.id,item.id.replaceAll('_',' '),...cells].join(' ').toLowerCase())
}
function filterModels() {
  const tokens = search.value.toLowerCase().trim().split(/\s+/)
  let count = 0
  for (const group of groups) {
    const before = count
    const skip = category.value && group.querySelector('h3').textContent !== category.value
    for (const item of group.querySelectorAll('li')) {
      const row = rows.get(item)
      item.hidden = skip || !tokens.every(t => t==='printed' ? /\bprinted\b/.test(row) : row.includes(t))
      if (!item.hidden) count++
    }
    group.hidden = before === count
  }
  document.querySelector('#total').textContent = count
  document.querySelector('#empty').hidden = count > 0
}
if (groups.length) {
  for (const group of groups) category.add(new Option(group.querySelector('h3').textContent))
  document.querySelector('.tools').hidden = false
  search.addEventListener('input',filterModels)
  category.addEventListener('change',filterModels)
  function reveal() {
    const row = document.getElementById(location.hash.slice(1))
    if (row && row.tagName === 'LI' && row.hidden) {
      search.value = category.value = ''
      filterModels()
      row.scrollIntoView()
    }
  }
  window.addEventListener('hashchange',reveal)
  window.addEventListener('pageshow',() => {
    filterModels()
    reveal()
  })
}
