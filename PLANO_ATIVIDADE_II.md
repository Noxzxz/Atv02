# Atividade II — Revisão e Plano de Execução

**Data:** 04/12/2026  
**Contexto:** `Atividade II (1).pdf`, `Atividade1Selmine.ipynb`, `Atividade2Selmine.ipynb` e `bank_marketing_completo.csv`.  
**Escopo desta sessão:** somente revisão e planejamento. Nenhum modelo foi treinado e o notebook da Atividade II não foi alterado.

---

## 1. Resumo executivo

A Atividade I já está em boa forma e o notebook atual corrige quase todos os pontos do feedback do professor. O que ainda merece atenção é o tratamento de `contatos_campanha_atual`, que continua no cenário principal mesmo incluindo o contato que está sendo previsto.

O notebook da Atividade II está bem encaminhado até a seção 5: base limpa, split estratificado, pipeline de pré-processamento e validação cruzada já estão definidos. Falta toda a seção 6, que é justamente a parte avaliada: modelos, buscas de hiperparâmetros, métricas, curvas, cenário de 20%, comparação de importâncias e recomendação.

O maior risco não é técnico, é de método: usar o conjunto de teste em qualquer escolha (mesmo para "só ver se melhora") zera o item correspondente. O plano abaixo separa claramente treino, validação e teste e deixa o teste bloqueado até o fim.

---

## 2. Revisão da Atividade I

### 2.1 O que o professor destacou positivamente

- F1 da classe `sim` como critério principal, usado de forma coerente para escolher k, C e a variante do Naive Bayes.
- Identificação do vazamento de `duracao_ligacao_seg` e explicação da consequência prática.
- Reconhecimento da colinearidade entre os indicadores macroeconômicos e cautela na interpretação dos coeficientes.
- Matrizes de confusão em números absolutos e análise do custo de cada tipo de erro.

### 2.2 Situação atual frente aos pontos de atenção

| Crítica do professor | Situação no notebook atual | Evidência |
|---|---|---|
| 999 identificado, mas não tratado; frequência errada (82%) | **Corrigido.** `contatado_antes` foi criado, o 999 virou ausente e a imputação pela mediana entrou no pipeline. A frequência foi corrigida para 96,3%. | Células 6, 7 e 15 |
| 12 linhas duplicadas não mencionadas | **Corrigido.** As duplicadas são contadas, removidas e justificadas (41.188 → 41.176). | Células 6, 7 e 15 |
| Justificativa do Naive Bayes superficial | **Corrigido.** A escolha parte do tipo dos atributos: 53 das 63 colunas são 0/1; discute GaussianNB, BernoulliNB e a limitação de cada um; reconhece que o ideal seria um NB misto. | Célula 24 |
| Valores testados não informados | **Corrigido.** k ∈ {1, 3, 5, 7, 9, 11, 15, 25, 35, 51, 75} e C ∈ {0,001; 0,01; 0,1; 1; 10; 100; 1000}, com F1 médio de CV para cada valor. | Células 21 e 22 |
| Cenário principal: discutir `contatos_campanha_atual` | **Parcialmente corrigido.** Há teste de sensibilidade e discussão sobre causalidade reversa, mas o atributo continua no cenário principal como está. | Célula 33 |

### 2.3 Pontos residuais da Atividade I

1. **`contatos_campanha_atual` ainda é conceitualmente problemático.** O valor inclui o contato que está sendo previsto. Para decidir *antes* da próxima ligação, o banco conhece os contatos anteriores, não o atual. O teste de sensibilidade mostra impacto pequeno no F1, mas isso não elimina o problema conceitual. Na Atividade II, o ideal é usar `contatos_campanha_atual - 1` (contatos anteriores) ou excluir o atributo no cenário principal, documentando a decisão.
2. **A validação cruzada da Atividade I foi feita sobre bases já pré-processadas.** O scaler e o one-hot foram ajustados no treino inteiro antes da CV, então cada dobra de validação "viu" estatísticas do treino. O efeito é pequeno, mas a Atividade II corrige isso ao colocar o pré-processamento dentro do pipeline. Não reaproveite os números de CV da Atividade I como se fossem comparáveis aos da Atividade II.
3. **Coeficientes e multicolinearidade.** Os cinco maiores coeficientes da Atividade I são dominados por variáveis macroeconômicas e mês. Como os indicadores macro são altamente correlacionados, a magnitude individual não deve ser lida como efeito causal isolado. A Atividade II deve repetir essa cautela ao comparar LR e Random Forest.
4. **A Atividade I não precisa ser refeita.** O enunciado da Atividade II pede apenas a base preparada com as correções. O foco agora é a modelagem comparativa.

