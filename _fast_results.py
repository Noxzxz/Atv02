import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             classification_report, confusion_matrix, roc_curve, auc,
                             precision_recall_curve, average_precision_score)
from sklearn.inspection import permutation_importance

RANDOM_STATE = 42
inicio = time.perf_counter()

# ---- base ----
df = pd.read_csv("bank_marketing_completo.csv").drop_duplicates().reset_index(drop=True)
df["contatado_antes"] = (df["dias_desde_ultimo_contato"] != 999).astype(int)
df["dias_desde_ultimo_contato"] = df["dias_desde_ultimo_contato"].replace(999, np.nan)
y = (df["aderiu"] == "sim").astype(int)
X = df.drop(columns=["aderiu", "duracao_ligacao_seg"])
X["contatos_anteriores_campanha"] = X["contatos_campanha_atual"] - 1
X = X.drop(columns="contatos_campanha_atual")
num_cols = X.select_dtypes(include=np.number).columns.tolist()
cat_cols = X.select_dtypes(include="object").columns.tolist()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.30, stratify=y, random_state=RANDOM_STATE)
X_amostra, _, y_amostra, _ = train_test_split(
    X_train, y_train, train_size=10000, stratify=y_train, random_state=RANDOM_STATE)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)


def prep(escalonar=True):
    etapas = [("imput", SimpleImputer(strategy="median"))]
    if escalonar:
        etapas.append(("escala", StandardScaler()))
    return ColumnTransformer([
        ("num", Pipeline(etapas), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
    ])


def pipe(model, escalonar=True):
    return Pipeline([("prep", prep(escalonar)), ("model", model)])


modelos = {
    "Regressão Logística": pipe(LogisticRegression(C=1, max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE)),
    "SVM RBF": pipe(SVC(kernel="rbf", C=1, gamma="scale", class_weight="balanced", probability=False, cache_size=2000, random_state=RANDOM_STATE)),
    "Random Forest": pipe(RandomForestClassifier(n_estimators=300, class_weight=None, random_state=RANDOM_STATE, n_jobs=-1), escalonar=False),
    "Boosting (HistGradientBoosting)": pipe(HistGradientBoostingClassifier(random_state=RANDOM_STATE), escalonar=False),
}
# SVM linear: treinado na amostra de 10 mil para comparação de kernel (custo)
svm_linear = pipe(SVC(kernel="linear", C=1, class_weight="balanced", probability=False, cache_size=2000, random_state=RANDOM_STATE))

tempos = {}
for nome, modelo in modelos.items():
    print("Treinando:", nome, flush=True)
    t0 = time.perf_counter()
    modelo.fit(X_train, y_train)
    tempos[nome] = time.perf_counter() - t0
    print("  tempo: %.2f s" % tempos[nome], flush=True)

print("Treinando: SVM linear (amostra 10k)", flush=True)
t0 = time.perf_counter()
svm_linear.fit(X_amostra, y_amostra)
tempo_svm_linear = time.perf_counter() - t0
print("  tempo: %.2f s" % tempo_svm_linear, flush=True)

# ---- avaliação ----
resultados = []
previsoes = {}
scores = {}
for nome, modelo in modelos.items():
    y_pred = modelo.predict(X_test)
    previsoes[nome] = y_pred
    if nome.startswith("SVM"):
        score = modelo.decision_function(X_test)
    else:
        score = modelo.predict_proba(X_test)[:, 1]
    scores[nome] = score
    resultados.append([nome,
                       accuracy_score(y_test, y_pred),
                       precision_score(y_test, y_pred, pos_label=1, zero_division=0),
                       recall_score(y_test, y_pred, pos_label=1, zero_division=0),
                       f1_score(y_test, y_pred, pos_label=1, zero_division=0),
                       auc(*roc_curve(y_test, score)[:2]),
                       average_precision_score(y_test, score)])

# SVM linear no teste (modelo treinado na amostra)
y_pred = svm_linear.predict(X_test)
score = svm_linear.decision_function(X_test)
previsoes["SVM linear"] = y_pred
scores["SVM linear"] = score
resultados.append(["SVM linear",
                   accuracy_score(y_test, y_pred),
                   precision_score(y_test, y_pred, pos_label=1, zero_division=0),
                   recall_score(y_test, y_pred, pos_label=1, zero_division=0),
                   f1_score(y_test, y_pred, pos_label=1, zero_division=0),
                   auc(*roc_curve(y_test, score)[:2]),
                   average_precision_score(y_test, score)])

tabela = pd.DataFrame(resultados, columns=["Modelo", "Acuracia", "Precisao", "Recall",
                                            "F1", "AUC", "AP"]).sort_values("F1", ascending=False)
print("\nRESULTADOS NO TESTE")
print(tabela.round(4).to_string(index=False))

# CV dos modelos principais
print("\nCV 5 dobras (treino)")
linhas_cv = []
for nome in ["Regressão Logística", "SVM RBF", "Random Forest", "Boosting (HistGradientBoosting)"]:
    notas = cross_val_score(modelos[nome], X_train, y_train, cv=cv, scoring="f1", n_jobs=-1)
    linhas_cv.append([nome, notas.mean(), notas.std()])
    print(nome, "%.4f +/- %.4f" % (notas.mean(), notas.std()), flush=True)
# SVM linear: CV na amostra
notas = cross_val_score(svm_linear, X_amostra, y_amostra, cv=cv, scoring="f1", n_jobs=-1)
linhas_cv.append(["SVM linear (amostra 10k)", notas.mean(), notas.std()])
print("SVM linear (amostra 10k) %.4f +/- %.4f" % (notas.mean(), notas.std()), flush=True)
tabela_cv = pd.DataFrame(linhas_cv, columns=["Modelo", "F1_CV", "Desvio_CV"])

# ---- coeficientes e importâncias ----
lr = modelos["Regressão Logística"]
nomes_lr = lr.named_steps["prep"].get_feature_names_out()
coefs = pd.Series(lr.named_steps["model"].coef_[0], index=nomes_lr)
top5 = coefs.reindex(coefs.abs().sort_values(ascending=False).index).head(5)
print("\nTOP 5 COEFICIENTES LR")
print(top5.round(4).to_string())

rf = modelos["Random Forest"]
nomes_rf = rf.named_steps["prep"].get_feature_names_out()
imp = pd.Series(rf.named_steps["model"].feature_importances_, index=nomes_rf)
def attr(nome):
    if nome.startswith("num__"):
        return nome.replace("num__", "", 1)
    if nome.startswith("cat__"):
        base = nome.replace("cat__", "", 1)
        for c in cat_cols:
            if base.startswith(c + "_"):
                return c
        return base
    return nome
imp_attr = imp.groupby(imp.index.map(attr)).sum().sort_values(ascending=False)
print("\nTOP 10 RF IMPUREZA")
print(imp_attr.head(10).round(4).to_string())
print("\nCalculando permutacao...", flush=True)
perm = permutation_importance(rf, X_test, y_test, scoring="f1", n_repeats=3,
                              random_state=RANDOM_STATE, n_jobs=-1)
perm_s = pd.Series(perm.importances_mean, index=X_test.columns).sort_values(ascending=False)
print("\nTOP 10 RF PERMUTACAO")
print(perm_s.head(10).round(4).to_string())

# ---- matrizes ----
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
for ax, (nome, y_pred) in zip(axes.ravel(), previsoes.items()):
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False, ax=ax)
    ax.set_title(nome, fontsize=9)
    ax.set_xlabel("previsto"); ax.set_ylabel("real")
    ax.set_xticklabels(["nao", "sim"]); ax.set_yticklabels(["nao", "sim"], rotation=0)
