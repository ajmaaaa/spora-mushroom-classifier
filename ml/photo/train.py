"""Fit a compact image classifier and audit it on held-out observers and simulated screen photos."""
import argparse
import io
import json
import math
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
from onnx import helper, numpy_helper, TensorProto
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.neural_network import MLPClassifier

from dataset import CLASSES

SIZE = 224
WIDTH = 1280
OUTPUT = 'spora_probabilities'
MEAN = np.array([.485,.456,.406],dtype=np.float32)
STD = np.array([.229,.224,.225],dtype=np.float32)


def screen_photo(source, seed):
    rng=np.random.default_rng(seed)
    source.thumbnail((432,432),Image.Resampling.LANCZOS)
    width,height=source.size
    edge=max(width,height)
    pad=int(edge*rng.uniform(.03,.14))
    frame=Image.new('RGB',(width+2*pad,height+2*pad),(27,27,30))
    frame.paste(ImageEnhance.Color(source).enhance(float(rng.uniform(.82,1.16))), (pad,pad))
    dx,dy=rng.uniform(-.065,.065,size=2)
    frame=frame.transform(frame.size,Image.Transform.AFFINE,(1,dx,-dx*frame.height/2,dy,1,-dy*frame.width/2),Image.Resampling.BICUBIC,fillcolor=(27,27,30))
    frame=frame.rotate(float(rng.uniform(-8,8)),resample=Image.Resampling.BICUBIC,fillcolor=(27,27,30))
    arr=np.asarray(frame,dtype=np.float32).copy()
    rows,cols=np.ogrid[:frame.height,:frame.width]
    arr*= (1+float(rng.uniform(.014,.055))*np.sin(rows*rng.uniform(.6,1.8)))[:,:,None]
    glare=np.exp(-((cols/frame.width-rng.uniform(.1,.9))**2+(rows/frame.height-rng.uniform(.0,.8))**2)/.065)
    arr+=float(rng.uniform(7,29))*glare[:,:,None]
    arr+=rng.normal(0,1.8,size=arr.shape)
    frame=Image.fromarray(arr.clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(float(rng.uniform(.25,.85))))
    mem=io.BytesIO(); frame.save(mem,format='JPEG',quality=int(rng.integers(53,89))); mem.seek(0)
    with Image.open(mem) as decoded:
        return decoded.convert('RGB')


def tensor(image):
    # This square RGB resize is mirrored by PhotoClassifier.java.
    raw=np.asarray(image.resize((SIZE,SIZE),Image.Resampling.BILINEAR),dtype=np.float32)
    return ((raw/255-MEAN)/STD).transpose(2,0,1)


def features_path(path, net, name, rows):
    session_options=ort.SessionOptions(); session_options.intra_op_num_threads=4; session_options.inter_op_num_threads=1
    session=ort.InferenceSession(str(net),sess_options=session_options,providers=['CPUExecutionProvider'])
    blocks=[]
    for first in range(0,len(rows),24):
        block=rows[first:first+24]; images=[]
        for r in block:
            with Image.open(path/r['file']) as raw:
                img=raw.convert('RGB')
            images.append(tensor(img))
            if name=='train':
                images.append(tensor(screen_photo(ImageOps.mirror(img),r['photo_id'])))
            else:
                images.append(tensor(screen_photo(img,r['photo_id']+1203)))
        features=np.asarray(session.run(None,{'input':np.stack(images)})[0])
        blocks.append(features.reshape(len(block),2,WIDTH))
    vector=np.concatenate(blocks)
    return vector/np.maximum(np.linalg.norm(vector,axis=2,keepdims=True),1e-8)*np.float32(math.sqrt(WIDTH))


def probs(head, x):
    return head.predict_proba(x.reshape(-1,WIDTH)).reshape(len(x),2,-1)


def selection(p):
    best=p.argmax(axis=-1)
    ordered=np.sort(p,axis=-1)
    return best,ordered[...,-1],ordered[...,-1]-ordered[...,-2]


def threshold_grid(p_known, y, p_unknown):
    best,confidence,margin=selection(p_known)
    _,uconfidence,umargin=selection(p_unknown)
    passed=[]; all_choices=[]
    for t in np.arange(.35,.991,.025):
        for m in np.arange(.05,.451,.05):
            select=(confidence>=t)&(margin>=m)
            right=select&(best==y[:,None])
            coverage=select.mean(axis=0)
            precision=right.sum(axis=0)/np.maximum(select.sum(axis=0),1)
            rejection=1-((uconfidence>=t)&(umargin>=m)).mean(axis=0)
            quality=(float(min(precision))>=.85 and float(min(rejection))>=.80)
            entry=(float(t),float(m),float(min(coverage)),float(min(precision)),float(min(rejection)))
            all_choices.append(entry)
            if quality: passed.append(entry)
    if passed:
        return max(passed,key=lambda x:(x[2],x[3],x[4])),True
    # Prefer not to guess when the validation target is not achieved.
    return max(all_choices,key=lambda x:(min(x[3]/.85,x[4]/.80,1),x[2])),False