**Baseline da Atividade I (cenário principal, sem ponderação):** LR F1 0,3225; k-NN 0,3649; Naive Bayes 0,4287. A Atividade II não usa k-NN nem Naive Bayes; a LR serve de referência, mas será retreinada com pipeline e eventual `class_weight`, então o número não precisa bater.

---

## 3. Revisão do notebook da Atividade II

### 3.1 O que já está pronto

| Seção | Situação | Observação |
|---|---|---|
| 1. Importações | Parcial | Faltam modelos, métricas, busca de hiperparâmetros e `time` já está importado. |
| 2. Base preparada | Pronta, com uma decisão pendente | Duplicadas removidas, 999 tratado, alvo binário, duração excluída. `contatos_campanha_atual` mantido. |
| 3. Divisão treino/teste | Pronta | 70/30, estratificada, `random_state=42`; 28.823 / 12.353. |
| 4. Pré-processamento | Pronta | `ColumnTransformer` com imputação, escala opcional e one-hot, dentro de função para montar pipeline. |
| 5. CV e métrica | Pronta | `StratifiedKFold(5, shuffle=True, random_state=42)`, métrica `f1`. |
| 6. Modelagem | **Vazia** | É o núcleo da atividade. |

### 3.2 O que falta

- Decisão documentada sobre desbalanceamento (`class_weight` ou equivalente).
- Decisão documentada sobre escalonamento por modelo.
- Regressão logística: busca de C, modelo final, cinco coeficientes de maior magnitude.
- SVM linear e RBF: busca de C e gamma, amostra documentada, modelo final, vetores de suporte.
- Random Forest: busca de `n_estimators`, profundidade/folha e `max_features`; importâncias por impureza e permutação.
- Boosting e XGBoosting.
- Métricas de teste: acurácia, precisão, recall e F1 por classe; matrizes de confusão.
- ROC/AUC e precisão-recall/AP dos modelos no mesmo gráfico.
- CV final com média e desvio-padrão da métrica principal.
- Tempo de treinamento de cada modelo final.
- Tabela comparativa consolidada.
- Cenário de capacidade de 20% e comparação com seleção aleatória.
- Indicação do classificador e critérios de decisão.
- Relatório de até 8 páginas.

### 3.3 Riscos técnicos e metodológicos

1. **Vazamento do teste.** Nenhuma escolha de hiperparâmetro, threshold ou modelo pode usar `X_test`/`y_test`. O teste só entra depois que todos os modelos finais estiverem congelados.
2. **`contatos_campanha_atual`.** Como está, o atributo inclui o contato atual. É o ponto mais vulnerável a uma nova crítica do professor.
3. **Custo do SVM.** A busca em grade com RBF sobre 28.823 linhas pode levar dezenas de minutos. Usar amostra estratificada de até 10.000 linhas do treino para a busca e treinar o modelo final no treino completo, como o enunciado permite.
4. **Paralelismo aninhado.** `GridSearchCV(n_jobs=-1)` com Random Forest também em `n_jobs=-1` pode superlotar a máquina. Escolher um dos dois para paralelizar.
5. **XGBoost versus lista de bibliotecas.** O enunciado pede XGBoosting, mas a lista de bibliotecas permitidas não inclui `xgboost`. Decidir e documentar: usar XGBoost e registrar a exceção, ou usar `HistGradientBoostingClassifier` como boosting e explicar a ausência do XGBoost.
6. **Imputação de 96,3% dos dias.** A mediana cria um valor único para quase toda a base. O indicador `contatado_antes` é quem carrega a informação; a coluna de dias deve ser interpretada com cautela.
7. **Comparação de coeficientes e importâncias.** Coeficientes de LR são log-odds por unidade padronizada; importâncias de RF são impureza/queda de desempenho. Não são diretamente comparáveis em escala, apenas em ranking e sinal.
8. **Tempo total.** Estimar 40–60 minutos para a execução completa, dependendo da máquina e das grades. Rodar em background e salvar os resultados.

