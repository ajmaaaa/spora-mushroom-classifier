import json
from html import escape
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from inference import probability

SHARED = Path(__file__).resolve().parent / 'shared'
GREEN = '#82b1ff'
MINT = '#b5cfff'
ORANGE = '#ffc779'
CAUTION = 'Untuk belajar dari data simulasi. Jangan menggunakan hasil ini untuk mengidentifikasi atau menentukan keamanan jamur liar.'
VIEWER_SCRIPT = '<script src="../vendor/three.min.js"></script>'

st.set_page_config(page_title='Spora | Laboratorium jamur', layout='wide')
st.html('''<style>
.block-container{max-width:1180px;padding-top:2.6rem}.stMetric{padding:.8rem 1rem;border:1px solid #454a54;border-radius:9px;background:#191c22}
.spora-hero{margin-bottom:1rem;padding:.5rem 0 1rem;border-bottom:1px solid #454a54}
.spora-hero strong{font-size:clamp(1.8rem,4vw,2.5rem);line-height:1.1;display:block;margin:.25rem 0;color:#f6f7f9;letter-spacing:-.035em}.spora-hero p{margin:0;color:#c3c8d1;font-size:.94rem}
iframe{border:1px solid #454a54;border-radius:8px;background:#101114}
.consumption{font-size:.88rem;margin:0 0 .5rem;color:#c3c8d1}.consumption strong{color:#f6f7f9}
.consumption.food strong{color:#8ee2af}.consumption.danger strong{color:#ff9292}.consumption.caution strong{color:#ffcb76}
.st-key-spora_compare [data-testid="stHorizontalBlock"]{flex-wrap:nowrap}.st-key-spora_compare [data-testid="stColumn"]{min-width:0}
</style>''')


@st.cache_data(show_spinner=False)
def read_json(name):
    return json.loads((SHARED / name).read_text())


@st.cache_data(show_spinner=False)
def viewer(model):
    source = (SHARED/model).read_text()
    engine = (SHARED/'vendor/three.min.js').read_text()
    if VIEWER_SCRIPT not in source:
        raise ValueError(f'Dependensi tidak ditemukan: {model}')
    return source.replace('<html lang="id">', '<html lang="id" data-spora-compact>', 1).replace(VIEWER_SCRIPT, f'<script>{engine}</script>', 1)


def hero(title, detail):
    st.html(f'<div class="spora-hero"><strong role="heading" aria-level="1">{title}</strong><p>{detail}</p></div>')


def percentage(x):
    return f'{x:.2%}'.replace('.', ',')


def integer(x):
    return f'{x:,}'.replace(',', '.')


def classification(model, metrics):
    hero('Klasifikasi ciri', 'Masukkan ciri jamur untuk mencoba BPNN.')
    st.warning(CAUTION)
    left, right = st.columns((1.35, 1), gap='large')
    with left:
        st.subheader('Formulir ciri')
        if st.button('Pakai contoh data uji'):
            for key,v in metrics['input_examples'][0]['features'].items():
                st.session_state[f'input_{key}'] = v
            st.session_state.pop('prediction', None)
        with st.form('classification'):
            values = {}
            columns = st.columns(2)
            for index,f in enumerate(model['features']):
                name = f['label']; sid = 'input_' + f['key']
                kwargs = dict(key=sid, help=f['description'])
                with columns[index % 2]:
                    if f['kind'] == 'number':
                        if sid not in st.session_state:
                            st.session_state[sid] = f['default']
                        v = st.number_input(f"{name} ({f['unit']})", min_value=f['min'],max_value=f['max'],step=f['step'],format='%.2f',**kwargs)
                    else:
                        options = {o['value']:o['label'] for o in f['options']}
                        if sid not in st.session_state:
                            st.session_state[sid] = f['default']
                        v = st.selectbox(name, list(options), index=None, format_func=options.__getitem__, **kwargs)
                    values[f['key']] = v
            submitted = st.form_submit_button('Prediksi kelas', type='primary', width='stretch')
        if submitted:
            if any(value is None for value in values.values()):
                st.session_state.pop('prediction', None)
                st.error('Lengkapi semua ciri sebelum memprediksi.')
            else:
                st.session_state['prediction'] = probability(model,values)
    with right:
        st.subheader('Hasil prediksi')
        score = st.session_state.get('prediction')
        if score is None:
            st.info('Isi formulir atau gunakan contoh data uji, lalu tekan Prediksi kelas.')
        else:
            cls = 'p' if score >= .5 else 'e'
            st.metric('Kelas yang diperkirakan',cls)
            st.caption('Beracun atau status konsumsi tidak diketahui · label p' if cls == 'p' else 'Edible · label e dari data simulasi')
            st.metric('Skor kelas p',percentage(score))
        st.markdown(f"**Model aktif:** {model['configuration']} · Ambang kelas p: 0,50")
        with st.expander('Rujukan fitur yang dipilih'):
            for feature in model['features']:
                st.markdown(f"**{feature['label']}** — {feature['description']} [Rujukan morfologi]({feature['source']['url']}).")
            st.markdown(f"[Definisi kode dan satuan di UCI]({metrics['dataset']['source']}).")


