"""Training, threshold selection and precision/recall evaluation."""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, precision_recall_curve
from sklearn.model_selection import train_test_split

from data import FEATURES, make_transactions


def metrics(actual, flagged):
    actual, flagged = np.asarray(actual).astype(bool), np.asarray(flagged).astype(bool)
    tp = int((actual & flagged).sum())
    fp = int((~actual & flagged).sum())
    fn = int((actual & ~flagged).sum())
    tn = int((~actual & ~flagged).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, precision=precision, recall=recall,
                f1=f1, accuracy=(tp + tn) / len(actual))


class FraudModel:
    def __init__(self):
        df = make_transactions()
        # 60% train, 20% validation (picks the threshold), 20% test (reports results)
        train, rest = train_test_split(df, test_size=0.4, stratify=df.is_fraud, random_state=1)
        valid, self.test = train_test_split(rest, test_size=0.5, stratify=rest.is_fraud, random_state=1)
        self.forest = RandomForestClassifier(
            n_estimators=200, min_samples_leaf=4,
            class_weight="balanced_subsample", random_state=1)
        self.forest.fit(train[FEATURES], train.is_fraud)

        precision, recall, cuts = precision_recall_curve(valid.is_fraud, self.score(valid))
        f1 = 2 * precision[:-1] * recall[:-1] / np.maximum(precision[:-1] + recall[:-1], 1e-9)
        self.threshold = round(float(cuts[f1.argmax()]), 2)
        self.pr_auc = average_precision_score(self.test.is_fraud, self.score(self.test))

    def score(self, df):
        return self.forest.predict_proba(df[FEATURES])[:, 1]


SIGNALS = {
    "amount": "unusually large or small amounts", "hour": "the time of day",
    "distance_km": "distance from the cardholder", "txns_24h": "bursts of activity within 24 hours",
    "merchant_risk": "riskier merchants", "is_online": "the online versus in-person mix"}


def band(value, choices):
    """Pick the text for the first limit the value falls under."""
    return next(text for limit, text in choices if value <= limit)


def analyse(df, flagged, m):
    """Rule-based report: 5 recall x 5 precision x 6 signal x 5 volume wordings (750 combinations)."""
    share = flagged.mean()
    volume = band(share, [(0, "nothing"), (.005, "a very small share"), (.02, "a small share"),
                          (.1, "a sizeable share"), (1, "a large share")])
    results = f"{int(flagged.sum())} of {len(df)} transactions ({share:.2%}) were flagged: {volume}."
    signal = None
    if flagged.any() and not flagged.all():
        gap = (df[flagged][FEATURES].mean() - df[~flagged][FEATURES].mean()) / df[FEATURES].std().replace(0, 1)
        signal = gap.abs().idxmax()
    discussion = (f"The biggest difference between flagged and cleared transactions is {SIGNALS[signal]}. "
                  "This is an association, not proof of cause." if signal else
                  "There is no flagged versus cleared group to compare at this threshold.")
    n = 10000
    prediction = f"If future data looks like this, expect about {share * n:.0f} flags per 10,000 transactions."
    if m and m["tp"] + m["fn"]:
        results += " " + band(m["recall"], [
            (.2, "Recall is very low: most fraud slips through."), (.5, "Recall is weak: at least half the fraud is missed."),
            (.75, "Recall is moderate: a meaningful amount is missed."), (.9, "Recall is strong: most fraud is caught."),
            (1, "Recall is excellent: nearly all fraud is caught.")])
        discussion += " " + (band(m["precision"], [
            (.2, "Precision is very low, so nearly every alert is a false alarm. Raise the threshold."),
            (.5, "Precision is weak and reviewers will see many false alarms."),
            (.75, "Precision is moderate; alerts need a manual check."),
            (.9, "Precision is strong and most alerts are worth reviewing."),
            (1, "Precision is excellent, with very few false alarms.")]) if flagged.any() else
            "Nothing was flagged, so lower the threshold.")
        rate = (m["tp"] + m["fn"]) / len(df)
        prediction += (f" About {rate * n:.0f} would be fraud, with roughly {rate * m['recall'] * n:.0f} caught "
                       f"and {m['fp'] / len(df) * n:.0f} false alarms.")
    else:
        results += " Precision and recall need an is_fraud column containing some fraud."
    return {"Results": results, "Discussion": discussion, "Predictions": prediction}