---

## 4. Decisões que precisam ser tomadas antes de codar

### D1. `contatos_campanha_atual` (decisão mais importante)

**Recomendação:** criar `contatos_anteriores_campanha = contatos_campanha_atual - 1` e usá-lo no cenário principal. A versão bruta fica apenas como análise de sensibilidade.

**Por quê:** o problema é decidir quem ligar *antes* da ligação. O valor bruto conta o contato atual, que ainda não aconteceu no momento da decisão. Subtrair 1 alinha o atributo ao cenário e responde diretamente ao feedback do professor. Se preferir manter fidelidade absoluta à Atividade I, a alternativa é manter o valor bruto e apresentar a sensibilidade com `-1`, mas isso deixa a crítica conceitual em aberto.

**Impacto:** muda a base preparada e o número de colunas numéricas (continua 10, mas com outra variável). O restante do pipeline não muda.

### D2. Desbalanceamento

**Recomendação:** testar `class_weight=None` contra `class_weight='balanced'` para LR, SVM e RF, com CV de 5 dobras e F1. Escolher com base no F1 médio e no desvio. Para XGBoost, se a decisão for tratar, usar `scale_pos_weight = neg/pos`.

**Por quê:** o enunciado exige uma decisão explícita, e "balanced" nem sempre melhora F1 — pode aumentar recall e derrubar precisão. Uma comparação pequena e documentada é mais defensável do que assumir.

**Como reportar:** tabela com F1 médio ± desvio para cada modelo, com e sem ponderação; explicar a escolha.

### D3. Escalonamento

**Recomendação:** padronizar numéricas para LR e SVM; não padronizar para Random Forest, Boosting e XGBoost. One-hot em todos.

**Por quê:** LR e SVM dependem de distância/regularização na escala; árvores não. A imputação continua em todos os pipelines. Tudo dentro do `Pipeline`, ajustado apenas no treino de cada dobra.

### D4. XGBoost e lista de bibliotecas

**Recomendação:** usar `xgboost.XGBClassifier` porque o enunciado pede XGBoosting explicitamente, e registrar no notebook/relatório que essa biblioteca foi usada como exceção necessária. Se a dupla preferir cumprir a lista ao pé da letra, usar `HistGradientBoostingClassifier` como "Boosting" e explicar que o XGBoost foi substituído por uma implementação de boosting do scikit-learn.

**Por quê:** é melhor atender ao pedido explícito e documentar do que omitir o XGBoost. A decisão precisa aparecer no relatório.

### D5. Threshold de classificação

**Recomendação:** manter o threshold padrão (0,5) para as métricas de classificação. O cenário de capacidade usa o ranking das pontuações, não o threshold. Se o F1 ficar muito baixo, testar thresholds apenas na CV do treino, nunca no teste, e documentar como escolha adicional.

**Por quê:** o enunciado não pede otimização de threshold; adicionar isso aumenta a complexidade e o risco de overfitting. O foco deve ser F1 com o modelo bem ajustado.

### D6. Amplitude das grades

**Recomendação inicial:**

| Modelo | Grade |
|---|---|
| Regressão logística | `C` ∈ {0,001; 0,01; 0,1; 1; 10; 100; 1000} |
| SVM linear | `C` ∈ {0,01; 0,1; 1; 10} |
| SVM RBF | `C` ∈ {0,1; 1; 10; 100} × `gamma` ∈ {`scale`, 0,01; 0,1; 1} |
| Random Forest | `n_estimators` ∈ {300, 600} × `max_depth` ∈ {`None`, 15} × `min_samples_leaf` ∈ {1, 5} × `max_features` ∈ {`sqrt`, 0,3} |
| Boosting (sklearn) | `learning_rate` ∈ {0,05; 0,1} × `max_iter` ∈ {200, 400} × `max_leaf_nodes` ∈ {15, 31} |
| XGBoost | `n_estimators` ∈ {200, 400} × `max_depth` ∈ {3, 6} × `learning_rate` ∈ {0,05; 0,1} × `subsample` ∈ {0,8; 1,0} |

