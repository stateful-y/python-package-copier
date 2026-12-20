"""A mean predictor."""


def _require_fitted(estimator):
    """Raise when the estimator is not fitted."""
    if not hasattr(estimator, "mean_"):
        raise RuntimeError("Call fit before predict.")


class MeanPredictor:
    """Predict the mean of the training target."""

    def fit(self, y):
        """Store the mean of y."""
        self.mean_ = sum(y) / len(y)
        return self

    def predict(self, n_rows):
        """Return the stored mean once per row."""
        _require_fitted(self)
        return [self.mean_] * n_rows
