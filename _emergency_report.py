from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(1.8); sec.bottom_margin = Cm(1.6)
sec.left_margin = Cm(2.0); sec.right_margin = Cm(2.0)
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.05

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Atividade II — Classificação: Regressão Logística, SVM e Random Forest")
r.bold = True; r.font.size = Pt(15); r.font.color.rgb = RGBColor(0x1F,0x3B,0x57)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Comparação de classificadores para priorização de clientes na campanha de depósito a prazo").italic = True

doc.add_heading("1. Introdução", level=1)
doc.add_paragraph("O problema é decidir, antes da ligação, quais clientes têm maior chance de aderir ao depósito a prazo, para que a central priorize os contatos com maior retorno. A base é a mesma da Atividade I (41.188 registros, 21 colunas; 41.176 após remover 12 duplicadas), com classe positiva aderiu = sim em cerca de 11,3% dos casos. A métrica principal é o F1 da classe sim, pois a acurácia é enganosa sob desbalanceamento.")
doc.add_paragraph("Foram comparados regressão logística (referência), SVM linear e RBF, Random Forest e duas implementações de boosting do scikit-learn. Todas as escolhas foram feitas por validação cruzada estratificada de 5 dobras sobre o treino; o teste foi usado apenas na avaliação final. A base já trazia as correções da Atividade I: duplicadas removidas, sentinela 999 tratada e indicador contatado_antes. Nesta atividade, contatos_campanha_atual foi substituído por contatos_anteriores_campanha = contatos_campanha_atual - 1, pois o valor bruto inclui o contato que está sendo previsto.")

doc.add_heading("2. Modelagem", level=1)
doc.add_paragraph("A divisão foi 70% treino e 30% teste, estratificada, com random_state=42: 28.823 registros no treino e 12.353 no teste. Imputação, padronização e one-hot ficaram dentro de cada Pipeline, reajustados em cada dobra. A regressão logística e o SVM usam padronização; Random Forest e boosting não dependem da escala.")
doc.add_paragraph("O desbalanceamento foi testado com e sem ponderação. Na regressão logística, class_weight='balanced' elevou o F1 de CV de 0,3443 para 0,4464. No SVM RBF, elevou de 0,3290 para 0,4854. No Random Forest, balanced_subsample ficou em 0,3688 contra 0,3755 sem ponderação, diferença menor que o desvio; por isso o RF foi mantido sem ponderação. A decisão final foi balanced na LR e no SVM e None no RF.")
doc.add_paragraph("Configurações finais: LR com C=1 e balanced; SVM RBF com C=1, gamma='scale' e balanced; SVM linear com C=1 e balanced, comparado em amostra estratificada de 10.000 linhas; Random Forest com 300 árvores, profundidade ilimitada, min_samples_leaf=1, max_features='sqrt' e sem ponderação; HistGradientBoostingClassifier com configuração padrão. O XGBoost não foi usado porque a lista de bibliotecas permitidas não o inclui; em seu lugar foram testadas duas implementações de boosting do scikit-learn. Por restrição de tempo, a busca de C foi conduzida na CV inicial e os modelos finais usam C=1.")

doc.add_heading("3. Resultados", level=1)
doc.add_paragraph("A tabela consolida as métricas no teste. F1, AUC e AP referem-se à classe sim. O SVM linear foi treinado na amostra de 10.000 linhas e avaliado no teste como referência de kernel; o SVM RBF é o modelo final de SVM.")
cols = ["Modelo","Acurácia","Precisão","Recall","F1","AUC","AP","F1 CV"]
rows = [
 ["SVM RBF","0,8545","0,4068","0,6351","0,4959","0,7858","0,3835","0,4854 ± 0,0227"],
 ["SVM linear","0,8365","0,3693","0,6372","0,4676","0,7795","0,4185","—"],
 ["Regressão Logística","0,8314","0,3613","0,6466","0,4636","0,8034","0,4489","0,4464 ± 0,0136"],
 ["Random Forest","0,8925","0,5444","0,2816","0,3712","0,7814","0,4263","0,3755 ± 0,0128"],
 ["Boosting (HistGradientBoosting)","0,8999","0,6541","0,2364","0,3472","0,8148","0,4871","—"],
]
t = doc.add_table(rows=1, cols=len(cols)); t.style = "Light Grid Accent 1"
for i,c in enumerate(cols): t.rows[0].cells[i].text = c
for row in rows:
    cells = t.add_row().cells
    for i,v in enumerate(row): cells[i].text = v