As grades podem ser reduzidas se o tempo estourar, mas os valores efetivamente testados devem ser impressos no notebook e citados no relatório.

### D7. Amostra para a busca do SVM

**Recomendação:** amostra estratificada de 10.000 linhas do treino, `random_state=42`, documentada. Modelo final treinado no treino completo. Para a CV final do SVM, usar o treino completo; se o tempo inviabilizar, documentar a amostra e justificar.

### D8. Seleção aleatória de 20%

**Recomendação:** calcular o esperado teórico (20% dos aderentes e ~11,27% de precisão) e simular 1.000 seleções aleatórias com `random_state=42`, reportando média e intervalo de 95%. Isso mostra que a comparação não depende de uma única sorte.

---

## 5. Plano de execução

### Task 0 — Preservar o estado atual

**Arquivo:** `Atividade2Selmine.ipynb`

- [ ] Fazer uma cópia de segurança do notebook atual (`Atividade2Selmine_backup.ipynb`) antes de editar.
- [ ] Confirmar que a cópia executa do início ao fim até a seção 5, sem erro.
- [ ] Registrar a versão do scikit-learn, pandas, numpy e xgboost no notebook.

**Verificação:** a cópia abre e reproduz as saídas atuais (41.176 linhas, 63 colunas após pré-processamento, 28.823/12.353).

---

### Task 1 — Fechar a base e a decisão sobre `contatos_campanha_atual`

**Arquivo:** `Atividade2Selmine.ipynb`, seção 2.

- [ ] Decidir entre manter `contatos_campanha_atual` ou criar `contatos_anteriores_campanha = contatos_campanha_atual - 1`.
- [ ] Se criar a versão anterior, remover a coluna bruta do `X` e atualizar `num_cols`.
- [ ] Atualizar o markdown da seção 2 explicando a decisão e a ligação com o feedback.
- [ ] Rodar a célula e conferir o formato: se transformar, `X` continua com 20 colunas (10 numéricas + 10 categóricas); se excluir, fica com 19 (9 numéricas + 10 categóricas).
- [ ] Imprimir a distribuição de `contatos_anteriores_campanha` para documentar.

**Verificação:** `X.shape == (41176, 20)`, proporção de `sim` = 0,1127, sem valores ausentes inesperados.

---

### Task 2 — Definir os pré-processadores e a política de desbalanceamento

**Arquivo:** `Atividade2Selmine.ipynb`, seções 4 e 5.

- [ ] Manter `construir_preprocessador(escalonar=True/False)`.
- [ ] Criar `pipeline_lr = Pipeline([('prep', construir_preprocessador(True)), ('model', LogisticRegression(...))])`.
- [ ] Criar `pipeline_svm_linear` e `pipeline_svm_rbf` com `SVC(kernel='linear'/'rbf', probability=False, cache_size=2000)`.
- [ ] Criar `pipeline_rf` com `RandomForestClassifier(random_state=42)`.
- [ ] Criar `pipeline_boosting` com `HistGradientBoostingClassifier(random_state=42)` ou `GradientBoostingClassifier`.
- [ ] Criar `pipeline_xgb` com `XGBClassifier(random_state=42, eval_metric='logloss', tree_method='hist')`.
- [ ] Rodar um pré-experimento de `class_weight` (`None` vs `'balanced'`) para LR, SVM e RF, com CV=5 e F1. Para o SVM, usar a amostra de 10.000 linhas; para LR e RF, o treino completo.
- [ ] Registrar a tabela de F1 médio ± desvio e escolher a política final.
- [ ] Aplicar a política escolhida de forma consistente aos três classificadores principais.

**Verificação:** cada pipeline tem `prep` e `model`; a CV roda sem erro; a tabela de desbalanceamento está impressa.

---

### Task 3 — Regressão logística

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Rodar `GridSearchCV` com `C` da tabela D6, `cv=cv`, `scoring='f1'`, `n_jobs=-1`.
- [ ] Imprimir `best_params_`, `best_score_` e a tabela `cv_results_` (C × F1 médio).
- [ ] Treinar o modelo final no treino completo com o melhor C.
- [ ] Extrair os cinco coeficientes de maior magnitude com os nomes das features.
- [ ] Interpretar sinal e magnitude, com cautela sobre multicolinearidade e one-hot.
- [ ] Medir o tempo de treinamento do pipeline final.

