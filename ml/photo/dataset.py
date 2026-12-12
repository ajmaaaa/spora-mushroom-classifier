"""Collect a balanced, attributed application-development sample from iNaturalist Open Data."""
import argparse
import hashlib
import io
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from threading import local

import requests
from PIL import Image, ImageOps

CLASSES = {
    'Agaricus xanthodermus': 118394, 'Amanita muscaria': 48715, 'Amanita pantherina': 48418,
    'Amanita phalloides': 52135, 'Auricularia auricula-judae': 50813, 'Boletus edulis': 48701,
    'Clathrus ruber': 56534, 'Coprinopsis atramentaria': 48521, 'Coprinus comatus': 47392,
    'Flammulina velutipes': 67594, 'Galerina marginata': 154735, 'Grifola frondosa': 53714,
    'Hericium erinaceus': 49158, 'Lactarius indigo': 120951, 'Laetiporus cincinnatus': 487301,
    'Laetiporus sulphureus': 53713, 'Pleurotus ostreatus': 48494, 'Tremella fuciformis': 143384,
}
UNKNOWN = {
    'Craterellus cornucopioides': 48607, 'Ganoderma lucidum': 125932, 'Gyromitra esculenta': 85120,
    'Pleurocybella porrigens': 48509, 'Tylopilus felleus': 63489,
    'Taraxacum officinale': 47602, 'Apis mellifera': 47219,
}
FILTER = {'quality_grade': 'research', 'photo_license': 'cc0,cc-by', 'photos': 'true'}
USER_AGENT = {'User-Agent': 'Spora/1.3 (educational mushroom recognition; curated open data sample)'}
BUCKET = 'https://inaturalist-open-data.s3.amazonaws.com/photos/'
HTTP = local()


def api(endpoint, **params):
    response = requests.get(f'https://api.inaturalist.org/v1/{endpoint}', params=params, headers=USER_AGENT, timeout=40)
    response.raise_for_status()
    return response.json()


def split_for(observer):
    bucket = int(hashlib.sha256(f'spora-18-v1:{observer}'.encode()).hexdigest()[:8], 16) % 100
    return 'test' if bucket >= 82 else 'validation' if bucket >= 64 else 'train'


def candidates(taxon):
    name, tid = taxon
    found = {}
    for order in ('asc', 'desc'):
        payload = api('observations', taxon_id=tid, per_page=200, order_by='id', order=order, **FILTER)
        for obs in payload['results']:
            if obs['taxon']['id'] != tid:
                continue
            qualifying = [p for p in obs['photos'] if p['license_code'] in {'cc-by', 'cc0'} and (p.get('url') or '').startswith(BUCKET)]
            if not qualifying:
                continue
            # Keep one view per observation; different views do not inflate the sample.
            p = next((p for p in qualifying if (p.get('original_dimensions') or {}).get('width', 0) >= 300), qualifying[0])
            found[obs['id']] = {'species':name,'taxon_id':tid,'observation_id':obs['id'],'photo_id':p['id'],
                'observer':obs['user']['id'],'date_observed':obs.get('observed_on'),'license':p['license_code'],
                'attribution':p['attribution'],'observation_url':f'https://www.inaturalist.org/observations/{obs["id"]}',
                'photo_url':p['url'].replace('/square.', '/medium.')}
    ordered = sorted(found.values(), key=lambda r:r['observation_id'])
    random.Random(tid).shuffle(ordered)
    goal = {'train':100,'validation':28,'test':28} if name in CLASSES else {'validation':23,'test':23}
    picked, photographers, counts = [], Counter(), Counter()
    for r in ordered:
        split = split_for(r['observer'])
        if split not in goal or counts[split] >= goal[split] or photographers[r['observer']] >= 4:
            continue
        r['split'] = split
        picked.append(r)
        photographers[r['observer']] += 1
        counts[split] += 1
    return picked


def download(job):
    root, row = job
    rel = f'images/{row["photo_id"]}.jpg'
    path = root / rel
    try:
        if not path.exists():
            if not hasattr(HTTP, 'session'):
                HTTP.session = requests.Session()
                HTTP.session.headers.update(USER_AGENT)
            response = HTTP.session.get(row['photo_url'], timeout=18)
            response.raise_for_status()
            with Image.open(io.BytesIO(response.content)) as source:
                image = ImageOps.exif_transpose(source).convert('RGB')
                if min(image.size) < 128:
                    return None
                image.thumbnail((500,500), Image.Resampling.LANCZOS)
                temporary = path.with_suffix('.part')
                image.save(temporary, format='JPEG', quality=91)
                temporary.replace(path)
        row['file'] = rel
        row['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        return row
    except (requests.RequestException, OSError, ValueError):
        return None


def main():
    p=argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    root=p.parse_args().output
    (root/'images').mkdir(parents=True,exist_ok=True)
    index=root/'sample_candidates.json'
    if index.exists():
        groups=json.loads(index.read_text())
    else:
        taxon_ids=','.join(map(str,CLASSES.values()))
        totals=api('observations/species_counts',taxon_id=taxon_ids,per_page=100,**FILTER)
        inventory={str(r['taxon']['id']):r['count'] for r in totals['results']}
        with ThreadPoolExecutor(max_workers=3) as pool:
            groups=[]
            for rows in pool.map(candidates, (CLASSES|UNKNOWN).items()):
                groups.extend(rows)
                if rows:
                    print('Sampled',rows[0]['species'],dict(Counter(r['split'] for r in rows)),flush=True)
        index.write_text(json.dumps(groups,ensure_ascii=False,indent=2)+'\n')
        (root/'source_inventory.json').write_text(json.dumps({'date':str(date.today()),'filter':FILTER,'counts_by_taxon':inventory},indent=2)+'\n')
    seen, used = [], set()
    with ThreadPoolExecutor(max_workers=15) as pool:
        for r in pool.map(download,((root,row) for row in groups)):
            if r is not None and r['sha256'] not in used:
                seen.append(r)
                used.add(r['sha256'])
    (root/'manifest.json').write_text(json.dumps(seen,ensure_ascii=False,indent=2)+'\n')
    print(f'{len(seen)} usable photos / {len(groups)} metadata candidates',flush=True)
    for name in CLASSES:
        counts=Counter(r['split'] for r in seen if r['species']==name)
        if min(counts['train'],counts['validation'],counts['test'])<12:
            raise RuntimeError(f'Insufficient independent data for {name}: {counts}')


if __name__=='__main__':
    main()
