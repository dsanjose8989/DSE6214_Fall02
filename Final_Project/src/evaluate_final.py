"""Separate, explicit final evaluation of a frozen pipeline. Never fits a model."""
import argparse, json
from pathlib import Path
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from common import FEATURES, LABELS

def main():
    import mlflow, mlflow.sklearn
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', required=True)
    parser.add_argument('--test', required=True)
    parser.add_argument('--output', default='final_evaluation')
    parser.add_argument('--confirm-final-evaluation', action='store_true', required=True)
    args = parser.parse_args()
    out = Path(args.output)
    if (out/'final_test_metrics.json').exists():
        raise RuntimeError('Final test evidence already exists; do not overwrite or repeatedly select on test.')
    test = pd.read_csv(args.test)
    assert len(test) == 664
    model = mlflow.sklearn.load_model(args.model)
    predictions = model.predict(test[FEATURES])
    metrics = {'test_accuracy': accuracy_score(test.Target, predictions),
               'test_macro_f1': f1_score(test.Target, predictions, labels=LABELS, average='macro', zero_division=0)}
    out.mkdir(parents=True, exist_ok=True)
    report = classification_report(test.Target, predictions, labels=LABELS, output_dict=True, zero_division=0)
    matrix = confusion_matrix(test.Target, predictions, labels=LABELS)
    (out/'final_test_metrics.json').write_text(json.dumps(metrics, indent=2))
    (out/'classification_report.json').write_text(json.dumps(report, indent=2))
    pd.DataFrame(matrix, index=LABELS, columns=LABELS).to_csv(out/'confusion_matrix.csv')
    rows = test[['source_row_id','Target']].copy()
    rows['prediction'] = predictions
    rows.to_csv(out/'test_predictions.csv', index=False)
    rows[(rows.Target == 'Dropout') & (rows.prediction != 'Dropout')].to_csv(out/'missed_dropout_cases.csv', index=False)
    mlflow.set_experiment('dse6214-student-outcomes')
    with mlflow.start_run(run_name='frozen-pipeline-final-test'):
        mlflow.set_tags({'phase': 'final_test', 'model_path': args.model, 'no_refitting': 'true'})
        mlflow.log_metrics(metrics)
        mlflow.log_artifacts(str(out))
    print(json.dumps(metrics, indent=2))

if __name__ == '__main__':
    main()
