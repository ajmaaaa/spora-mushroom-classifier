/**
 * Modul Klasifikasi Ciri Morfologi (UCI Secondary Mushroom — Random Forest + BPNN)
 * & Ringkasan Evaluasi untuk WebView Android (offline) dan Pratinjau Browser.
 * Sepenuhnya terpisah dari kode/render 3D.
 */
import { icon } from './icons.js';

const esc = v => String(v).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
const pct = x => (typeof x === 'number' && Number.isFinite(x)) ? `${(x * 100).toFixed(2).replace('.', ',')}%` : '—';

/** Forward pass MLP/BPNN murni JavaScript (100% identik dengan inference.py & scikit-learn). */
export function predictProbability(model, values) {
  const state = [];
  for (const f of model.features) {
    const v = values[f.key];
    if (f.kind === 'number') {
      const num = Number(v);
      if (!Number.isFinite(num) || num < f.min || num > f.max) {
        throw new Error(`${f.label} harus di antara ${f.min} dan ${f.max} ${f.unit}.`);
      }
      state.push((num - f.mean) / f.scale);
    } else {
      const opts = f.options.map(o => o.value);
      if (!opts.includes(v)) {
        throw new Error(`Pilihan ${f.label} belum valid.`);
      }
      for (const o of opts) state.push(o === v ? 1.0 : 0.0);
    }
  }
  const act = model.activation || 'relu';
  const hidden = model.layers.slice(0, -1);
  const finalLayer = model.layers[model.layers.length - 1];
  let cur = state;
  for (const layer of hidden) {
    const outDim = layer.bias.length;
    const next = new Array(outDim);
    for (let j = 0; j < outDim; j++) {
      let z = layer.bias[j];
      for (let i = 0; i < cur.length; i++) z += cur[i] * layer.weights[i][j];
      next[j] = act === 'tanh' ? Math.tanh(z) : Math.max(0, z);
    }
    cur = next;
  }
  let logit = finalLayer.bias[0];
  for (let i = 0; i < cur.length; i++) logit += cur[i] * finalLayer.weights[i][0];
  const em = Math.exp(-Math.abs(logit));
  return logit >= 0 ? 1 / (1 + em) : em / (1 + em);
}

