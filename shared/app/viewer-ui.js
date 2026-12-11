import { action, icon } from './icons.js';

const stage = document.querySelector('#canvas-container');
const shell = document.createElement('section');
shell.id = 'spora-inspector';
shell.setAttribute('aria-label', 'Kontrol penampil 3D');
shell.innerHTML = `<button id="spora-controls" type="button" aria-expanded="false" aria-controls="spora-controls-panel">${action('controls','Kontrol')}</button><div id="spora-controls-panel" hidden><button data-control="reset" type="button">${action('reset','Sudut awal')}</button><button data-control="rotate" type="button" aria-pressed="false">${action('rotate','Putar otomatis')}</button><button data-control="labels" type="button" aria-pressed="false">${action('labels','Label anatomi')}</button></div>`;
document.body.append(shell);
const launcher = shell.querySelector('#spora-controls');
const panel = shell.querySelector('#spora-controls-panel');
const status = document.createElement('div');
status.id = 'spora-status';
status.setAttribute('role','status');
status.textContent = 'Memuat model 3D…';
document.body.append(status);

function setPanel(open) {
  panel.hidden = !open;
  launcher.setAttribute('aria-expanded',String(open));
  launcher.innerHTML = open ? `${icon('close')}<span>Sembunyikan</span>` : action('controls','Kontrol');
}
launcher.onclick = () => setPanel(panel.hidden);
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !panel.hidden) { setPanel(false); launcher.focus(); }
});
const compact = document.documentElement.hasAttribute('data-spora-compact');
const reset = document.querySelector('[data-preset="hero"]') || document.querySelector('[data-preset]');
const source = {rotate:document.querySelector('#btn-autorotate'),labels:document.querySelector('#btn-hotspots')};
const originalError = document.querySelector('#error-box');

function ready() {
  status.hidden = true;
  shell.hidden = false;
  shell.querySelector('[data-control=reset]').onclick = () => reset.click();
  if ((source.rotate.getAttribute('aria-pressed') === 'true') !== compact) source.rotate.click();
  if (compact && source.labels.getAttribute('aria-pressed') === 'true') source.labels.click();
  for (const [key,target] of Object.entries(source)) {
    const control = shell.querySelector(`[data-control=${key}]`);
    const sync = () => control.setAttribute('aria-pressed',target.getAttribute('aria-pressed'));
    sync();
    control.onclick = () => {target.click(); sync();};
  }
}

shell.hidden = true;
if (stage.dataset.rendered === 'true') ready();
else document.addEventListener('spora:rendered',ready,{once:true});

function showError() {
  if (stage.dataset.rendered === 'true' || originalError?.classList.contains('hidden')) return;
  status.textContent = 'Model 3D tidak dapat dimuat pada perangkat ini.';
}
if (originalError) new MutationObserver(showError).observe(originalError,{attributes:true,attributeFilter:['class']});
showError();
