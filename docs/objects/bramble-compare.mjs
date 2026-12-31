// The two orthographic images in a pair have identical framing.
const $=id=>document.getElementById(id)
const amount=$('reveal'),earlier=$('reference'),angle=$('direction')
function expose(value){
  amount.value=value
  amount.setAttribute('aria-valuetext',value+'% '+$('before').textContent+', '+(100-value)+'% Bramble')
  document.querySelector('.wipe').style.setProperty('--split',value+'%')
}
function compare(){
  const name=earlier.selectedOptions[0].text
  $('before').textContent=name
  $('old').alt=name+', shown at left'
  const path='../images/bramble/',end='-'+angle.value+'.webp'
  $('old').src=path+earlier.value+end
  $('new').src=path+'bramble'+end
  expose(amount.value)
}
amount.oninput=()=>expose(amount.value)
earlier.onchange=angle.onchange=compare
$('before').onclick=()=>expose(100)
$('split').onclick=()=>expose(50)
$('after').onclick=()=>expose(0)
compare()