**Verificação:** C escolhido, lista dos cinco coeficientes e tempo impressos; nenhum uso de `X_test` nesta etapa.

---

### Task 4 — SVM linear e RBF

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Criar amostra estratificada de 10.000 linhas do treino (`random_state=42`).
- [ ] Rodar `GridSearchCV` para o kernel linear na amostra.
- [ ] Rodar `GridSearchCV` para o kernel RBF na amostra.
- [ ] Comparar o melhor F1 de CV dos dois kernels e escolher o final.
- [ ] Treinar o SVM escolhido no treino completo.
- [ ] Informar `n_support_`, total de vetores de suporte e percentual do treino.
- [ ] Comentar o que o número indica (muitos vetores = fronteira complexa/dados próximos da margem).
- [ ] Medir o tempo de treinamento do modelo final.
- [ ] Guardar `decision_function` para as curvas.

**Verificação:** tabela com C, gamma e F1 de CV para cada kernel; número de vetores de suporte; modelo final treinado no treino completo.

---

### Task 5 — Random Forest

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Rodar `GridSearchCV` com a grade D6, `cv=cv`, `scoring='f1'`.
- [ ] Cuidar do paralelismo: `GridSearchCV(n_jobs=-1)` com `RandomForestClassifier(n_jobs=1)` ou o contrário.
- [ ] Imprimir os melhores hiperparâmetros e a tabela de resultados.
- [ ] Treinar o modelo final no treino completo.
- [ ] Extrair `feature_importances_` e agregar as colunas one-hot por atributo original.
- [ ] Calcular `permutation_importance` sobre o `X_test` bruto, com `n_repeats=10`, `random_state=42`, `scoring='f1'`, somente depois de congelar o modelo. Tratar o resultado como descritivo, sem influenciar escolha; se quiser rigor máximo, usar uma divisão interna do treino.
- [ ] Comparar as duas importâncias e identificar as diferenças.
- [ ] Medir o tempo de treinamento.

**Verificação:** top atributos por impureza e por permutação; gráfico ou tabela comparativa; tempo.

---

### Task 6 — Boosting e XGBoosting

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Rodar a busca de hiperparâmetros do Boosting (sklearn) com a grade D6.
- [ ] Rodar a busca do XGBoost com a grade D6.
- [ ] Treinar os modelos finais no treino completo.
- [ ] Medir tempos.
- [ ] Incluir os dois na tabela comparativa como modelos extras, sem tirar o foco dos três principais.

**Verificação:** resultados de Boosting e XGBoost impressos; decisão sobre a biblioteca documentada.

---

### Task 7 — Avaliação no conjunto de teste

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] **Congelar** todos os modelos finais antes de tocar no teste.
- [ ] Para cada modelo, gerar `y_pred` no teste.
- [ ] Calcular acurácia, precisão, recall e F1 por classe (`classification_report`).
- [ ] Gerar matriz de confusão em números absolutos.
- [ ] Organizar as matrizes dos modelos principais em uma figura (2×2 ou 2×3).
- [ ] Calcular AUC e AP.
- [ ] Medir o tempo de treinamento final (já coletado nas tasks anteriores).
- [ ] Montar a tabela consolidada.

**Verificação:** todas as métricas exigidas presentes; matrizes com números absolutos; nenhum ajuste após ver o teste.

---

### Task 8 — Curvas ROC e precisão-recall

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Para LR, RF, Boosting e XGBoost, usar `predict_proba[:, 1]`.
- [ ] Para SVM, usar `decision_function`.
- [ ] Plotar ROC de todos os modelos no mesmo gráfico, com AUC na legenda.
- [ ] Plotar precisão-recall de todos no mesmo gráfico, com AP na legenda.
- [ ] Escrever a justificativa: com ~11% de positivos, a curva PR é mais informativa porque foca na classe positiva e mostra a precisão em níveis de recall relevantes; a ROC pode parecer otimista devido à grande massa de negativos.