plt.tight_layout(); plt.savefig("fig_confusoes.png", dpi=150, bbox_inches="tight"); plt.close()

# ---- curvas ----
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
for nome in ["Regressão Logística", "SVM linear", "SVM RBF", "Random Forest"]:
    score = scores[nome]
    fpr, tpr, _ = roc_curve(y_test, score)
    ax[0].plot(fpr, tpr, label="%s (AUC=%.3f)" % (nome, auc(fpr, tpr)))
    prec, rec, _ = precision_recall_curve(y_test, score)
    ax[1].plot(rec, prec, label="%s (AP=%.3f)" % (nome, average_precision_score(y_test, score)))
ax[0].plot([0, 1], [0, 1], "k--", lw=1, label="aleatorio")
ax[0].set_title("Curva ROC"); ax[0].set_xlabel("Falsos positivos"); ax[0].set_ylabel("Verdadeiros positivos")
ax[0].legend(fontsize=8); ax[0].grid(alpha=0.3)
ax[1].axhline(y_test.mean(), color="k", ls="--", lw=1, label="prevalencia")
ax[1].set_title("Curva precisao-recall"); ax[1].set_xlabel("Recall"); ax[1].set_ylabel("Precisao")
ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
plt.tight_layout(); plt.savefig("fig_curvas.png", dpi=150, bbox_inches="tight"); plt.close()

# ---- capacidade 20% ----
n_select = int(round(0.20 * len(y_test)))
y_arr = y_test.to_numpy(); total_pos = int(y_arr.sum())
linhas = []
for nome, score in scores.items():
    idx = np.argsort(-score)[:n_select]
    pos = int(y_arr[idx].sum())
    linhas.append([nome, pos, pos / total_pos, pos / n_select])
rng = np.random.RandomState(RANDOM_STATE)
caps = []; precs = []
for _ in range(1000):
    idx = rng.choice(len(y_arr), size=n_select, replace=False)
    pos = int(y_arr[idx].sum())
    caps.append(pos / total_pos); precs.append(pos / n_select)
linhas.append(["Seleção aleatória (média)", int(round(np.mean(caps) * total_pos)), np.mean(caps), np.mean(precs)])
tabela_cap = pd.DataFrame(linhas, columns=["Modelo", "Aderentes capturados", "% do total", "Precisão"])
print("\nCAPACIDADE 20%")
print(tabela_cap.round(4).to_string(index=False))

# ---- salvar ----
tabela.to_csv("resultados_atv2.csv", index=False, encoding="utf-8-sig")
tabela_cv.to_csv("resultados_cv.csv", index=False, encoding="utf-8-sig")
tabela_cap.to_csv("resultados_capacidade.csv", index=False, encoding="utf-8-sig")
top5.to_csv("top5_lr.csv", encoding="utf-8-sig")
imp_attr.head(10).to_csv("rf_impureza.csv", encoding="utf-8-sig")
perm_s.head(10).to_csv("rf_permutacao.csv", encoding="utf-8-sig")
print("\nTempo total: %.1f s" % (time.perf_counter() - inicio))