def summarize(p, y, t, m, labels):
    best,conf,margin=selection(p)
    accepted=(conf>=t)&(margin>=m)
    known=y>=0
    yk=y[known]
    u=accepted[~known]
    raw=classification_report(yk,best[known],labels=range(len(labels)),target_names=labels,output_dict=True,zero_division=0)
    safe_pred=np.where(accepted[known],best[known],len(labels))
    right=(best[known]==yk)&accepted[known]
    per_species={n:{'support':int(raw[n]['support']),'precision':raw[n]['precision'],'recall':raw[n]['recall'],'f1':raw[n]['f1-score'],
        'coverage':float(accepted[known][yk==i].mean()),'correct_and_accepted':float(right[yk==i].mean())}
        for i,n in enumerate(labels)}
    pairs=[('Flammulina velutipes','Galerina marginata'),('Amanita muscaria','Amanita pantherina'),
           ('Coprinus comatus','Coprinopsis atramentaria'),('Laetiporus sulphureus','Laetiporus cincinnatus')]
    results=[]
    for a,b in pairs:
        i,j=labels.index(a),labels.index(b)
        aa,bb=yk==i,yk==j
        results.append({'first':a,'second':b,'support':[int(aa.sum()),int(bb.sum())],
            'first_as_second':int((best[known][aa]==j).sum()),'second_as_first':int((best[known][bb]==i).sum()),
            'first_as_second_after_rejection':int((safe_pred[aa]==j).sum()),'second_as_first_after_rejection':int((safe_pred[bb]==i).sum())})
    return {'known':int(known.sum()),'unknown':int((~known).sum()),'top1_accuracy':float(accuracy_score(yk,best[known])),
        'macro_f1':float(f1_score(yk,best[known],average='macro')),
        'accepted_accuracy':float(right.sum()/accepted[known].sum()) if accepted[known].any() else None,
        'coverage':float(accepted[known].mean()),'correct_and_accepted':float(right.mean()),'unknown_rejection':float(1-u.mean()),
        'unknown_false_accepts':int(u.sum()),'species':per_species,'pairs':results,
        'confusion':confusion_matrix(yk,best[known],labels=range(len(labels))).tolist(),
        'confusion_with_rejection':confusion_matrix(yk,safe_pred,labels=range(len(labels)+1))[:-1].tolist()}


