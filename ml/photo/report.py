"""Export photo provenance, predictions, and accuracy into the project submission folder."""
import argparse
import json
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

from dataset import CLASSES


def add_sheet(book, title, heading, data, percentages=()):
    sheet=book.create_sheet(title)
    sheet.append(heading)
    lengths=[len(h) for h in heading]
    for row in data:
        sheet.append(row)
        lengths=[max(a,len(str(b))) for a,b in zip(lengths,row)]
    for cell in sheet[1]: cell.font=Font(bold=True)
    for i,length in enumerate(lengths,1):
        sheet.column_dimensions[get_column_letter(i)].width=max(12,min(56,length+2))
    for i in percentages:
        for cell in sheet[get_column_letter(i)][1:]: cell.number_format='0.00%'
    sheet.freeze_panes='B2'
    sheet.auto_filter.ref=sheet.dimensions
    sheet.sheet_view.showGridLines=False
    return sheet


def percent(v): return '—' if v is None else f'{100*v:.2f}%'.replace('.',',')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('dataset',type=Path); p.add_argument('artifacts',type=Path); p.add_argument('output',type=Path)
    args=p.parse_args(); args.output.mkdir(parents=True,exist_ok=True)
    dataset=json.loads((args.dataset/'manifest.json').read_text())
    wanted=json.loads((args.dataset/'sample_candidates.json').read_text())
    stock=json.loads((args.dataset/'source_inventory.json').read_text())
    result=json.loads((args.artifacts/'evaluation.json').read_text())
    predictions=json.loads((args.artifacts/'test_predictions.json').read_text())
    available=set(r['photo_id'] for r in dataset)
    counts=Counter((r['species'],r['split']) for r in dataset)
    book=Workbook(); del book['Sheet']
    add_sheet(book,'Inventaris',['Spesies','Cakupan','Observasi publik CC0/CC BY','Foto latih','Foto validasi','Foto uji','Total foto dipakai','Sumber takson'],
        [(n,'18 kelas' if n in CLASSES else 'Di luar cakupan',stock['counts_by_taxon'].get(str(t)),a:=counts[n,'train'],b:=counts[n,'validation'],c:=counts[n,'test'],a+b+c,f'https://www.inaturalist.org/taxa/{t}') for n,t in sorted({r['species']:r['taxon_id'] for r in dataset}.items())])
    add_sheet(book,'Lisensi foto',['Spesies','Pembagian','ID observasi','ID foto','ID fotografer','Lisensi foto','Kredit','Halaman observasi','URL foto','Berkas lokal','SHA-256'],
        [(r['species'],r['split'],r['observation_id'],r['photo_id'],r['observer'],r['license'],r['attribution'],r['observation_url'],r['photo_url'],r['file'],r['sha256']) for r in dataset])
    add_sheet(book,'Tidak masuk sampel',['Spesies','Pembagian','ID observasi','ID foto','Halaman observasi','Keterangan'],
        [(r['species'],r['split'],r['observation_id'],r['photo_id'],r['observation_url'],'Tidak lolos unduh/dekode/ukuran 128 px atau SHA-256 duplikat') for r in wanted if r['photo_id'] not in available])
    conditions=('original','screen_simulated')
    add_sheet(book,'Evaluasi',['Kondisi','Foto dalam kelas','Foto luar kelas','Akurasi top-1','Macro-F1','Akurasi prediksi diterima','Cakupan','Benar dan diterima','Penolakan luar kelas','Luar kelas keliru diterima'],
        [(k,r['known'],r['unknown'],r['top1_accuracy'],r['macro_f1'],r['accepted_accuracy'],r['coverage'],r['correct_and_accepted'],r['unknown_rejection'],r['unknown_false_accepts']) for k in conditions for r in [result[k]]],percentages=range(4,10))
    add_sheet(book,'Per spesies',['Kondisi','Spesies','Jumlah uji','Precision top-1','Recall top-1','F1 top-1','Cakupan','Benar dan diterima'],
        [(k,n,m['support'],m['precision'],m['recall'],m['f1'],m['coverage'],m['correct_and_accepted']) for k in conditions for n,m in result[k]['species'].items()],percentages=range(4,9))
    add_sheet(book,'Pasangan mirip',['Kondisi','Spesies A','Spesies B','Jumlah A','Jumlah B','A ditebak B (top-1)','B ditebak A (top-1)','A diterima sebagai B','B diterima sebagai A'],
        [(k,r['first'],r['second'],*r['support'],r['first_as_second'],r['second_as_first'],r['first_as_second_after_rejection'],r['second_as_first_after_rejection']) for k in conditions for r in result[k]['pairs']])
    for k in conditions:
        add_sheet(book,'Matriks '+k[:21],['Aktual → Prediksi',*result['classes'],'Ditolak'],
            [(name,*row) for name,row in zip(result['classes'],result[k]['confusion_with_rejection'])])
    add_sheet(book,'Prediksi individual',['Observasi','Berkas','Label','Dalam cakupan','Kondisi','Top-1','Skor','Selisih','Diterima'],
        [(r['observation_id'],r['file'],r['species'],r['in_scope'],k,r[k]['top1'],r[k]['score'],r[k]['margin'],r[k]['accepted']) for r in predictions for k in conditions],percentages=(7,8))
    notes=add_sheet(book,'Cara membaca',['Keterangan','Isi'],[
        ('Arsitektur',result['architecture']),('Sumber foto','https://registry.opendata.aws/inaturalist-open-data/'),('Tanggal inventaris',stock['date']),
        ('Filter','Research Grade, foto CC0 atau CC BY. Satu foto tiap observasi dan maksimal empat per fotografer per spesies.'),
        ('Pemisahan','ID fotografer menentukan split secara global. Foto duplikat identik dibuang dari seluruh sampel.'),
        ('Cakupan','Persentase foto 18 spesies yang diterima setelah ambang skor dan selisih dua keluaran tertinggi.'),
        ('Akurasi setelah penolakan','Persentase prediksi benar dari foto dalam cakupan yang diterima. Tidak termasuk gambar yang ditolak.'),
        ('Penolakan luar kelas','Persentase foto di luar 18 spesies yang ditolak. Bukan jaminan menolak semua spesies lain.'),
        ('Uji foto layar','Simulasi perangkat lunak: bingkai, kemiringan, pantulan, garis layar, blur dan JPEG. Bukan pengujian kamera HP fisik.'),
        ('Keamanan','Hanya untuk edukasi, bukan panduan konsumsi.')]); notes.column_dimensions['B'].width=93
    for cell in notes['B'][1:]: cell.alignment=Alignment(wrap_text=True,vertical='top')
    for i in range(2,notes.max_row+1): notes.row_dimensions[i].height=35
    book.save(args.output/'Dataset_dan_Evaluasi_Foto_Spora_18.xlsx')
    screen=result['screen_simulated']; verdict='Lulus target awal pada simulasi.' if result['passed_simulated_screen_targets'] else 'Belum lulus target awal pada simulasi. Pakai hanya sebagai fitur eksperimental.'
    totals=Counter(r['split'] for r in dataset)
    text=f'''# Pengujian pengenal foto Spora — 18 spesies

**Kesimpulan: {verdict}** Tidak ada klaim kelayakan untuk mengenali jamur liar atau menentukan keamanan konsumsi.

## Sumber dan pembagian

Sumber: [iNaturalist Licensed Observation Images](https://registry.opendata.aws/inaturalist-open-data/), foto CC0 atau CC BY, inventaris {stock['date']}. Sampel berisi **{len(dataset)} foto dari observasi berbeda**: {totals['train']} latih, {totals['validation']} validasi, {totals['test']} uji. Foto validasi dan uji mencakup gambar di luar 18 spesies. ID fotografer menentukan pembagian, sehingga foto dari fotografer yang sama tidak bocor antar pembagian. Total publik di Excel adalah **observasi yang cocok dengan filter**, bukan jumlah foto yang dipakai. Arsip UCI Secondary Mushroom tetap untuk eksperimen tabular dan tidak digabung.

Arsitektur: **{result['architecture']}**. Bobot ekstraktor berasal dari [ONNX Model Zoo MobileNetV2](https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet), Apache 2.0. Bagian klasifikasi dipilih berdasarkan macro-F1 validasi terendah dari dua kondisi. Ambang skor dan selisih top-1/top-2 dipilih pada validasi, bukan pada uji. Skor keluaran bukan probabilitas bahwa spesies pasti benar.

## Hasil uji yang ditahan

| Metrik | Foto asli | Simulasi foto layar | Target awal simulasi |
|---|---:|---:|---:|
'''
    for k,label in [('top1_accuracy','Akurasi top-1 (sebelum penolakan)'),('macro_f1','Macro-F1 (bobot tiap spesies sama)'),('accepted_accuracy','Akurasi pada foto dalam cakupan yang diterima'),('coverage','Cakupan foto dalam 18 spesies yang diterima'),('correct_and_accepted','Foto dalam cakupan yang benar sekaligus diterima'),('unknown_rejection','Penolakan foto di luar 18 spesies')]:
        text+=f'| {label} | {percent(result["original"][k])} | {percent(screen[k])} | {percent(result["acceptance_targets"].get(k))} |\n'
    text+=f'''
Foto uji: {screen['known']} dalam cakupan dan {screen['unknown']} di luar cakupan. Pada simulasi, **{screen['unknown_false_accepts']}** foto luar cakupan tetap memperoleh tebakan. Lihat lembar *Per spesies*, *Pasangan mirip*, dan *Prediksi individual* untuk memeriksa kesalahan ini. Evaluasi asli dan simulasi memakai foto sumber yang sama untuk hasil berpasangan; keduanya bukan dua set foto independen.

Akurasi top-1 menghitung tebakan benar tanpa ambang penolakan. Macro-F1 memberi bobot yang sama untuk kelas yang banyak maupun sedikit. Akurasi setelah penolakan selalu dibaca bersama cakupan supaya skor tinggi tidak menyamarkan banyaknya foto yang ditolak.

## Batas pengujian layar

Simulasi menambahkan bingkai layar, kemiringan, pantulan, garis pemindaian, blur, dan kompresi JPEG. **Simulasi tidak menggantikan uji dengan HP yang benar-benar memotret laptop.** Untuk uji fisik, buka foto di pembagian `test`, jepret dari sudut dan kondisi cahaya berbeda, lalu catat label, hasil Spora, dan status penolakan per spesies. Jangan memakai foto uji kembali untuk melatih model.
'''
    (args.output/'Laporan_Akurasi_Pengenal_Foto_Spora.md').write_text(text)
    print('Workbook and evaluation report written to',args.output)


if __name__=='__main__':
    main()
