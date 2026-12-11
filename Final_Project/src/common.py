"""Enrollment-only features and fresh preprocessing for every candidate."""
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

CATEGORICAL = ['Application mode', 'Course', 'Daytime/evening attendance', 'Previous qualification']
NUMERIC = ['Application order', 'Previous qualification (grade)', 'Admission grade', 'Age at enrollment']
FEATURES = CATEGORICAL + NUMERIC
LABELS = ['Dropout', 'Enrolled', 'Graduate']
SEED = 42

def preprocessing():
    return ColumnTransformer([
        ('categorical', Pipeline([
            ('impute', SimpleImputer(strategy='most_frequent')),
            ('encode', OneHotEncoder(handle_unknown='ignore')),
        ]), CATEGORICAL),
        ('numeric', Pipeline([
            ('impute', SimpleImputer(strategy='median')),
            ('scale', StandardScaler()),
        ]), NUMERIC),
    ])

def candidates():
    # Predeclared candidates: no search on the test set and no full-data fitting.
    return {
        'majority': DummyClassifier(strategy='most_frequent'),
        'logistic_regression': LogisticRegression(C=1.0, max_iter=3000, random_state=SEED),
        'random_forest': RandomForestClassifier(n_estimators=300, min_samples_leaf=2,
                                               random_state=SEED, n_jobs=1),
    }

def pipeline(classifier):
    return Pipeline([('preprocess', preprocessing()), ('classifier', classifier)])
