const search = document.querySelector('#filter')
const groups = [...document.querySelectorAll('.family')]
function filterModels() {
  const tokens = search.value.toLowerCase().trim().split(/\s+/)
  let count = 0
  for (const group of groups) {
    const before = count
    for (const item of group.querySelectorAll('li')) {
      const row = (item.id.replaceAll('_',' ')+' '+item.textContent).toLowerCase()
      item.hidden = !tokens.every(t => row.includes(t))
      if (!item.hidden) count++
    }
    group.hidden = before === count
  }
  document.querySelector('#total').textContent = count
  document.querySelector('#empty').hidden = count > 0
}
if (groups.length) {
  search.hidden = false
  search.addEventListener('input',filterModels)
  window.addEventListener('hashchange', () => {
    const row = document.getElementById(location.hash.slice(1))
    if (row && row.tagName === 'LI' && row.hidden) {
      search.value = ''
      filterModels()
      row.scrollIntoView()
    }
  })
  filterModels()
}
