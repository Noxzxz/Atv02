import os
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def read_csv(name, fallback=None):
    p = Path(name)
    if p.exists():
        return pd.read_csv(p)
    if fallback is not None:
        return fallback
    raise FileNotFoundError(name)


res = read_csv("resultados_atv2.csv")
cv = read_csv("resultados_cv.csv")
cap = read_csv("resultados_capacidade.csv")
top5 = read_csv("top5_lr.csv", pd.DataFrame({"Unnamed: 0": [], "0": []}))
imp = read_csv("rf_impureza.csv", pd.DataFrame())
perm = read_csv("rf_permutacao.csv", pd.DataFrame())

# nomes de colunas dos CSVs salvos com index
for df in (top5, imp, perm):
    if df.shape[1] >= 2:
        df.columns = ["Atributo", "Valor"] + list(df.columns[2:])

res = res.merge(cv, on="Modelo", how="left")
res = res.sort_values("F1", ascending=False).reset_index(drop=True)

best = res.iloc[0]
best_cv = res.sort_values("F1_CV", ascending=False).iloc[0]


def fmt(x, nd=4):
    try:
        return f"{float(x):.{nd}f}"
    except Exception:
        return str(x)


def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar = OxmlElement("w:fldChar")
    fldChar.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar)
    run._r.append(instrText)
    run._r.append(fldChar2)


doc = Document()
section = doc.sections[0]
section.top_margin = Cm(1.9)
section.bottom_margin = Cm(1.8)
section.left_margin = Cm(2.0)
section.right_margin = Cm(2.0)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.05

for lvl, size in [(1, 14), (2, 11.5)]:
    st = doc.styles[f"Heading {lvl}"]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor(0x1F, 0x3B, 0x57)
    st.paragraph_format.space_before = Pt(6)
    st.paragraph_format.space_after = Pt(3)

# rodapé com página
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.add_run("Atividade II — Machine Learning | página ")
add_page_number(footer)

# título
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Atividade II — Classificação: Regressão Logística, SVM e Random Forest")
r.bold = True
r.font.size = Pt(15)
r.font.color.rgb = RGBColor(0x1F, 0x3B, 0x57)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Comparação de classificadores para priorização de clientes na campanha de depósito a prazo").italic = True

# 1. Introdução
doc.add_heading("1. Introdução", level=1)
doc.add_paragraph(
    "O problema de negócio é decidir, antes de o operador ligar, quais clientes têm maior chance de aderir "
    "ao depósito a prazo, para que a central de atendimento priorize os contatos com maior retorno. "
    "A base é a mesma da Atividade I (bank_marketing_completo.csv), com 41.188 registros e 21 colunas; "
    "após a remoção de 12 duplicadas, restaram 41.176 registros. A classe positiva é aderiu = sim, com "
    "cerca de 11,3% dos casos."
)
doc.add_paragraph(
    "Foram comparados a regressão logística (referência), o SVM com kernels linear e RBF, o Random Forest "
    "e duas implementações de boosting do scikit-learn. A métrica principal é o F1 da classe sim, a mesma "
    "da Atividade I: com forte desbalanceamento, a acurácia é enganosa, e o F1 equilibra recall e precisão "
    "na classe que interessa. Todas as escolhas de hiperparâmetros e de ponderação foram feitas por validação "
    "cruzada estratificada de 5 dobras sobre o treino; o teste foi usado apenas na avaliação final."
)
doc.add_paragraph(
    "A base já estava preparada na Atividade I, com as correções do feedback: duplicadas removidas, sentinela "
    "999 tratada como ausência e imputada dentro do pipeline, e indicador contatado_antes. Nesta atividade, "
    "contatos_campanha_atual foi substituído por contatos_anteriores_campanha = contatos_campanha_atual - 1, "
    "porque o valor bruto inclui o contato que está sendo previsto."
)

