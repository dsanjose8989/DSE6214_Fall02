"""Azure command job: fit training rows; select by validation macro F1 only."""
import argparse, hashlib, json, platform
from pathlib import Path
import pandas as pd
import sklearn
from sklearn.metrics import accuracy_score, f1_score, classification_report
from common import FEATURES, LABELS, SEED, candidates, pipeline

def fit_compare(train, validation):
    assert len(train) == 3096 and len(validation) == 664
    assert set(train.source_row_id).isdisjoint(validation.source_row_id)
    fitted, records = {}, []
    for name, classifier in candidates().items():
        model = pipeline(classifier)
        model.fit(train[FEATURES], train.Target)
        predictions = model.predict(validation[FEATURES])
        record = {'candidate': name, 'validation_accuracy': accuracy_score(validation.Target, predictions),
                  'validation_macro_f1': f1_score(validation.Target, predictions, labels=LABELS,
                                                 average='macro', zero_division=0)}
        records.append(record)
        fitted[name] = model
    # Stable, predeclared tie-break order is majority, logistic regression, forest.
    winner = max(records, key=lambda row: row['validation_macro_f1'])['candidate']
    return fitted, records, winner

def main():
    import mlflow, mlflow.sklearn
    from mlflow.models import infer_signature
    if sklearn.__version__ != '1.5.2':
        raise RuntimeError('Use the pinned scikit-learn 1.5.2 environment before producing the deployable model.')
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    root, out = Path(args.data), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    # There is deliberately no test path, test argument, or test.csv read here.
    train = pd.read_csv(root / 'train.csv')
    validation = pd.read_csv(root / 'validation.csv')
    fitted, records, winner = fit_compare(train, validation)
    with mlflow.start_run() as parent:
        mlflow.set_tags({'selection_metric': 'validation_macro_f1', 'test_used': 'false',
                         'feature_policy': 'eight_enrollment_fields'})
        mlflow.log_params({'seed': SEED, 'train_rows': len(train), 'validation_rows': len(validation),
                           'sklearn_version': sklearn.__version__, 'python_version': platform.python_version()})
        for record in records:
            name = record['candidate']
            with mlflow.start_run(run_name=name, nested=True):
                mlflow.log_params({k: v for k, v in candidates()[name].get_params().items() if v is not None})
                mlflow.log_metrics({k: v for k, v in record.items() if k != 'candidate'})
                report = classification_report(validation.Target, fitted[name].predict(validation[FEATURES]),
                                               labels=LABELS, output_dict=True, zero_division=0)
                mlflow.log_dict(report, 'validation_classification_report.json')
                mlflow.log_dict({'features': FEATURES, 'train_file_sha256': hashlib.sha256((root/'train.csv').read_bytes()).hexdigest(),
                                 'validation_file_sha256': hashlib.sha256((root/'validation.csv').read_bytes()).hexdigest()}, 'provenance.json')
        selected = fitted[winner]
        example = train[FEATURES].head(3).copy()
        signature = infer_signature(example, selected.predict(example))
        # MLflow serializes the entire sklearn Pipeline, not just the classifier.
        mlflow.sklearn.save_model(selected, path=str(out / 'model'), signature=signature,
                                  input_example=example, pip_requirements=[
                                      'scikit-learn==1.5.2', 'pandas==2.2.3', 'numpy==1.26.4',
                                      'mlflow==2.15.1', 'cloudpickle==3.1.1'])
        mlflow.sklearn.log_model(selected, artifact_path='selected_pipeline', signature=signature,
                                 input_example=example)
        summary = {'selected_candidate': winner, 'criterion': 'validation_macro_f1',
                   'test_used': False, 'refit_on_validation': False, 'results': records,
                   'encoded_features': int(selected.named_steps['preprocess'].transform(example).shape[1]),
                   'parent_run_id': parent.info.run_id}
        (out/'selection.json').write_text(json.dumps(summary, indent=2))
        pd.DataFrame(records).to_csv(out/'validation_comparison.csv', index=False)
        mlflow.log_dict(summary, 'selection.json')
        mlflow.log_artifact(str(out/'validation_comparison.csv'))
        # Round-trip serving consistency check uses training examples only.
        restored = mlflow.sklearn.load_model(str(out/'model'))
        assert list(restored.predict(example)) == list(selected.predict(example))
        print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