export function mountUciDrawer(loadJson) {
  const drawer = document.createElement('section');
  drawer.id = 'uci-drawer';
  drawer.className = 'uci-drawer';
  drawer.setAttribute('aria-label', 'Klasifikasi Ciri UCI dan Evaluasi Model');
  drawer.innerHTML = `
    <div class="uci-header">
      <div>
        <h2>Klasifikasi Morfologi (UCI)</h2>
        <small id="uci-subtitle">Memuat model BPNN…</small>
      </div>
      <button type="button" class="model-action icon-action" id="uci-close" aria-label="Tutup" title="Tutup">${icon('close')}</button>
    </div>
    <div class="uci-tabs" role="tablist">
      <button type="button" class="uci-tab active" data-tab="form" role="tab" aria-selected="true">Klasifikasi Ciri</button>
      <button type="button" class="uci-tab" data-tab="eval" role="tab" aria-selected="false">Evaluasi Model</button>
    </div>
    <div class="uci-body" id="uci-body"><p>Memuat data model…</p></div>
  `;
  document.body.appendChild(drawer);

  let activeTab = 'form';
  let loaded = null;
  let formValues = {};
  let lastResult = null;

  const body = drawer.querySelector('#uci-body');
  const subtitle = drawer.querySelector('#uci-subtitle');

  async function ensureLoaded() {
    if (loaded) return loaded;
    const [model, metrics] = await Promise.all([loadJson('model.json'), loadJson('metrics.json')]);
    loaded = { model, metrics };
    subtitle.textContent = `${model.configuration} · ${model.features.length} ciri masukan`;
    for (const f of model.features) formValues[f.key] = f.default;
    return loaded;
  }

  function renderForm() {
    const { model, metrics } = loaded;
    const threshold = model.threshold ?? 0.5;
    const fieldsHtml = model.features.map(f => {
      const val = formValues[f.key] ?? f.default;
      if (f.kind === 'number') {
        return `
          <div class="uci-field">
            <label for="uci_${esc(f.key)}" title="${esc(f.description)}">${esc(f.label)} (${esc(f.unit)})</label>
            <input id="uci_${esc(f.key)}" data-key="${esc(f.key)}" type="number"
              min="${f.min}" max="${f.max}" step="${f.step}" value="${esc(val)}">
          </div>`;
      }
      const optsHtml = f.options.map(o =>
        `<option value="${esc(o.value)}"${o.value === val ? ' selected' : ''}>${esc(o.label)}</option>`
      ).join('');
      return `
        <div class="uci-field">
          <label for="uci_${esc(f.key)}" title="${esc(f.description)}">${esc(f.label)}</label>
          <select id="uci_${esc(f.key)}" data-key="${esc(f.key)}">${optsHtml}</select>
        </div>`;
    }).join('');

    let resultHtml = '';
    if (lastResult?.error) {
      resultHtml = `<div class="uci-result poison"><div class="uci-result-title">Input tidak valid</div><p>${esc(lastResult.error)}</p></div>`;
    } else if (lastResult) {
      const isPoison = lastResult.prob >= threshold;
      resultHtml = `
        <div class="uci-result ${isPoison ? 'poison' : 'edible'}">
          <div class="uci-result-title">Prediksi: Kelas ${isPoison ? 'p (Beracun / Tidak Diketahui)' : 'e (Edible menurut dataset)'}</div>
          <p><strong>Skor Probabilitas Kelas p:</strong> ${pct(lastResult.prob)} (Ambang: ${threshold.toFixed(2).replace('.', ',')})</p>
          <small>Model aktif: ${esc(model.configuration)} · Inferensi offline lokal.</small>
        </div>`;
    }

    body.innerHTML = `
      <div class="uci-caution">
        <strong>Catatan Keselamatan:</strong> Model dilatih pada data simulasi UCI Secondary Mushroom untuk pembelajaran Machine Learning. <strong>Jangan gunakan hasil ini untuk menentukan keamanan konsumsi jamur liar.</strong>
      </div>
      <div class="uci-actions-row">
        <button type="button" class="uci-btn-secondary" id="uci-ex-e">Isi Contoh Uji (Kelas e)</button>
        <button type="button" class="uci-btn-secondary" id="uci-ex-p">Isi Contoh Uji (Kelas p)</button>
      </div>
      <form id="uci-form">
        <div class="uci-grid">${fieldsHtml}</div>
        <button type="submit" class="uci-btn-primary">Prediksi Kelas (BPNN Offline)</button>
      </form>
      ${resultHtml}
    `;

    const applyExample = targetClass => {
      const ex = (metrics.input_examples || []).find(item => item.class === targetClass);
      if (!ex) return;
      for (const [k, v] of Object.entries(ex.features)) formValues[k] = v;
      lastResult = null;
      renderForm();
    };
    body.querySelector('#uci-ex-e').onclick = () => applyExample('e');
    body.querySelector('#uci-ex-p').onclick = () => applyExample('p');

    const form = body.querySelector('#uci-form');
    form.querySelectorAll('input,select').forEach(el => {
      el.onchange = () => {
        formValues[el.dataset.key] = el.type === 'number' ? Number(el.value) : el.value;
      };
    });
    form.onsubmit = event => {
      event.preventDefault();
      form.querySelectorAll('input,select').forEach(el => {
        formValues[el.dataset.key] = el.type === 'number' ? Number(el.value) : el.value;
      });
      try {
        lastResult = { prob: predictProbability(model, formValues) };
      } catch (err) {
        lastResult = { error: err.message };
      }
      renderForm();
      body.scrollTop = body.scrollHeight;
    };
  }

  function renderEval() {
    const { metrics } = loaded;
    const t = metrics.test;
    const cm = t.confusion || [[0, 0], [0, 0]];
    const compRows = (metrics.test_comparison || []).map(r => {
      const isMain = String(r.Model).includes('Utama');
      return `<tr class="${isMain ? 'highlight' : ''}">
        <td>${esc(r.Model)}</td>
        <td>${pct(r.CV_Macro_F1)}</td>
        <td>${pct(r.Test_Macro_F1)}</td>
        <td>${pct(r.Test_Recall_p)}</td>
        <td>${pct(r.Test_ROC_AUC)}</td>
      </tr>`;
    }).join('');

    const impRows = (metrics.importance || []).slice(0, 10).map(r => `
      <tr>
        <td>${esc(r.label)}</td>
        <td>${r.importance >= 0 ? '+' : ''}${Number(r.importance).toFixed(4)}</td>
        <td>${r.selected ? 'Dipakai' : 'Tidak'}</td>
      </tr>`).join('');

    body.innerHTML = `
      <div class="uci-kpis">
        <div class="uci-kpi"><span>Macro-F1 Uji (26 Spesies)</span><strong>${pct(t.macro_f1)}</strong></div>
        <div class="uci-kpi"><span>Recall Kelas p (Uji)</span><strong>${pct(t.recall_p)}</strong></div>
        <div class="uci-kpi"><span>ROC-AUC Uji</span><strong>${pct(t.roc_auc)}</strong></div>
        <div class="uci-kpi"><span>Akurasi Uji</span><strong>${pct(t.accuracy)}</strong></div>
      </div>

      <div class="uci-card">
        <h3>Perbandingan Model (Held-Out Test: ${metrics.dataset.split.test.toLocaleString('id-ID')} baris)</h3>
        <div class="uci-table-wrap">
          <table class="uci-table">
            <thead><tr><th>Model</th><th>CV F1</th><th>Test F1</th><th>Recall p</th><th>ROC-AUC</th></tr></thead>
            <tbody>${compRows || '<tr><td colspan="5">Data perbandingan belum tersedia.</td></tr>'}</tbody>
          </table>
        </div>
      </div>

      <div class="uci-card">
        <h3>Confusion Matrix Model Utama (Aktual vs Prediksi)</h3>
        <div class="uci-cm">
          <div></div><small>Prediksi e</small><small>Prediksi p</small>
          <small>Aktual e</small>
          <div class="uci-cm-cell good">TN: ${cm[0][0].toLocaleString('id-ID')}</div>
          <div class="uci-cm-cell">FP: ${cm[0][1].toLocaleString('id-ID')}</div>
          <small>Aktual p</small>
          <div class="uci-cm-cell danger">FN: ${cm[1][0].toLocaleString('id-ID')}</div>
          <div class="uci-cm-cell good">TP: ${cm[1][1].toLocaleString('id-ID')}</div>
        </div>
      </div>

      <div class="uci-card">
        <h3>Top Peringkat Fitur (RF Permutation Importance 5-Fold)</h3>
        <div class="uci-table-wrap">
          <table class="uci-table">
            <thead><tr><th>Ciri Morfologi / Ekologi</th><th>Skor</th><th>Status</th></tr></thead>
            <tbody>${impRows}</tbody>
          </table>
        </div>
      </div>

      <small>${esc(metrics.dataset.split_strategy)} Sumber: UCI Secondary Mushroom (CC BY 4.0).</small>
    `;
  }

  function render() {
    if (activeTab === 'form') renderForm();
    else renderEval();
  }

  drawer.querySelector('#uci-close').onclick = () => drawer.classList.remove('open');
  drawer.querySelectorAll('.uci-tab').forEach(btn => {
    btn.onclick = () => {
      activeTab = btn.dataset.tab;
      drawer.querySelectorAll('.uci-tab').forEach(b => {
        const on = b === btn;
        b.classList.toggle('active', on);
        b.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      if (loaded) render();
    };
  });

  return {
    async open(tab = 'form') {
      activeTab = tab;
      drawer.classList.add('open');
      drawer.querySelectorAll('.uci-tab').forEach(b => {
        const on = b.dataset.tab === activeTab;
        b.classList.toggle('active', on);
        b.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      try {
        await ensureLoaded();
        render();
      } catch (err) {
        body.innerHTML = `<div class="uci-result poison"><p>Gagal memuat model: ${esc(err.message)}</p></div>`;
      }
    },
  };
}