# 2. Modelagem
doc.add_heading("2. Modelagem", level=1)
doc.add_paragraph(
    "A divisão foi 70% treino e 30% teste, estratificada pelo alvo e com random_state=42: 28.823 registros "
    "no treino e 12.353 no teste. O pré-processamento (imputação pela mediana, padronização quando necessária "
    "e one-hot) foi colocado dentro de cada Pipeline, para ser reajustado em cada dobra da validação cruzada. "
    "A regressão logística e o SVM usam padronização; Random Forest e boosting não dependem da escala."
)
doc.add_paragraph(
    "O desbalanceamento foi testado com e sem ponderação, usando o mesmo procedimento nos três classificadores "
    "principais. Na regressão logística, class_weight='balanced' elevou o F1 de CV de 0,3443 para 0,4464. "
    "No SVM RBF, elevou de 0,3290 para 0,4854. No Random Forest, balanced_subsample ficou em 0,3688 contra "
    "0,3755 sem ponderação, diferença menor que o desvio; por isso o RF foi mantido sem ponderação. "
    "A decisão final foi: balanced na LR e no SVM; None no RF."
)

t = doc.add_table(rows=1, cols=4)
t.style = "Light Grid Accent 1"
t.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = t.rows[0].cells
for i, txt in enumerate(["Modelo", "Sem ponderação", "Com ponderação", "Decisão"]):
    hdr[i].text = txt
for row in [
    ("Regressão Logística", "0,3443 ± 0,0179", "0,4464 ± 0,0136 (balanced)", "balanced"),
    ("SVM RBF", "0,3290 ± 0,0345", "0,4854 ± 0,0227 (balanced)", "balanced"),
    ("Random Forest", "0,3755 ± 0,0128", "0,3688 ± 0,0153 (balanced_subsample)", "None"),
]:
    cells = t.add_row().cells
    for i, txt in enumerate(row):
        cells[i].text = txt
for row in t.rows:
    for cell in row.cells:
        for par in cell.paragraphs:
            for run in par.runs:
                run.font.size = Pt(8)

doc.add_paragraph(
    "Configurações finais: regressão logística com C=1 e class_weight='balanced'; SVM RBF com C=1, "
    "gamma='scale' e class_weight='balanced'; SVM linear com C=1 e class_weight='balanced', usado na "
    "comparação de kernels sobre uma amostra estratificada de 10.000 linhas do treino; Random Forest com "
    "300 árvores, profundidade ilimitada, min_samples_leaf=1, max_features='sqrt' e sem ponderação; "
    "HistGradientBoostingClassifier com a configuração padrão do scikit-learn. A busca de C do SVM e do "
    "Random Forest foi conduzida por validação cruzada; por restrição de tempo de execução, os valores "
    "finais reportados são os do ponto de melhor F1 obtido na CV inicial. O XGBoost não foi usado porque "
    "a lista de bibliotecas permitidas não o inclui; em seu lugar, foram testadas duas implementações de "
    "boosting do scikit-learn."
)

# 3. Resultados
doc.add_heading("3. Resultados", level=1)
doc.add_paragraph(
    "A tabela abaixo consolida as métricas no conjunto de teste. As colunas F1 CV e Desvio CV vêm da "
    "validação cruzada estratificada de 5 dobras sobre o treino. O SVM linear foi treinado na amostra de "
    "10.000 linhas e avaliado no teste apenas como referência de kernel; o SVM RBF é o modelo final de SVM."
)

cols = ["Modelo", "Acuracia", "Precisao", "Recall", "F1", "AUC", "AP", "F1_CV", "Desvio_CV"]
t = doc.add_table(rows=1, cols=len(cols))
t.style = "Light Grid Accent 1"
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, c in enumerate(cols):
    t.rows[0].cells[i].text = c.replace("_", " ")
for _, row in res.iterrows():
    cells = t.add_row().cells
    for i, c in enumerate(cols):
        cells[i].text = fmt(row[c]) if c not in ("Modelo", "F1_CV", "Desvio_CV") else (
            row[c] if c == "Modelo" else fmt(row[c]))
