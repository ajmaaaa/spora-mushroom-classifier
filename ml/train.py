"""Train Spora from the official UCI archive; export portable inference and evaluation JSON."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[1]
DATASET = 'https://archive.ics.uci.edu/dataset/848/secondary+mushroom+dataset'
PAPER = 'https://doi.org/10.1038/s41598-021-87602-3'
MORPHOLOGY = 'https://explore.beatymuseum.ubc.ca/mushroomsup/A_phalloides.html'
OYSTERS = 'https://ask.ifas.ufl.edu/publication/PP384'
SEED = 42
CONFIGS = ((8,), (16, 8), (32, 16, 8))
TOP_K = 7
BATCH_SIZE = 256
MAX_EPOCHS = 60
MISSING = '∅'
COLORS = dict(zip('nbgrkpewyulof', ('Cokelat', 'Krem kecokelatan', 'Abu-abu', 'Hijau', 'Hitam', 'Merah muda', 'Merah', 'Putih', 'Kuning', 'Ungu', 'Biru', 'Jingga', 'Tidak ada')))
COLORS['f'] = 'Tidak ada'
FIELDS = {
    'cap-diameter': ('Diameter tudung', 'cm', 'Lebar tudung pada bagian terlebar.', MORPHOLOGY),
    'cap-shape': ('Bentuk tudung', dict(b='Lonceng', c='Kerucut', x='Cembung', f='Datar', s='Cekung', p='Bulat', o='Lainnya'), 'Profil tudung dari samping.', MORPHOLOGY),
    'cap-surface': ('Permukaan tudung', dict(i='Berserat', g='Beralur', y='Bersisik', s='Halus', h='Mengilap', l='Seperti kulit', k='Lembut seperti sutra', t='Lengket', w='Berkerut', e='Berdaging', d='Kode d (tidak didefinisikan UCI)'), 'Tekstur yang dideskripsikan pada permukaan tudung.', MORPHOLOGY),
    'cap-color': ('Warna tudung', COLORS, 'Warna bagian atas tudung; dapat berubah seiring perkembangan.', MORPHOLOGY),
    'gill-attachment': ('Sambungan bilah', dict(a='Melekat lebar', x='Melekat sempit', d='Menurun ke batang', e='Bebas', s='Berlekuk', p='Pori, bukan bilah', f='Tidak ada', **{'?':'Tidak diketahui'}), 'Hubungan bilah dengan batang, atau pori jika tidak berbilah.', OYSTERS),
    'gill-spacing': ('Jarak bilah', dict(c='Rapat', d='Renggang', f='Tidak ada'), 'Kerapatan bilah di bawah tudung.', OYSTERS),
    'gill-color': ('Warna bilah', COLORS, 'Warna bilah di sisi bawah tudung.', MORPHOLOGY),
    'stem-height': ('Panjang batang', 'cm', 'Ukuran batang dari pangkal ke pangkal tudung.', MORPHOLOGY),
    'stem-width': ('Lebar batang', 'mm', 'Lebar batang.', MORPHOLOGY),
    'stem-root': ('Bentuk pangkal batang', dict(b='Menggembung', s='Membesar', c='Seperti gada', u='Seperti cawan', e='Lebar tetap', z='Bertali rizomorf', r='Berakar', f='Kode f (tidak didefinisikan UCI)'), 'Bentuk bagian terbawah batang; dapat tersembunyi di bawah tanah.', MORPHOLOGY),
    'stem-color': ('Warna batang', COLORS, 'Kategori warna batang.', MORPHOLOGY),
    'has-ring': ('Cincin batang', dict(t='Ada', f='Tidak ada'), 'Ada atau tidaknya cincin di batang; cincin bisa rusak.', MORPHOLOGY),
    'ring-type': ('Bentuk cincin', dict(c='Jaring laba-laba', e='Mudah hilang', f='Tidak ada', r='Melebar', g='Beralur', l='Besar', p='Menggantung', s='Menyelubungi', z='Berupa zona', y='Bersisik', m='Dapat digeser', **{'?':'Tidak diketahui'}), 'Tipe sisa selaput pada batang.', MORPHOLOGY),
}
NUMBERS = [key for key, (_, values, _, _) in FIELDS.items() if isinstance(values, str)]


def load_data(path):
    with ZipFile(path) as outer, ZipFile(BytesIO(outer.read('MushroomDataset.zip'))) as archive:
        with archive.open('MushroomDataset/primary_data.csv') as f:
            primary = pd.read_csv(f, sep=';', keep_default_na=False)
        with archive.open('MushroomDataset/secondary_data.csv') as f:
            secondary = pd.read_csv(f, sep=';', dtype={key:str for key in FIELDS if key not in NUMBERS}, keep_default_na=False)
    groups = np.repeat(np.arange(len(primary)), 353)
    if len(groups) != len(secondary) or not np.array_equal(primary['class'].to_numpy()[groups], secondary['class'].to_numpy()):
        raise ValueError('Archive ordering does not match the primary species records.')
    # Preserve original group membership before removing duplicates, including cross-species copies.
    # Deduplicate by candidate inputs so identical measured vectors cannot straddle splits.
    candidate = secondary[list(FIELDS)]
    conflict = secondary.groupby(list(FIELDS), sort=False)['class'].transform('nunique') > 1
    keep = ~(candidate.duplicated() | conflict)
    y = secondary.loc[keep, 'class'].reset_index(drop=True)
    x = candidate.loc[keep].reset_index(drop=True).replace('', MISSING)
    return x, y, groups[keep.to_numpy()], primary, len(secondary), int(conflict.sum())


def split_groups(groups, labels, portion, seed=SEED):
    return train_test_split(groups, test_size=portion, stratify=labels[groups], random_state=seed)


def encoder(keys):
    return ColumnTransformer([
        ('number', StandardScaler(), [f for f in keys if f in NUMBERS]),
        ('category', OneHotEncoder(handle_unknown='ignore', sparse_output=False), [f for f in keys if f not in NUMBERS]),
    ], remainder='drop')


def scores(y, prob, include_curves=False):
    pred = np.where(prob >= .5, 'p', 'e')
    out = dict(accuracy=accuracy_score(y,pred), macro_f1=f1_score(y,pred,average='macro'),
               precision_p=precision_score(y,pred,pos_label='p',zero_division=0), recall_p=recall_score(y,pred,pos_label='p'),
               f1_p=f1_score(y,pred,pos_label='p'), roc_auc=roc_auc_score(y=='p',prob))
    if include_curves:
        out['confusion'] = confusion_matrix(y,pred,labels=['e','p']).tolist()
        fpr,tpr,_ = roc_curve(y=='p',prob)
        # Preserve endpoints and keep the artifact light enough for both clients.
        index = np.linspace(0,len(fpr)-1,min(len(fpr),400),dtype=int)
        out['roc'] = [dict(fpr=float(fpr[i]),tpr=float(tpr[i])) for i in index]
    return out


def export_fields(pre, selected, training):
    numbers = [key for key in selected if key in NUMBERS]
    categories = [key for key in selected if key not in NUMBERS]
    output = []
    for i, key in enumerate(numbers + categories):
        name, values, desc, reference = FIELDS[key]
        row = dict(key=key,label=name,description=desc,source=dict(url=reference,title='Rujukan ciri morfologi'),dataset_url=DATASET)
        if key in numbers:
            norm = pre.named_transformers_['number']
            row.update(kind='number', mean=float(norm.mean_[i]),scale=float(norm.scale_[i]),
                       min=float(training[key].min()),max=float(training[key].max()),step=.01,unit=values,
                       default=round(float(training[key].median()),2))
        else:
            choices = pre.named_transformers_['category'].categories_[i-len(numbers)].tolist()
            row.update(kind='category',default=str(training[key].mode().iloc[0]),options=[
                dict(value=value,label='Tidak tercatat' if value==MISSING else values[value]) for value in choices])
        output.append(row)
    return output


def dump(name, payload):
    (ROOT / 'shared' / name).write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2)+'\n')


def main():
    path = ROOT/'data'/'secondary_mushroom.zip'
    x,y,groups,primary,raw_rows,conflicts = load_data(path)
    labels = primary['class'].to_numpy()
    training, held = split_groups(np.arange(len(primary)), labels, .30)
    validation, testing = split_groups(held, labels, .50)
    fit_rf, rank_rf = split_groups(training, labels, .25)
    train, valid, test = [np.nonzero(np.isin(groups,g))[0] for g in (training, validation, testing)]
    fit, rank = [np.nonzero(np.isin(groups,g))[0] for g in (fit_rf,rank_rf)]
    assert not (set(training)&set(validation) or set(training)&set(testing) or set(validation)&set(testing))
    from sklearn.pipeline import make_pipeline
    rf = make_pipeline(encoder(list(FIELDS)), RandomForestClassifier(n_estimators=110,min_samples_leaf=3,n_jobs=4,random_state=SEED))
    rf.fit(x.iloc[fit],y.iloc[fit])
    result = permutation_importance(rf,x.iloc[rank],y.iloc[rank],scoring='f1_macro',n_repeats=3,random_state=SEED)
    ranking = sorted(zip(FIELDS,result.importances_mean,strict=True),key=lambda f:(-f[1],f[0]))
    selected = [key for key,_ in ranking[:TOP_K]]
    pre = encoder(selected)
    x_train = pre.fit_transform(x.iloc[train]); x_valid = pre.transform(x.iloc[valid]); x_test = pre.transform(x.iloc[test])
    fields = export_fields(pre,selected,x.iloc[train]); model_keys=[field['key'] for field in fields]
    experiment = []; networks=[]
    with threadpool_limits(limits=1):
        for i,hidden in enumerate(CONFIGS,1):
            name = f'BPNN {i}'
            net = MLPClassifier(hidden_layer_sizes=hidden,activation='relu',solver='adam',learning_rate_init=.001,
                                max_iter=MAX_EPOCHS,batch_size=BATCH_SIZE,random_state=SEED,tol=1e-4,n_iter_no_change=12)
            net.fit(x_train,y.iloc[train]); prob=net.predict_proba(x_valid)[:,1]
            validation_scores = scores(y.iloc[valid],prob)
            experiment.append(dict(name=name,hidden=list(hidden),validation=validation_scores,epochs=net.n_iter_, loss=[float(v) for v in net.loss_curve_]))
            networks.append(net)
            print(name, 'epochs',net.n_iter_,'validation macro-F1',round(validation_scores['macro_f1'],4),flush=True)
    best = max(range(len(experiment)),key=lambda i:experiment[i]['validation']['macro_f1'])
    model = networks[best]; out = model.predict_proba(x_test)[:,1]
    test_scores = scores(y.iloc[test],out,True)
    examples=[]
    for target in ('e','p'):
        for j,idx in enumerate(test):
            row=x.iloc[idx]
            if y.iloc[idx] != target or any(row[key] not in {o['value'] for o in f['options']} if f['kind']=='category' else not f['min'] <= float(row[key]) <= f['max'] for f,key in zip(fields,model_keys,strict=True)):
                continue
            examples.append(dict(features={f['key']:float(row[f['key']]) if f['kind']=='number' else row[f['key']] for f in fields},
                                 **{'class':target},probability_p=float(out[j])))
            break
    assert len(examples)==2
    name=experiment[best]['name']
    dump('model.json',dict(features=fields,layers=[dict(weights=w.tolist(),bias=b.tolist()) for w,b in zip(model.coefs_,model.intercepts_,strict=True)],configuration=name))
    split = dict(train=len(train),validation=len(valid),test=len(test))
    dump('metrics.json',dict(dataset=dict(source=DATASET,paper=PAPER,archive_sha256=sha256(path.read_bytes()).hexdigest(),rows=len(x),raw_rows=raw_rows,features=len(selected),candidate_features=len(FIELDS),classes={k:int((y==k).sum()) for k in ('e','p')},split=split,
        species_split=dict(train=len(training),validation=len(validation),test=len(testing)),split_strategy='Holdout terstratifikasi menurut kelompok spesies (70/15/15 kira-kira); tidak ada spesies yang muncul di lebih dari satu split.', conflict_rows_removed=conflicts),
        configurations=experiment,selected=name,test=test_scores,importance=[dict(key=k,label=FIELDS[k][0],importance=float(v),selected=k in selected) for k,v in ranking],input_examples=examples,
        parameters=dict(random_seed=SEED,solver='Adam',learning_rate=.001,batch_size=BATCH_SIZE,max_epochs=MAX_EPOCHS,rf_estimators=110,feature_selection='Permutation importance, macro-F1, pada sub-split spesies dari train',sklearn=sklearn.__version__)))
    print('selected',name,'test', {k:v for k,v in test_scores.items() if k != 'roc'},'split',split, 'features',model_keys,flush=True)


if __name__=='__main__':
    main()