**Verificação:** duas figuras com todos os modelos; AUC e AP consistentes com a tabela.

---

### Task 9 — Validação cruzada final e tempos

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Para cada modelo final, rodar `cross_val_score` com `cv=cv`, `scoring='f1'`, no treino completo.
- [ ] Reportar média e desvio-padrão.
- [ ] Para o SVM, se o custo inviabilizar, documentar a amostra usada e justificar.
- [ ] Medir o tempo de `fit` do pipeline final no treino completo com `time.perf_counter()`.
- [ ] Distinguir tempo de treinamento de tempo de CV.

**Verificação:** tabela com F1 médio ± desvio e tempo para cada modelo.

---

### Task 10 — Cenário de capacidade de 20%

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Calcular `n_select = int(0.20 * len(y_test))` (documentar arredondamento).
- [ ] Para cada modelo, ordenar o teste pela pontuação decrescente.
- [ ] Selecionar os `n_select` primeiros.
- [ ] Contar quantos positivos foram selecionados.
- [ ] Calcular o percentual de captura: positivos selecionados / total de positivos no teste.
- [ ] Calcular a precisão da seleção: positivos selecionados / `n_select`.
- [ ] Comparar com a seleção aleatória: média e intervalo de 95% em 1.000 simulações com `random_state=42`.
- [ ] Discutir se o melhor F1 é também o que mais captura aderentes.

**Verificação:** tabela com modelo, positivos capturados, % de captura, precisão e comparação com aleatório.

---

### Task 11 — Coeficientes da LR versus importâncias da RF

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Listar os cinco coeficientes de maior magnitude da LR.
- [ ] Listar os atributos mais importantes da RF por impureza (agregados por atributo original).
- [ ] Listar os atributos mais importantes por permutação.
- [ ] Comparar: quais aparecem nos dois modelos, quais divergem e por quê.
- [ ] Citar a cautela com multicolinearidade e com a diferença de escala entre coeficientes e importâncias.

**Verificação:** tabela comparativa com atributo, coeficiente LR, importância por impureza e importância por permutação.

---

### Task 12 — Tabela consolidada e recomendação

**Arquivo:** `Atividade2Selmine.ipynb`, seção 6.

- [ ] Montar a tabela única com todos os modelos e métricas: acurácia, precisão, recall, F1, AUC, AP, F1 de CV (média ± desvio), tempo e, para SVM, vetores de suporte.
- [ ] Comparar as diferenças de F1 com o desvio-padrão da CV; se a diferença for menor que o desvio, dizer que não há vantagem clara.
- [ ] Avaliar o cenário de 20% (captura e precisão).
- [ ] Avaliar o tempo de treinamento.
- [ ] Avaliar a facilidade de explicação para os gestores.
- [ ] Recomendar um classificador com base nos quatro critérios.
- [ ] Indicar em que situação outro classificador seria preferível (por exemplo, capacidade de 10% ou 30%, ou exigência de interpretabilidade).

**Verificação:** recomendação explícita, com os quatro critérios e a condição de troca.

---

### Task 13 — Executar o notebook do início ao fim

**Arquivo:** `Atividade2Selmine.ipynb`

- [ ] Reiniciar o kernel.
- [ ] Executar todas as células em ordem.
- [ ] Conferir que a célula de importações funciona sem ajustes manuais.
- [ ] Conferir que todas as saídas estão visíveis.
- [ ] Conferir se há comentários breves antes de cada bloco relevante.
- [ ] Conferir se todas as bibliotecas usadas estão na lista permitida ou se a exceção do XGBoost está documentada.
- [ ] Conferir `random_state=42` em todas as operações aleatórias.
- [ ] Conferir que não há uso de `X_test`/`y_test` em nenhuma busca ou escolha.
- [ ] Salvar o notebook executado.

**Verificação:** notebook executa sem erro do início ao fim; nenhuma célula pendente; saídas reproduzem as tabelas do relatório.

---

### Task 14 — Relatório

**Arquivo:** `Relatorio_Atividade_II.docx` ou `.pdf`