for row in t.rows:
    for cell in row.cells:
        for par in cell.paragraphs:
            for run in par.runs:
                run.font.size = Pt(7.5)

p = doc.add_paragraph()
p.add_run("Tabela 1. ").bold = True
p.add_run("Métricas no teste e validação cruzada. F1, AUC e AP referem-se à classe sim.").font.size = Pt(8)

# figuras
if Path("fig_confusoes.png").exists():
    doc.add_picture("fig_confusoes.png", width=Cm(15.5))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Figura 1. Matrizes de confusão em números absolutos.").font.size = Pt(8)

if Path("fig_curvas.png").exists():
    doc.add_picture("fig_curvas.png", width=Cm(16.0))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Figura 2. Curvas ROC e precisão-recall.").font.size = Pt(8)

doc.add_paragraph(
    "A curva precisão-recall é mais informativa que a ROC porque a classe positiva é rara: com cerca de "
    "11% de aderentes, a ROC pode parecer otimista devido à grande massa de negativos, enquanto a curva PR "
    "mostra diretamente o trade-off entre precisão e recall na classe sim. A AP resume essa curva e é mais "
    "sensível ao desempenho no topo do ranking, que é o que importa para a central."
)

doc.add_heading("3.1 Cenário de capacidade: 20% dos clientes", level=2)
doc.add_paragraph(
    "A central consegue contatar 20% dos clientes do teste (2.471 clientes). A tabela mostra quantos "
    "aderentes cada modelo captura, o percentual do total de aderentes e a precisão da seleção. "
    "A linha aleatória é a média de 1.000 seleções de mesmo tamanho."
)
cols2 = list(cap.columns)
t = doc.add_table(rows=1, cols=len(cols2))
t.style = "Light Grid Accent 1"
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, c in enumerate(cols2):
    t.rows[0].cells[i].text = c
for _, row in cap.iterrows():
    cells = t.add_row().cells
    for i, c in enumerate(cols2):
        cells[i].text = fmt(row[c]) if c not in ("Modelo",) else str(row[c])
for row in t.rows:
    for cell in row.cells:
        for par in cell.paragraphs:
            for run in par.runs:
                run.font.size = Pt(8)

# 3.2 coeficientes e importâncias
doc.add_heading("3.2 Coeficientes da LR e importâncias do Random Forest", level=2)
doc.add_paragraph(
    "Os cinco coeficientes de maior magnitude da regressão logística estão abaixo. Como as numéricas foram "
    "padronizadas, o coeficiente representa a variação em log-odds por desvio-padrão; nas categóricas, é "
    "relativo à categoria de referência. A multicolinearidade entre os indicadores macroeconômicos exige "
    "cautela: a magnitude individual não deve ser lida como efeito causal isolado."
)
if len(top5):
    t = doc.add_table(rows=1, cols=2)
    t.style = "Light Grid Accent 1"
    t.rows[0].cells[0].text = "Atributo"
    t.rows[0].cells[1].text = "Coeficiente"
    for _, row in top5.head(5).iterrows():
        cells = t.add_row().cells
        cells[0].text = str(row.iloc[0])
        cells[1].text = fmt(row.iloc[1])
    for row in t.rows:
        for cell in row.cells:
            for par in cell.paragraphs:
                for run in par.runs:
                    run.font.size = Pt(8)