def gallery(catalog, consumption):
    hero('Galeri 3D', 'Lihat model jamur tunggal atau bandingkan dua spesies dalam katalog.')
    mode = st.segmented_control('Tampilan galeri', ['Pasangan pembanding', 'Model tunggal'], default='Pasangan pembanding')
    with st.expander('Saring berdasarkan ciri'):
        tags = set(st.multiselect('Ciri',catalog['tags'], placeholder='Pilih satu atau beberapa ciri'))
    if mode == 'Model tunggal':
        singles = {item['scientific']: item for item in catalog['singles'] if tags.issubset(item['tags'])}
        if not singles:
            st.warning('Tidak ada model tunggal dengan semua ciri yang dipilih.')
            return
        key = st.selectbox('Pilih spesies', list(singles), format_func=lambda k: f"{singles[k]['name']} ({k})", key='single_species')
        item = singles[key]
        st.iframe(viewer(item['model']), height=500, alt=f"Model 3D {item['name']}")
        st.write(item['description'])
        st.link_button('Buka rujukan spesies', item['source_url'])
        st.caption('Ilustrasi tidak menentukan keamanan konsumsi.')
        return
    matches = {p['id']:p for p in catalog['pairs'] if tags.issubset(p['tags'])}
    if not matches:
        st.warning('Belum ada pasangan katalog untuk semua ciri tersebut. Hapus satu ciri untuk memperluas pencarian.')
        return
    if st.session_state.get('pair') not in matches:
        st.session_state['pair'] = next(iter(matches))
    key = st.selectbox(f'{len(matches)} pasangan tersedia', list(matches),
        format_func=lambda k:f"{matches[k]['left']['name']} dan {matches[k]['right']['name']}", key='pair')
    pair = matches[key]
    st.markdown('**Kemiripan:** ' + pair['similarity'])
    controls, narration = st.columns((1.4,1), gap='medium')
    with controls:
        st.markdown('**Pembeda:** ' + pair['difference'])
        st.link_button('Buka rujukan perbandingan', pair['source_url'])
        if pair.get('source_url_secondary'):
            st.link_button('Rujukan jamur kedua', pair['source_url_secondary'])
    with narration:
        st.markdown('**Dengarkan penjelasan**')
        st.audio((SHARED/pair['audio']).read_bytes(),format='audio/mpeg')
        with st.expander('Baca transkrip audio'):
            st.write(pair['narration'])
    if st.toggle('Lihat perbandingan 3D', key=f'compare_{pair["id"]}'):
        st.caption('Status konsumsi di bawah berlaku untuk spesies dalam rujukan. Foto atau ilustrasi 3D tidak membuktikan keamanan spesimen liar.')
        with st.container(key='spora_compare'):
            for side,column in zip(('left','right'),st.columns(2),strict=True):
                item = pair[side]
                safety = consumption[item['scientific']]
                with column:
                    st.markdown(f"**{item['name']}**  \n*{item['scientific']}*")
                    st.html(f'<p class="consumption {escape(safety["tone"])}"><strong>{escape(safety["label"])}</strong></p>')
                    st.iframe(viewer(item['model']), height=420, alt=f"Model 3D {item['name']}")
                    st.caption(safety['detail'])
                    st.markdown(f"[Rujukan status konsumsi]({safety['url']})")


