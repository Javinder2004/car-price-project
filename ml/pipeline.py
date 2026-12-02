from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

from ml.config import CATEGORICAL_FEATURES, NUMERIC_FEATURES


def build_preprocessor():
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("numeric", numeric, NUMERIC_FEATURES),
        ("categorical", categorical, CATEGORICAL_FEATURES),
    ])


def build_models():
    return {
        "Linear Regression": LinearRegression(),
        "KNN Regression": KNeighborsRegressor(n_neighbors=5),
        "Decision Tree Regression": DecisionTreeRegressor(max_depth=5, random_state=42),
        "Support Vector Regression": SVR(kernel="rbf", C=10),
    }


def build_pipeline(estimator):
    return Pipeline([
        ("preprocessor", build_preprocessor()),
        ("model", estimator),
    ])