- [ ] Seguir a estrutura obrigatória da seção 4.1 do PDF.
- [ ] Respeitar o limite de 8 páginas.
- [ ] Incluir a tabela consolidada, as matrizes, as curvas ROC/PR, o cenário de 20% e a comparação LR × RF.
- [ ] Descrever os valores testados, o tamanho da amostra do SVM e a divisão dos dados.
- [ ] Incluir a declaração de uso de IA generativa.
- [ ] Revisar a norma culta e a clareza.
- [ ] Conferir que cada número do relatório aparece no notebook.

**Verificação:** relatório com no máximo 8 páginas; todos os itens da rubrica cobertos; números conferem com o notebook.

---

## 6. Estrutura sugerida do relatório (8 páginas)

| Seção | Conteúdo | Páginas |
|---|---|---|
| 1. Introdução | Problema de negócio, base, objetivo, métrica principal e por que F1. | 0,75 |
| 2. Modelagem | Desbalanceamento, escalonamento, configuração de cada modelo, grades testadas, amostra do SVM, divisão treino/teste. | 1,75 |
| 3. Resultados | Tabela consolidada, matrizes de confusão, ROC, PR, cenário de 20%, coeficientes × importâncias. | 3,0 |
| 4. Indicação | Recomendação, quatro critérios, diferença dentro do desvio, situação de troca. | 0,75 |
| 5. Discussão e conclusão | Aprendizados, limitações, melhorias futuras. | 1,0 |
| 6. Declaração de IA | Ferramentas usadas, etapas e forma de uso. | 0,25 |
| **Total** | | **7,5** |

**Nota de formatação:** a tabela consolidada pode ficar larga; usar abreviações e nota de rodapé ou orientação paisagem, sem ultrapassar 8 páginas.

**O que não colocar no relatório:** análise exploratória longa (já está na Atividade I), código, grades completas em apêndice, gráficos que não sustentam a análise.

---

## 7. Rastreabilidade da rubrica

| Item da rubrica | Onde será atendido |
|---|---|
| 1. Regressão logística (1,5) | Tasks 2, 3, 7, 9, 11 |
| 2. SVM (2,0) | Tasks 2, 4, 7, 9 |
| 3. Random Forest (2,0) | Tasks 2, 5, 7, 9, 11 |
| 4. Comparação dos classificadores (2,0) | Tasks 7, 8, 9, 10, 12 |
| 5. Indicação do classificador (1,5) | Task 12 |
| 6. Qualidade do relatório (1,0) | Task 14 |
| Notebook executado e reprodutível | Task 13 |

---

## 8. Checklist final de entrega

- [ ] Notebook executado do início ao fim, com saídas visíveis.
- [ ] Notebook no GitHub.
- [ ] Relatório em `.docx` ou `.pdf`, até 8 páginas.
- [ ] Relatório no Canvas.
- [ ] Números do relatório conferem com o notebook.
- [ ] Nenhuma escolha feita com o conjunto de teste.
- [ ] `random_state=42` em todas as operações aleatórias.
- [ ] Declaração de uso de IA generativa.
- [ ] Decisão sobre `contatos_campanha_atual` documentada.
- [ ] Decisão sobre desbalanceamento documentada.
- [ ] Decisão sobre escalonamento documentada.
- [ ] Decisão sobre XGBoost/biblioteca documentada.
- [ ] Valores testados e tamanho da amostra do SVM no relatório.
- [ ] Matrizes em números absolutos.
- [ ] ROC e PR com justificativa.
- [ ] Cenário de 20% comparado com aleatório.
- [ ] Recomendação com os quatro critérios e condição de troca.

---

## 9. Decisões que dependem de você

1. **`contatos_campanha_atual`:** transformar em `contatos_campanha_atual - 1` (recomendado), manter como está com sensibilidade, ou excluir?
2. **XGBoost:** usar `xgboost` (atende ao enunciado, mas sai da lista de bibliotecas) ou usar `HistGradientBoostingClassifier` (cumpre a lista, mas não é XGBoost)?
3. **Relatório:** `.docx` ou `.pdf`?
4. **Tempo de execução:** a grade completa do SVM/RF é aceitável (40–60 min) ou prefere uma versão reduzida para rodar mais rápido?

Com essas quatro respostas, a execução pode começar sem retrabalho.