def score_bars(configs):
    indicators = {'macro_f1':'Macro-F1', 'accuracy':'Akurasi', 'recall_p':'Recall p'}
    rows = [{'Model':c['name'], 'Metrik':label, 'Skor':c['validation'][key]} for c in configs for key,label in indicators.items()]
    return alt.Chart(pd.DataFrame(rows)).mark_bar(cornerRadiusTopLeft=4,cornerRadiusTopRight=4).encode(
        x=alt.X('Model:N',axis=alt.Axis(labelAngle=0),title='Konfigurasi'),xOffset='Metrik:N',
        y=alt.Y('Skor:Q',axis=alt.Axis(format='%'),scale=alt.Scale(domain=[0,1])),
        color=alt.Color('Metrik:N',scale=alt.Scale(domain=list(indicators.values()),range=[GREEN,MINT,ORANGE])),
        tooltip=['Model:N','Metrik:N',alt.Tooltip('Skor:Q',format='.2%')]).properties(height=265)


def confusion_chart(scores):
    rows = [{'Aktual':a,'Prediksi':b,'Jumlah':scores['confusion'][i][j]} for i,a in enumerate('ep') for j,b in enumerate('ep')]
    base = alt.Chart(pd.DataFrame(rows)).encode(x='Prediksi:O',y='Aktual:O',tooltip=['Aktual:O','Prediksi:O','Jumlah:Q'])
    tiles = base.mark_rect().encode(color=alt.Color('Jumlah:Q',scale=alt.Scale(scheme='greens'),legend=None))
    text = base.mark_text(size=19,fontWeight='bold').encode(text='Jumlah:Q',color=alt.condition(alt.datum.Jumlah>max(s['Jumlah'] for s in rows)*.52,alt.value('white'),alt.value('#193329')))
    return (tiles+text).properties(height=250)


