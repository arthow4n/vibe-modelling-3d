// When a card offers two walkthroughs, the large link and title play
// the selected build, including when returning from the player with Back.
for (const card of document.querySelectorAll('#assemblies article')) {
  if (!card.querySelector('.still[href*="#play=all&start="]')) continue
  const links = card.querySelectorAll('h3 a, a.open')
  function followSelection() {
    const chosen = card.querySelector('input:checked + label + a.still')
    if (!chosen) return
    for (const link of links) link.href = chosen.getAttribute('href')
    card.querySelector('a.open').textContent = chosen.hash.includes('&start=') ? 'Play rigid trial' : 'Play case assembly'
  }
  card.addEventListener('change',followSelection)
  window.addEventListener('pageshow',followSelection)
  followSelection()
}

const search = document.querySelector('#filter')
const category = document.querySelector('.tools select')
const clear = document.querySelector('#clear')
const groups = [...document.querySelectorAll('.family')]
const featured = document.querySelector('#reviews')
const jump = document.querySelector('#jump')
const rows = new Map()
// Search visible wording and the folder name. Include spaces between
// the stacked file groups even when they are hidden by an earlier query.
const normalize = text => text.toLowerCase().replace(/[-_–·]+/g,' ').trim()
for (const item of document.querySelectorAll('.family li')) {
  const cells = [...item.querySelectorAll('h4,p,.files div')].map(cell => cell.textContent)
  rows.set(item,normalize([item.id,...cells].join(' ')))
}

function filterModels() {
  const tokens = normalize(search.value).split(/\s+/).filter(Boolean)
  const filtering = Boolean(tokens.length || category.value)
  let count = 0
  for (const group of groups) {
    const before = count
    const skip = category.value && group.querySelector('h3').textContent !== category.value
    for (const item of group.querySelectorAll('li')) {
      const row = rows.get(item)
      // A printed test piece or rejected attempt is not a finished object.
      item.hidden = skip || !tokens.every(t => {
        if (t==='printed') return group.id==='printed-objects'
        if (t.length===1) return row.split(/\s+/).includes(t)
        return row.includes(t)
      })
      if (!item.hidden) count++
    }
    group.hidden = before === count
  }
  featured.hidden = jump.hidden = filtering
  document.querySelector('#models').toggleAttribute('data-filtered',filtering)
  clear.hidden = !filtering
  document.querySelector('#total').textContent = count
  document.querySelector('#empty').hidden = count > 0
}
function resetFilters() {
  search.value = category.value = ''
  history.replaceState(null,'')
  filterModels()
}
if (groups.length) {
  // Fit the selected group on a narrow phone. Keep its full heading in
  // the results and use that heading as the value saved with Back.
  const labels = {
    'printed-objects':'Printed', 'current-prototypes':'Prototypes',
    'trials-and-decisions':'Trials', 'earlier-designs-and-rejected-trials':'Earlier work',
    'tools-and-references':'Tools', 'stopped-projects':'Stopped'
  }
  for (const group of groups) {
    const name = group.querySelector('h3').textContent
    category.add(new Option(labels[group.id] || name,name))
  }
  document.querySelector('.tools').hidden = false
  // Keep the search on this history entry when following a file or review.
  function applyFilters() {
    history.replaceState({query:search.value,group:category.value},'')
    filterModels()
  }
  search.addEventListener('input',applyFilters)
  category.addEventListener('change',applyFilters)
  clear.addEventListener('click',() => {
    resetFilters()
    search.focus()
  })
  function reveal() {
    const target = document.getElementById(location.hash.slice(1))
    if (target?.closest('[hidden]') && target.closest('li,.family,#reviews,#jump')) {
      resetFilters()
      target.scrollIntoView()
    }
  }
  window.addEventListener('hashchange',reveal)
  window.addEventListener('pageshow',() => {
    if (history.state?.query !== undefined) {
      search.value = history.state.query
      category.value = history.state.group
    }
    filterModels()
    reveal()
  })
  for (const link of document.querySelectorAll('a[href="#find"]'))
    link.addEventListener('click',() => search.focus({preventScroll:true}))
}