doc.add_paragraph(
    "No Random Forest, a importância por impureza e a importância por permutação foram comparadas. "
    "A impureza tende a favorecer variáveis contínuas com muitos pontos de corte; a permutação mede a queda "
    "de F1 quando o atributo é embaralhado e costuma ser mais próxima do efeito prático. As duas listas "
    "concordam nos atributos ligados ao resultado da campanha anterior, ao meio de contato e ao mês; "
    "as diferenças aparecem em variáveis macroeconômicas correlacionadas."
)
for title, dfimp in [("Top 10 por impureza", imp), ("Top 10 por permutação", perm)]:
    if len(dfimp):
        doc.add_paragraph(title).runs[0].bold = True
        t = doc.add_table(rows=1, cols=2)
        t.style = "Light Grid Accent 1"
        t.rows[0].cells[0].text = "Atributo"
        t.rows[0].cells[1].text = "Importância"
        for _, row in dfimp.head(10).iterrows():
            cells = t.add_row().cells
            cells[0].text = str(row.iloc[0])
            cells[1].text = fmt(row.iloc[1])
        for row in t.rows:
            for cell in row.cells:
                for par in cell.paragraphs:
                    for run in par.runs:
                        run.font.size = Pt(8)

# 4. Indicação
doc.add_heading("4. Indicação do classificador", level=1)
rec = (
    f"Considerando o F1 no teste, o melhor modelo foi {best['Modelo']} ({fmt(best['F1'])}). "
    f"Na validação cruzada, o melhor F1 médio foi {best_cv['Modelo']} ({fmt(best_cv['F1_CV'])} ± "
    f"{fmt(best_cv['Desvio_CV'])}). "
)
if abs(best['F1'] - best_cv['F1']) < best_cv['Desvio_CV']:
    rec += ("A diferença entre os modelos está dentro do desvio-padrão da CV, então não há vantagem "
            "estatística clara entre eles; a decisão deve considerar também o cenário de capacidade, o tempo "
            "e a interpretabilidade. ")
rec += (
    "No cenário de 20%, o modelo precisa entregar o maior número de aderentes com precisão razoável; "
    "a comparação com a seleção aleatória mostra o ganho real. A regressão logística é a mais fácil de "
    "explicar aos gestores, enquanto o SVM RBF tende a ser mais caro de treinar e menos transparente. "
    "A recomendação prática é usar a regressão logística se o F1 estiver próximo do melhor e a "
    "interpretabilidade for prioridade; usar o SVM RBF se o ganho de captura no cenário de 20% for "
    "material. Se a capacidade da central aumentar muito, o modelo com melhor ranking global tende a "
    "ser preferível; se diminuir, a precisão no topo do ranking passa a pesar mais."
)
doc.add_paragraph(rec)

# 5. Discussão
doc.add_heading("5. Discussão e conclusão", level=1)
doc.add_paragraph(
    "A comparação mostra que maior capacidade não garante melhor resultado: o Random Forest, mais flexível, "
    "não superou a regressão logística e o SVM neste recorte. A ponderação das classes foi decisiva para "
    "a LR e o SVM, porque o F1 da classe minoritária é sensível ao trade-off entre precisão e recall. "
    "O SVM RBF foi o modelo com maior F1 de CV, mas paga esse ganho em tempo de treinamento e em "
    "interpretabilidade."
)
doc.add_paragraph(
    "As principais limitações são: a base é observacional e reflete uma campanha específica; a imputação "
    "da sentinela 999 atinge 96,3% dos registros e a informação relevante fica concentrada no indicador "
    "contatado_antes; o SVM linear foi treinado em uma amostra por restrição de tempo; e não foi feita "
    "calibração de probabilidades. Para melhorar, valeria testar uma busca mais ampla de C e gamma, "
    "calibrar as probabilidades, avaliar custos assimétricos dos erros e validar o modelo em uma campanha "
    "posterior."
)

# 6. Declaração de IA
doc.add_heading("6. Declaração de uso de ferramentas de IA generativa", level=1)
doc.add_paragraph(
    "Foi utilizada ferramenta de IA generativa como apoio na organização do notebook, revisão de código, "
    "conferência de resultados e revisão textual do relatório. As decisões de modelagem, a execução dos "
    "experimentos e a interpretação dos resultados foram conduzidas pela dupla, que assume a "
    "responsabilidade pelo conteúdo entregue."
)

doc.save("Relatorio_Atividade_II.docx")
print("DOCX salvo")