def evaluation(model, m):
    hero('Evaluasi model', 'Perbandingan tiga konfigurasi BPNN dan hasil pengujian.')
    d=m['dataset']; t=m['test']
    for col,(label,value) in zip(st.columns(4), [('Model terpilih',m['selected']),('Macro-F1 uji',percentage(t['macro_f1'])),('Recall kelas p',percentage(t['recall_p'])),('Jumlah data uji',integer(d['split']['test']))],strict=True):
        col.metric(label,value)
    st.caption('Skor mengukur generalisasi pada kelompok spesies simulasi yang ditahan. Bukan validasi pada spesimen lapangan.')
    choice=st.segmented_control('Pilih diagram', ['Perbandingan BPNN','Uji model','Data dan ciri'],default='Perbandingan BPNN')
    if choice == 'Perbandingan BPNN':
        st.subheader('Tiga konfigurasi pada data validasi')
        st.altair_chart(score_bars(m['configurations']),width='stretch')
        st.dataframe([{'Model':c['name'],'Neuron': ' → '.join(map(str,c['hidden'])),'Epoch':c['epochs'],'Macro-F1':percentage(c['validation']['macro_f1']),'Recall p':percentage(c['validation']['recall_p'])} for c in m['configurations']],hide_index=True,width='stretch')
        st.caption('Konfigurasi dipilih berdasarkan macro-F1 validasi. Satu model dipakai untuk klasifikasi ciri di Streamlit.')
        loss=pd.DataFrame([{'Model':c['name'],'Epoch':i,'Loss':v} for c in m['configurations'] for i,v in enumerate(c['loss'],1)])
        st.subheader('Kurva loss pelatihan')
        st.altair_chart(alt.Chart(loss).mark_line().encode(x='Epoch:Q',y='Loss:Q',color='Model:N',tooltip=['Model','Epoch','Loss']).properties(height=230),width='stretch')
    elif choice == 'Uji model':
        matrix, roc = st.columns(2,gap='large')
        with matrix:
            st.subheader('Matriks kebingungan')
            st.altair_chart(confusion_chart(t),width='stretch')
            st.caption('Baris = aktual; kolom = prediksi.')
        with roc:
            st.subheader('Kurva ROC')
            points = alt.Chart(pd.DataFrame(t['roc'])).mark_line(color=GREEN,strokeWidth=3).encode(
                    x=alt.X('fpr:Q',title='False positive rate'),y=alt.Y('tpr:Q',title='True positive rate'),tooltip=['fpr','tpr'])
            baseline = alt.Chart(pd.DataFrame({'fpr':[0,1],'tpr':[0,1]})).mark_line(color='#869488',strokeDash=[4,4]).encode(x='fpr:Q',y='tpr:Q')
            st.altair_chart((baseline+points).properties(height=250),width='stretch')
            st.caption(f"ROC-AUC: {percentage(t['roc_auc'])} · Akurasi: {percentage(t['accuracy'])} · Precision p: {percentage(t['precision_p'])}.")
        st.warning('Recall kelas p yang tidak 100% berarti ada data dengan label p yang diprediksi sebagai e. Prediksi tidak boleh menjadi dasar keputusan konsumsi.')
    else:
        st.subheader('Peringkat ciri dari Random Forest')
        ranked = pd.DataFrame(m['importance'])
        st.altair_chart(alt.Chart(ranked).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X('importance:Q',title='Penurunan macro-F1 setelah fitur diacak'),y=alt.Y('label:N',sort='-x',title='Ciri'),
            color=alt.condition(alt.datum.selected,alt.value(GREEN),alt.value('#a9b7aa')),tooltip=['label','importance','selected']).properties(height=325),width='stretch')
        st.caption(f"{len(model['features'])} ciri terpilih. Peringkat dihitung hanya dari sub-split spesies di data latih.")
        st.subheader('Komposisi kelas data')
        classes = pd.DataFrame([{'Label':k,'Jumlah':v} for k,v in d['classes'].items()])
        st.altair_chart(alt.Chart(classes).mark_bar(color=GREEN,cornerRadiusEnd=4).encode(x='Jumlah:Q',y='Label:N',tooltip=['Label','Jumlah']).properties(height=150),width='stretch')
        st.dataframe([{'Bagian':name,'Baris':count,'Kelompok spesies':d['species_split'][name]} for name,count in d['split'].items()],hide_index=True,width='stretch')
    st.caption(d['split_strategy'])
    st.markdown(f"[Dataset UCI Secondary Mushroom]({d['source']}) dan [artikel sumber]({d['paper']}). Lisensi dataset: CC BY 4.0.")


def main():
    model, metrics, catalog, consumption = [read_json(f) for f in ('model.json','metrics.json','catalog.json','consumption.json')]
    with st.sidebar:
        st.markdown('## Spora')
        st.caption('Laboratorium jamur')
        menu = st.radio('Menu',['Klasifikasi','Galeri 3D','Evaluasi'],label_visibility='collapsed')
        st.divider()
        st.caption(f"{2 * len(catalog['pairs']) + len(catalog['singles'])} model 3D, {len(model['features'])} ciri masukan")
    if menu == 'Klasifikasi': classification(model,metrics)
    elif menu == 'Galeri 3D': gallery(catalog,consumption)
    else: evaluation(model,metrics)


main()
