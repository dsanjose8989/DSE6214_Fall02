"""Reproduce the original split; preserve original raw bytes and row indexes."""
import argparse, hashlib, json
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from src.common import FEATURES, LABELS, SEED

EXPECTED_SHA256 = '3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae'

def prepare(raw, output):
    raw, output = Path(raw), Path(output)
    digest = hashlib.sha256(raw.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError('Raw data SHA-256 does not match the audited source; do not silently resplit.')
    frame = pd.read_csv(raw, sep=';')
    frame.columns = frame.columns.str.strip()
    assert frame.shape == (4424, 37)
    assert frame.isna().sum().sum() == 0 and frame.duplicated().sum() == 0
    assert set(frame.Target) == set(LABELS)
    train_ids, hold_ids = train_test_split(frame.index, test_size=.30,
                                         stratify=frame.Target, random_state=SEED)
    val_ids, test_ids = train_test_split(hold_ids, test_size=.50,
                                       stratify=frame.loc[hold_ids, 'Target'], random_state=SEED)
    assert [len(train_ids), len(val_ids), len(test_ids)] == [3096, 664, 664]
    assert not (set(train_ids) & set(val_ids) or set(train_ids) & set(test_ids) or set(val_ids) & set(test_ids))
    files = {}
    for name, ids in [('train', train_ids), ('validation', val_ids), ('test', test_ids)]:
        destination = output / ('holdout' if name == 'test' else 'train_val') / (name + '.csv')
        destination.parent.mkdir(parents=True, exist_ok=True)
        selected = frame.loc[ids, FEATURES + ['Target']].copy()
        selected.insert(0, 'source_row_id', ids)
        selected.to_csv(destination, index=False)
        files[name] = {'rows': len(ids), 'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
                       'source_row_ids': list(map(int, ids))}
    manifest = {'raw_sha256': digest, 'random_seed': SEED, 'features': FEATURES,
                'split_method': 'stratified 70/15/15 in two calls; original row order retained',
                'splits': files, 'test_policy': 'Excluded from training job inputs and code upload.'}
    (output / 'split_manifest.json').write_text(json.dumps(manifest, indent=2))
    return manifest

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw', default='data/raw/data.csv')
    parser.add_argument('--output', default='data')
    args = parser.parse_args()
    result = prepare(args.raw, args.output)
    print({name: value['rows'] for name, value in result['splits'].items()})