def add_head(model, head):
    graph=model.graph
    feature=graph.output[0].name
    graph.ClearField('output')
    def constant(name,value):
        graph.initializer.append(numpy_helper.from_array(np.asarray(value,dtype=np.float32),name))
        return name
    def node(kind,ins,out,**kwargs):
        graph.node.append(helper.make_node(kind,ins,[out],**kwargs)); return out
    length=node('ReduceL2',[feature],'spora_length',axes=[1],keepdims=1)
    length=node('Max',[length,constant('spora_eps',1e-8)],'spora_denominator')
    x=node('Div',[feature,length],'spora_normalized')
    x=node('Mul',[x,constant('spora_scale',math.sqrt(WIDTH))],'spora_embedding')
    layers=list(zip(head.coefs_,head.intercepts_)) if isinstance(head,MLPClassifier) else [(head.coef_.T,head.intercept_)]
    for i,(weights,bias) in enumerate(layers):
        x=node('Gemm',[x,constant(f'spora_w{i}',weights),constant(f'spora_b{i}',bias)],f'spora_dense{i}')
        if i<len(layers)-1:
            x=node('Relu',[x],f'spora_relu{i}')
    node('Softmax',[x],OUTPUT,axis=1)
    graph.output.append(helper.make_tensor_value_info(OUTPUT,TensorProto.FLOAT,['batch_size',len(CLASSES)]))
    onnx.checker.check_model(model)
    return model


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('dataset',type=Path); parser.add_argument('backbone',type=Path)
    parser.add_argument('artifacts',type=Path); parser.add_argument('android_assets',type=Path)
    args=parser.parse_args(); rows=json.loads((args.dataset/'manifest.json').read_text())
    labels=sorted(CLASSES)
    idx={v:i for i,v in enumerate(labels)}
    data={split:[r for r in rows if r['split']==split] for split in ('train','validation','test')}
    observers=[{r['observer'] for r in group} for group in data.values()]
    assert not (observers[0]&observers[1] or observers[0]&observers[2] or observers[1]&observers[2])
    args.artifacts.mkdir(parents=True,exist_ok=True); args.android_assets.mkdir(parents=True,exist_ok=True)
    backbone=onnx.load(args.backbone)
    # The verified ONNX Model Zoo MobileNet V2 graph ends in a 1280→1000 ImageNet head.
    final=backbone.graph.node[-1]; assert final.op_type=='Gemm' and final.output[0]==backbone.graph.output[0].name
    feature=final.input[0]; del backbone.graph.node[-1]; backbone.graph.ClearField('output')
    backbone.graph.output.append(helper.make_tensor_value_info(feature,TensorProto.FLOAT,['batch_size',WIDTH]))
    onnx_path=args.artifacts/'mobilenet_embeddings.onnx'; onnx.save(backbone,onnx_path)
    vectors={}; ys={}
    for split, group in data.items():
        print(f'Embedding {split}: {len(group)} photos × 2 views',flush=True)
        vectors[split]=features_path(args.dataset,onnx_path,split,group)
        ys[split]=np.array([idx.get(r['species'],-1) for r in group])
    fit=vectors['train'].reshape(-1,WIDTH); fit_y=np.repeat(ys['train'],2)
    candidates=[('Regresi logistik',LogisticRegression(C=.2,max_iter=300)),
                ('BPNN 128',MLPClassifier(hidden_layer_sizes=(128,),alpha=.005,max_iter=40,batch_size=128,random_state=42))]
    scores=[]
    vknown=ys['validation']>=0
    for name,head in candidates:
        head.fit(fit,fit_y)
        v=probs(head,vectors['validation'])
        f1=[float(f1_score(ys['validation'][vknown],v[vknown,i].argmax(axis=1),average='macro')) for i in range(2)]
        scores.append({'head':name,'macro_f1_original':f1[0],'macro_f1_screen_simulated':f1[1]})
        print(name,f1,flush=True)
    winner=max(range(len(scores)),key=lambda i:min(scores[i]['macro_f1_original'],scores[i]['macro_f1_screen_simulated']))
    name,head=candidates[winner]
    validation=probs(head,vectors['validation'])
    (threshold,margin,_,_,_),calibrated=threshold_grid(validation[vknown],ys['validation'][vknown],validation[~vknown])
    result={'architecture':f'MobileNetV2 (frozen) + {name}','candidate_validation':scores,'classes':labels,
        'threshold':threshold,'margin':margin,'validation_calibration_passed':calibrated,
        'acceptance_targets':{'macro_f1':.75,'accepted_accuracy':.85,'coverage':.70,'unknown_rejection':.80}}
    ptest=probs(head,vectors['test'])
    for i,condition in enumerate(('original','screen_simulated')):
        result[condition]=summarize(ptest[:,i],ys['test'],threshold,margin,labels)
    target=result['acceptance_targets']
    result['passed_simulated_screen_targets']=all((result['screen_simulated'][k] or 0)>=v for k,v in target.items())
    out=args.android_assets/'classifier.onnx'; onnx.save(add_head(backbone,head),out)
    s=ort.InferenceSession(str(out),providers=['CPUExecutionProvider'])
    with Image.open(args.dataset/data['test'][0]['file']) as raw: sample=tensor(raw.convert('RGB'))[None]
    exported=np.asarray(s.run(None,{'input':sample})[0])[0]
    np.testing.assert_allclose(exported,ptest[0,0],atol=.00015,rtol=0)
    config={key:result[key] for key in ('classes','threshold','margin')}; config['experimental']=not result['passed_simulated_screen_targets']
    (args.android_assets/'config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
    (args.artifacts/'evaluation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    decisions=[]; best,confidence,gap=selection(ptest)
    for i,row in enumerate(data['test']):
        decisions.append({'observation_id':row['observation_id'],'file':row['file'],'species':row['species'],'in_scope':bool(ys['test'][i]>=0),
            **{cond:{'top1':labels[best[i,j]],'score':float(confidence[i,j]),'margin':float(gap[i,j]),'accepted':bool(confidence[i,j]>=threshold and gap[i,j]>=margin)} for j,cond in enumerate(('original','screen_simulated'))}})
    (args.artifacts/'test_predictions.json').write_text(json.dumps(decisions,indent=2)+'\n')
    print(json.dumps({k:{m:v for m,v in result[k].items() if m not in ('species','pairs','confusion','confusion_with_rejection')} for k in ('original','screen_simulated')},indent=2),flush=True)


if __name__=='__main__':
    main()
