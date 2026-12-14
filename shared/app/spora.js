import { action, icon } from './icons.js';
import { mountUciDrawer } from './classifier.js';

const main = document.querySelector('#main');
const android = location.origin === 'https://spora.local';
const cameraLink = android
  ? `<a class="model-action icon-action" href="/camera" aria-label="Kembali ke foto" title="Kembali ke foto">${icon('camera')}</a>`
  : '';
const escape = value => String(value).replace(/[&<>"']/g, ch => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[ch]));
const asset = path => `../${path}`;
const posters = {
  'Coprinopsis atramentaria': 'posters/tinta.webp',
  'Coprinus comatus': 'posters/shaggy.webp',
};
function loadQueuedModel() {
  const queued = main.querySelector('iframe[data-src]');
  if (!queued) return;
  const src = queued.dataset.src;
  delete queued.dataset.src;
  queued.src = src;
}

function setComparison(frame, comparing) {
  frame.contentWindow.postMessage({ type: 'spora-compare', comparing }, '*');
}

main.addEventListener('load', event => {
  const frame = event.target;
  if (!frame.matches('.model-stage iframe[src]')) return;
  frame.parentElement.classList.add('loaded');
  if (frame === main.querySelector('.model-stage iframe')) loadQueuedModel();
}, true);

window.addEventListener('message', event => {
  if (event.data !== 'spora-preview-visible' && event.data !== 'spora-preview-unavailable') return;
  for (const frame of main.querySelectorAll('.model-stage iframe[src]')) {
    if (event.source !== frame.contentWindow) continue;
    const stage = frame.parentElement;
    const ready = event.data === 'spora-preview-visible';
    stage.classList.add(ready ? 'ready' : 'unavailable');
    if (ready) setComparison(frame, stage.closest('.model-panes').classList.contains('two'));
    else stage.querySelector('[role=status]').textContent = 'Model 3D tidak dapat dimuat. Periksa dukungan WebGL.';
    if (frame === main.querySelector('.model-stage iframe')) loadQueuedModel();
    break;
  }
});
async function load(file) {
  const result = await fetch(asset(file));
  if (!result.ok) throw new Error(`Tidak dapat membaca ${file}.`);
  return result.json();
}

try {
  const [catalog, consumption] = await Promise.all(['catalog.json','consumption.json'].map(load));
  const uciDrawer = mountUciDrawer(load);
  const selectedTags = new Set();
  let choice = android ? new URLSearchParams(location.search).get('species') ?? '' : catalog.pairs[0].left.scientific;
  let filterOpen = android && !choice;
  let activeItem;
  main.innerHTML = '<div class="gallery-heading"></div><div class="model-panes"></div><div class="gallery-footer"></div>';
  const [header, panes, footer] = main.children;

   function figure(item, queued = false) {
     const poster = posters[item.scientific];
     const params = queued ? 'compact=1&amp;compare=1' : 'compact=1';
     return `<figure><div class="model-stage">${poster ? `<img src="${asset(poster)}" alt="Pratinjau ${escape(item.name)}">` : ''}<iframe ${queued ? 'data-src' : 'src'}="${asset(item.model)}?${params}" title="${escape(item.name)} 3D" sandbox="allow-scripts"></iframe><small role="status">Memuat model 3D…</small></div><figcaption>${identity(item)}</figcaption></figure>`;
   }

   function identity(item) {
     const status = consumption[item.scientific];
     return `<strong>${escape(item.name)}</strong><em>${escape(item.scientific)}</em>${status ? `<span class="model-status ${status.tone}">${escape(status.label)}</span>` : ''}`;
   }

   function gallery(comparing = false) {
     const matchesTags = item => [...selectedTags].every(tag => item.tags.includes(tag));
     const pairs = catalog.pairs.filter(matchesTags);
     const singles = catalog.singles.filter(matchesTags);
     const pair = pairs.find(p => p.left.scientific === choice || p.right.scientific === choice);
     const item = pair
       ? pair.left.scientific === choice ? pair.left : pair.right
       : singles.find(s => s.scientific === choice);
     const option = s => `<option value="${escape(s.scientific)}"${s === item ? ' selected' : ''}>${escape(s.name)} (${escape(s.scientific)})</option>`;
     const group = (label, entries) => entries.length ? `<optgroup label="${label}">${entries.map(option).join('')}</optgroup>` : '';
     const options = group('Memiliki pembanding', pairs.flatMap(p => [p.left, p.right])) + group('Model tunggal', singles);
     const menu = `<details class="gallery-menu"${filterOpen ? ' open' : ''}><summary class="model-action icon-action" aria-label="Katalog" title="Katalog">${icon('gallery')}</summary><div class="gallery-menu-body">${options ? `<label for="species">Pilih spesies secara manual</label><select id="species"><option value="" disabled${item ? '' : ' selected'}>Pilih jamur</option>${options}</select>` : ''}<p>Saring menurut ciri</p><div class="tags">${catalog.tags.map(tag => `<label><input type="checkbox" value="${escape(tag)}"${selectedTags.has(tag) ? ' checked' : ''}>${escape(tag)}</label>`).join('')}</div></div></details>`;
     const uciButton = `<button type="button" class="model-action" id="open-uci" aria-label="Klasifikasi Ciri UCI" title="Klasifikasi Ciri UCI">${action('classify', 'Ciri UCI')}</button>`;
     const tools = `<div class="gallery-tools">${menu}${uciButton}${cameraLink}</div>`;
     panes.classList.toggle('two', comparing);
     if (!item) {
       const message = options ? 'Pilih spesies dari katalog untuk menampilkan model 3D.' : 'Tidak ada model dengan semua ciri yang dipilih.';
       header.innerHTML = tools;
       panes.replaceChildren();
       footer.innerHTML = `<p class="gallery-empty" role="status">${message}</p>`;
     } else {
       const items = comparing ? [item, item === pair.left ? pair.right : pair.left] : [item];
       const heading = comparing ? `<button class="model-action icon-action" id="back-model" type="button" aria-label="Kembali" title="Kembali">${icon('close')}</button>` : tools;
       const notesLabel = comparing ? 'Lihat pembeda' : 'Tentang jamur ini';
       const warning = 'Ilustrasi tidak menentukan keamanan konsumsi.';
       const notes = pair
         ? `<p>${escape(comparing ? pair.difference : pair.similarity)}</p>${items.map(s => `<p><a href="${consumption[s.scientific].url}">Rujukan status ${escape(s.name)}</a></p>`).join('')}<a href="${pair.source_url}">Rujukan perbandingan</a><p>${escape(comparing ? warning : consumption[item.scientific].detail)}</p>`
         : `<p>${escape(item.description)}</p><a href="${item.source_url}">Rujukan spesies</a><p>${warning}</p>`;
       const actions = pair ? `<div class="model-actions"><button id="listen" class="model-action" type="button">${action('audio','Dengarkan')}</button>${comparing ? '' : `<button id="compare" class="model-action" type="button">${action('compare','Bandingkan')}</button>`}</div><audio id="narration" preload="none" src="${asset(pair.audio)}"></audio>` : '';
       header.innerHTML = heading;
       if (item !== activeItem) panes.innerHTML = figure(item);
       const primary = panes.querySelector('iframe');
       setComparison(primary, comparing);
       if (comparing) {
         panes.insertAdjacentHTML('beforeend', figure(items[1], true));
         if (primary.parentElement.matches('.loaded,.ready,.unavailable')) loadQueuedModel();
       } else if (panes.children.length === 2) {
         panes.lastElementChild.remove();
       }
       footer.innerHTML = `<section class="model-footer"><details><summary class="model-action icon-action" aria-label="${notesLabel}" title="${notesLabel}">${icon('info')}</summary><div class="model-notes">${notes}</div></details>${actions}</section>`;
       const compare = document.querySelector('#compare');
       if (compare) compare.onclick = () => gallery(true);
       const back = document.querySelector('#back-model');
       if (back) back.onclick = () => gallery();
       if (pair) {
         const listen = document.querySelector('#listen');
         const player = document.querySelector('#narration');
         listen.onclick = async () => {
           if (!player.paused) { player.pause(); return; }
           try { await player.play(); } catch { listen.textContent = 'Audio gagal dimuat'; }
         };
         player.onplay = () => { listen.innerHTML = action('pause','Jeda audio'); };
         player.onpause = player.onended = () => { listen.innerHTML = action('audio','Dengarkan'); };
       }
     }
     activeItem = item;
     const openUci = header.querySelector('#open-uci');
     if (openUci) openUci.onclick = () => uciDrawer.open('form');
     const filter = header.querySelector('.gallery-menu');
     if (!filter) return;
     filter.ontoggle = () => { filterOpen = filter.open; };
     const select = filter.querySelector('#species');
     if (select) select.onchange = e => { choice = e.target.value; filterOpen = false; gallery(); };
     filter.querySelectorAll('input').forEach(input => input.onchange = () => {
       if (input.checked) selectedTags.add(input.value);
       else selectedTags.delete(input.value);
       filterOpen = true;
       gallery();
     });
   }

  gallery();
} catch (err) {
  main.textContent = `Spora tidak dapat dimuat. ${err.message}`;
}
