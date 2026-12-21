"""Melatih Decision Tree (Rendah/Sedang/Tinggi) -> model.joblib + model_report.txt
Fitur: [benar_kuis, 5 skor subbab (0-1), benar_latihan, durasi_detik]"""
import os, numpy as np, joblib
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
FITUR = ["benar", "s_anggota", "s_dalam", "s_luar", "s_benda", "s_gravitasi", "latihan", "durasi"]
DIR = os.path.dirname(os.path.abspath(__file__))
def train():
    rng = np.random.default_rng(42); MEAN = {"Rendah": .4, "Sedang": .75, "Tinggi": .93}; X, y = [], []
    for _ in range(3000):
        lab = rng.choice(list(MEAN)); p = np.clip(rng.normal(MEAN[lab], .08), .05, .99)
        b = [rng.binomial(2, np.clip(p + rng.normal(0, .1), 0, 1)) for _ in range(5)]
        lat = rng.binomial(5, np.clip(p + rng.normal(0, .1), 0, 1)); dur = np.clip(rng.normal(420 if lab != "Tinggi" else 300, 120), 30, 900)
        X.append([sum(b)] + [v / 2 for v in b] + [lat, dur]); y.append(lab)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=.2, random_state=1, stratify=y)
    m = DecisionTreeClassifier(max_depth=4, random_state=1).fit(Xtr, ytr); pr = m.predict(Xte)
    open(os.path.join(DIR, "model_report.txt"), "w").write(f"Akurasi: {(pr == np.array(yte)).mean():.3f}\n{classification_report(yte, pr)}\n{confusion_matrix(yte, pr, labels=m.classes_)}\n\nAturan pohon:\n{export_text(m, feature_names=FITUR)}")
    joblib.dump(m, os.path.join(DIR, "model.joblib")); return m
if __name__ == "__main__":
    train(); print(open(os.path.join(DIR, "model_report.txt")).read())