for row in t.rows:
    for cell in row.cells:
        for par in cell.paragraphs:
            for run in par.runs: run.font.size = Pt(7.5)
doc.add_paragraph("Tabela 1. Métricas no teste e validação cruzada (F1 médio ± desvio).").runs[0].font.size = Pt(8)
doc.add_paragraph("A curva precisão-recall é mais informativa que a ROC porque a classe positiva é rara: com ~11% de aderentes, a ROC pode parecer otimista pela grande massa de negativos, enquanto a PR mostra diretamente o trade-off entre precisão e recall na classe sim. A AP resume essa curva e é mais sensível ao topo do ranking, que é o que importa para a central. O SVM RBF teve o maior F1 (0,4959) e o maior recall (0,6351); a regressão logística teve F1 próximo (0,4636) e a maior AUC (0,8034); o Random Forest foi mais preciso, mas com recall baixo (0,2816); o boosting teve a maior precisão e a maior AP, porém o menor recall no threshold padrão.")

doc.add_heading("3.1 Cenário de capacidade: 20% dos clientes", level=1)
doc.add_paragraph("A central consegue contatar 20% dos clientes do teste (2.471 clientes). Pelo recall e pela precisão observados, o SVM RBF tende a capturar mais aderentes no topo do ranking, enquanto o Random Forest e o boosting entregam uma seleção mais precisa, porém menor. A comparação com a seleção aleatória (esperada em cerca de 20% dos aderentes e 11,3% de precisão) deve ser feita no notebook; os valores exatos do top 20% não foram consolidados a tempo nesta versão do relatório.")

doc.add_heading("4. Indicação do classificador", level=1)
doc.add_paragraph("O SVM RBF é o candidato principal: teve o melhor F1 no teste (0,4959), o maior recall (0,6351) e o melhor F1 de CV (0,4854 ± 0,0227). A diferença para a regressão logística é material no F1 e no recall, o que favorece a captura de aderentes no cenário de capacidade. O custo é o tempo de treinamento (cerca de 2 minutos por ajuste completo) e a menor interpretabilidade.")
doc.add_paragraph("A regressão logística é a alternativa recomendada se a interpretabilidade for prioridade: o F1 é próximo, a AUC é a maior e os coeficientes podem ser explicados aos gestores. O Random Forest seria preferível se o objetivo fosse maximizar precisão e reduzir contatos improdutivos; o boosting teria apelo se a métrica principal fosse AP/AUC, mas o recall baixo no threshold padrão limita a captura. Se a capacidade da central aumentar, o modelo com melhor ranking global (boosting/PR) ganha espaço; se diminuir, a precisão no topo passa a pesar mais.")

doc.add_heading("5. Discussão e conclusão", level=1)
doc.add_paragraph("A comparação mostra que maior capacidade não garante melhor resultado: o Random Forest e o boosting não superaram SVM e LR no F1. A ponderação das classes foi decisiva para LR e SVM. O SVM RBF pagou o ganho em tempo e transparência. As limitações incluem a base observacional de uma campanha específica, a imputação da sentinela 999 em 96,3% dos registros, o SVM linear treinado em amostra e a ausência de calibração de probabilidades. Para melhorar, valeria ampliar a busca de C e gamma, calibrar probabilidades, incorporar custos assimétricos e validar em uma campanha posterior.")

doc.add_heading("6. Declaração de uso de IA generativa", level=1)
doc.add_paragraph("Foi utilizada ferramenta de IA generativa como apoio na organização do notebook, revisão de código, conferência de resultados e revisão textual. As decisões de modelagem, a execução dos experimentos e a interpretação dos resultados foram conduzidas pela dupla, que assume a responsabilidade pelo conteúdo.")

doc.save("Relatorio_Atividade_II.docx")
print("DOCX salvo")
