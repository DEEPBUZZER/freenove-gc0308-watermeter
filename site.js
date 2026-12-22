const $ = selector => document.querySelector(selector);
const texts = [...document.querySelectorAll('[data-en]')];
texts.forEach(el => {el.dataset.de = el.textContent});
let lang, message;
const status = (de,en,cls='') => {
  message = {de,en};
  $('#result').textContent = message[lang];
  $('#result').className = cls;
};
function language(value) {
  lang = value;
  document.documentElement.lang = lang;
  texts.forEach(el => {el.textContent = el.dataset[lang]});
  document.querySelectorAll('.lang button').forEach(el => el.setAttribute('aria-pressed',el.lang === lang));
  if (message) $('#result').textContent = message[lang];
}
document.querySelectorAll('.lang button').forEach(el => el.onclick = () => language(el.lang));
language(navigator.language?.startsWith('de') ? 'de' : 'en');
const expected = $('#digest').textContent;
$('#copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(expected);
    $('#copy').textContent = lang==='de'?'Kopiert':'Copied';
    setTimeout(()=>{$('#copy').textContent = $('#copy').dataset[lang]},1700);
  } catch {
    const range=document.createRange();
    range.selectNodeContents($('#digest'));
    const selection=window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    $('#copy').textContent=lang==='de'?'Markiert':'Selected';
  }
};
let job=0;
$('#bin').onchange = async e => {
  const file = e.target.files[0], id=++job;
  if (!file) return status('Keine Datei ausgewählt.', 'No file selected.');
  if (file.size!==1706496) return status('Falsche Größe für r1.', 'Wrong file size for r1.', 'bad');
  try {
    const bytes=await crypto.subtle.digest('SHA-256',await file.arrayBuffer());
    if(id!==job)return;
    const hex=Array.from(new Uint8Array(bytes),n=>n.toString(16).padStart(2,'0')).join('');
    if(hex===expected) status('✓ Prüfsumme stimmt mit r1 überein.', '✓ Checksum matches r1.', 'ok');
    else status('Prüfsumme weicht ab. Nicht flashen.', 'Checksum mismatch. Do not flash.', 'bad');
  } catch {
    if(id===job)status('Bitte SHA-256 lokal prüfen.', 'Check SHA-256 manually.', 'bad');
  }
};
