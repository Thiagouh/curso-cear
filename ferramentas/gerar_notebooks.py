"""Gera os notebooks dos labs (dia 1: labs 01 a 03 · dia 2: labs 04 a 06), versão do aluno + gabarito.
Em células de código, ⟦solução⟧ vira ___ na versão do aluno e a solução no gabarito.
Células nota(...) trazem o que o aluno deveria perceber em cada saída e só aparecem no gabarito."""
import json, re, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'notebooks')
GAB_NOTE = '\n\n> **Gabarito.** Versão do professor, com todas as células resolvidas. Não compartilhe antes da atividade.'


def md(s): return ('md', s.strip('\n'))
def code(s): return ('code', s.strip('\n'))
def nota(s): return ('gab', s.strip('\n'))   # só aparece no gabarito
def quadro(s): return ('quadro', s.strip('\n'))   # conta para o professor fazer no quadro (só no gabarito)
def gabcode(s): return ('gabcode', s.strip('\n'))   # célula de código só no gabarito


def render(cells, gab):
    out = []
    for i, (kind, src) in enumerate(cells):
        if kind in ('gab', 'quadro', 'gabcode'):
            if not gab:
                continue
            if kind == 'gabcode':
                out.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': src})
                continue
            titulo = '**Gabarito · o que observar**' if kind == 'gab' else '**Gabarito · para o quadro**'
            corpo = '\n'.join('> ' + l if l else '>' for l in src.split('\n'))
            out.append({'cell_type': 'markdown', 'metadata': {}, 'source': '> ' + titulo + '\n>\n' + corpo})
            continue
        if kind == 'md':
            if i == 0 and gab:
                src += GAB_NOTE
            out.append({'cell_type': 'markdown', 'metadata': {}, 'source': src})
        else:
            s = re.sub(r'⟦(.*?)⟧', (lambda m: m.group(1)) if gab else '___', src, flags=re.S)
            out.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': s})
    return {'cells': out, 'metadata': {'colab': {'provenance': []}, 'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
            'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 5}


def save(name, cells):
    for gab in (False, True):
        fn = os.path.join(OUT, name + ('_gabarito' if gab else '') + '.ipynb')
        json.dump(render(cells, gab), open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('ok', fn)


# ------------------------------------------------------------------ dados compartilhados
GERAR = r'''def gerar_dados(n=400, seed=42):
    rng = np.random.default_rng(seed)
    horas = np.clip(rng.normal(6, 2.2, n), 0.5, 14).round(1)
    faltas = rng.poisson(3, n)
    turno = rng.choice(['manhã', 'tarde', 'noite'], n, p=[.45, .3, .25])
    monitoria = rng.choice(['sim', 'não'], n, p=[.35, .65])
    idade = rng.integers(17, 31, n)
    renda = np.round(rng.lognormal(8.2, 0.5, n), -1)          # R$ por mês, escala grande
    nota = (2.0 + 0.45 * horas - 0.25 * faltas + 0.6 * (monitoria == 'sim')
            - 0.4 * (turno == 'noite') + rng.normal(0, 0.9, n))
    nota = np.clip(nota, 0, 10).round(1)
    df = pd.DataFrame({'horas_estudo': horas, 'faltas': faltas, 'turno': turno,
                       'monitoria': monitoria, 'idade': idade, 'renda_familiar': renda,
                       'nota_final': nota})
    df['situacao'] = np.where(df['nota_final'] >= 6, 'aprovado', 'reprovado')

    # ---- problemas do mundo real ----
    sujo = rng.choice(n, 40, replace=False)
    df.loc[sujo[:14], 'turno'] = rng.choice(['Manhã', 'MANHÃ ', 'manha', 'Noite', ' tarde'], 14)
    df.loc[rng.choice(n, 20, replace=False), 'horas_estudo'] = np.nan
    df.loc[rng.choice(n, 15, replace=False), 'faltas'] = np.nan
    df.loc[rng.choice(n, 8, replace=False), 'nota_final'] = np.nan
    outl = rng.choice(n, 4, replace=False)
    df.loc[outl, 'horas_estudo'] = df.loc[outl, 'horas_estudo'].fillna(7) * 10   # vírgula esquecida
    df = pd.concat([df, df.sample(12, random_state=seed)], ignore_index=True)   # duplicados
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)'''

LIMPAR = r'''def limpar(df):
    """A mesma limpeza do Lab 01."""
    df = df.drop_duplicates().copy()
    df['turno'] = df['turno'].str.strip().str.lower().replace({'manha': 'manhã'})
    df.loc[df['horas_estudo'] > 24, 'horas_estudo'] = np.nan
    return df.dropna(subset=['nota_final']).reset_index(drop=True)'''


INSTALAR = md('''
### Bibliotecas
No **Google Colab** tudo já vem instalado: esta célula só confere. Em outro ambiente (Jupyter no seu PC), ela instala o que faltar.
'''), code('''
import importlib.util, subprocess, sys
pacotes = {'numpy': 'numpy', 'pandas': 'pandas', 'matplotlib': 'matplotlib', 'seaborn': 'seaborn', 'sklearn': 'scikit-learn'}
faltando = [pip for modulo, pip in pacotes.items() if importlib.util.find_spec(modulo) is None]
if faltando:
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-q', *faltando])
print('Bibliotecas prontas!' if not faltando else f'Instalado agora: {", ".join(faltando)}')
''')

# ================================================================== LAB 01
lab00 = [
md('''
# Lab 01 · Arrume a casa antes de modelar
**Machine Learning na Prática · Dia 1 · Módulo 01: Dados & Datasets**

Neste notebook você vai fazer o que todo projeto de ML faz **antes** de treinar qualquer modelo.
Aqui **não há modelo nem métricas**: o objetivo é deixar os dados prontos. O treino começa no Lab 02, já com estes dados limpos.

| Etapa | O que fazer |
|---|---|
| 1. Inspecionar | tipos, estatísticas, faltantes e categorias |
| 2. Limpar | duplicados, categorias, outliers, alvo faltante |
| 3. Olhar | histogramas, dispersão e correlação |
| 4. Separar | features × alvo, one-hot e treino/teste |

Procure as células marcadas com **`# TODO`** e substitua os `___` pelo código certo.
Rode as células em ordem (`Shift + Enter`).
'''),
md('''
### Cola rápida de pandas
| Para… | use |
|---|---|
| ler um CSV | `pd.read_csv('arquivo.csv')` |
| tipos e faltantes de cada coluna | `df.info()` |
| estatísticas das colunas numéricas | `df.describe()` |
| faltantes por coluna | `df.isna().sum()` |
| contar valores de uma coluna | `df['col'].value_counts()` |
| remover duplicados | `df.drop_duplicates()` |
| limpar texto | `df['col'].str.strip().str.lower()` |
| remover linhas com faltante numa coluna | `df.dropna(subset=['col'])` |
| mapa de correlação | `sns.heatmap(df.corr(numeric_only=True), annot=True)` |
'''),
*INSTALAR,
md('## 0 · Preparação'),
code('''
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
print('Tudo pronto!')
'''),
md('''
### O dataset: desempenho de estudantes
Os dados abaixo são **sintéticos** (gerados aqui mesmo, para não depender de download), mas imitam problemas reais:
alguém digitou errado, algumas linhas foram copiadas duas vezes, o turno foi escrito de jeitos diferentes…

Rode a célula para criar o arquivo `alunos.csv`. Você **não precisa** entender o código de geração.
'''),
code(GERAR + "\n\ngerar_dados().to_csv('alunos.csv', index=False)\nprint('alunos.csv criado!')"),
md('## 1 · Inspecionar'),
code('''
# TODO: leia o arquivo 'alunos.csv' com o pandas
df = ⟦pd.read_csv('alunos.csv')⟧
df.head()
'''),
nota('''
- Cada linha é um aluno; `nota_final` é o **alvo** e as outras colunas são candidatas a feature.
- `renda_familiar` está na casa dos milhares e `horas_estudo` na casa das unidades: escalas muito diferentes (isso volta na padronização).
- `situacao` parece só mais uma coluna, mas ela é **derivada da nota** (veja a seção 4.1).
'''),
code('''
# TODO: tipos de cada coluna e quantos valores não nulos ela tem
df.⟦info⟧()
'''),
nota('''
- **412 linhas × 8 colunas**, mas o gerador criou 400 alunos: as 12 a mais são duplicados (seção 2).
- O `Non-Null Count` já denuncia os faltantes: `horas_estudo` (393), `faltas` (395) e `nota_final` (404) têm menos de 412.
- `faltas` é contagem (inteiro), mas aparece como `float64`: no pandas, basta **um `NaN`** para a coluna inteira virar float.
- `turno`, `monitoria` e `situacao` são texto (`object` ou `str`, conforme a versão do pandas) e vão precisar virar números.
'''),
code('''
# TODO: estatísticas das colunas numéricas. Repare no máximo de horas_estudo!
df.⟦describe⟧()
'''),
nota('''
- **`horas_estudo`: máximo 70**, enquanto 75% dos alunos estudam até 7,4 h. É o outlier da “vírgula esquecida”.
- Esse outlier contamina as estatísticas: a média (6,47) já passa da mediana (6,0) e o desvio (5,76) está inflado. Depois da limpeza, o desvio cai para cerca de 2,2.
- `nota_final` vai de 0 a 8, com média ≈ 4,1: **a maioria reprova** (só 30 dos 392 alunos finais têm nota ≥ 6).
- `renda_familiar` tem máximo 17 060 contra mediana 3 720. É cauda longa, mas **plausível**: não é erro de digitação e não deve ser apagada.
- `idade` (17 a 30) e `faltas` (0 a 9) estão dentro do esperado.
'''),
code('''
# TODO: quantos valores faltantes há em cada coluna?
df.⟦isna⟧().sum()
'''),
nota('''
- Faltantes: `horas_estudo` 19, `faltas` 17, `nota_final` 8.
- Faltante em **feature** dá para preencher (imputar); faltante no **alvo** não, porque não há o que ensinar ao modelo com essa linha (seção 2).
'''),
code('''
# TODO: quais valores aparecem na coluna 'turno'?
df['turno'].⟦value_counts⟧()
'''),
nota('''
- Deveriam ser 3 categorias, mas aparecem **8**: `manha`, `Manhã`, `MANHÃ ` (com espaço), `Noite`, ` tarde`…
- Para o computador são valores diferentes. Sem limpar, o one-hot criaria 8 colunas para 3 turnos de verdade.
'''),
md('''
**Para pensar:** liste os problemas que você encontrou. Quais colunas têm faltantes? O que há de estranho em `turno` e em `horas_estudo`?

*Sua resposta:* …
'''),
nota('''
**Resposta esperada:** faltantes em `horas_estudo`, `faltas` e `nota_final`; `turno` escrito de vários jeitos;
`horas_estudo` com valores absurdos (70, 68, 64); 12 linhas duplicadas; e escalas muito diferentes entre as colunas numéricas.
'''),
md('## 2 · Limpar'),
code('''
# TODO: conte as linhas duplicadas e remova-as
print('duplicados:', df.duplicated().sum())
df = df.⟦drop_duplicates⟧()
print('linhas agora:', len(df))
'''),
nota('''
- **12 duplicados** → 400 linhas, exatamente o número de alunos gerados.
- Duplicado é perigoso porque a mesma linha pode cair no treino **e** no teste: o modelo “vê” a resposta antes da prova.
'''),
md('''
Para o computador, `"manhã"`, `"Manhã"` e `"MANHÃ "` são três valores diferentes.
Padronize: tire os espaços das pontas, deixe tudo minúsculo e corrija `"manha"` sem acento.
'''),
code('''
# TODO: padronize a coluna turno
df['turno'] = df['turno'].str.⟦strip⟧().str.⟦lower⟧()
df['turno'] = df['turno'].replace({'manha': 'manhã'})
df['turno'].value_counts()
'''),
nota('''
- Agora são só 3 categorias: manhã 193, tarde 104, noite 103.
- A ordem importa: primeiro `strip` e `lower`, depois o `replace` de `manha` → `manhã`.
'''),
md('''
Ninguém estuda 70 horas *extras* por semana: provavelmente alguém esqueceu a vírgula (7,0 → 70).
Como **não temos certeza** do valor certo, vamos apagar esses valores (virar `NaN`).
'''),
code('''
# TODO: transforme em NaN os valores de horas_estudo acima de 24
df.loc[df['horas_estudo'] > ⟦24⟧, 'horas_estudo'] = np.nan
df['horas_estudo'].max()
'''),
nota('''
- Os três valores absurdos (70, 68 e 64) viram `NaN`.
- Depois da regra, o máximo vira **15**.
- **Pegadinha:** esse 15 também é um erro (o valor real era 1,5), mas 15 h por semana é plausível, então a regra `> 24` não o pega.
  Nem todo erro é detectável por regra simples. Ele vai reaparecer no Lab 02, puxando a reta para baixo.
'''),
md('''
Uma linha sem `nota_final` não ensina nada: remova-a.
Os faltantes nas **features** (horas, faltas) **ficam**: no Lab 02, eles serão preenchidos usando só o treino.
'''),
code('''
# TODO: remova as linhas sem nota_final
df = df.dropna(subset=[⟦'nota_final'⟧])
print(len(df), 'linhas')
df.isna().sum()
'''),
nota('''
- **392 linhas** ficam. `nota_final` não tem mais faltantes.
- `horas_estudo` agora tem 21 faltantes (inclui os 3 outliers que viraram `NaN`) e `faltas` tem 15. Eles **continuam** faltando de propósito: quem preenche é o `Pipeline` do Lab 02, olhando só o treino.
'''),
md('## 3 · Olhar antes de modelar'),
code('''
# TODO: histogramas de todas as colunas numéricas
df.⟦hist⟧(bins=20, figsize=(12, 6))
plt.tight_layout(); plt.show()
'''),
nota('''
- `renda_familiar` é **assimétrica à direita** (cauda longa de rendas altas).
- `horas_estudo` ficou aproximadamente simétrica depois da limpeza.
- `faltas` é discreta (só inteiros); `idade` é quase uniforme entre 17 e 30.
- `nota_final` se concentra entre 3 e 5, e poucas passam de 6.
'''),
code('''
# TODO: gráfico de dispersão horas_estudo × nota_final
plt.scatter(df[⟦'horas_estudo'⟧], df[⟦'nota_final'⟧], alpha=.5)
plt.xlabel('horas de estudo'); plt.ylabel('nota final'); plt.show()
'''),
nota('''
- Tendência clara de **subida**: mais horas, nota maior em média.
- Mas há muita dispersão: alunos com as mesmas horas têm notas bem diferentes. Horas sozinhas não explicam tudo.
- Repare num ponto solto lá à direita, em 15 h com nota baixa: é o erro que a regra não pegou.
'''),
code('''
# TODO: correlação entre as colunas numéricas, desenhada como um mapa de calor
corr = df.⟦corr⟧(numeric_only=True).round(2)
sns.heatmap(corr, annot=True, cmap='coolwarm', vmin=-1, vmax=1)
plt.show()
'''),
nota('''
- `horas_estudo` × nota: **+0,62** (a mais forte). `faltas` × nota: **−0,31** (mais faltas, nota menor).
- `idade` (0,03) e `renda_familiar` (−0,07) ≈ 0: praticamente **nenhuma relação linear** com a nota.
- As features quase não se correlacionam entre si, o que é bom para a regressão.
- A correlação só mede relação **linear** entre colunas numéricas: `turno` e `monitoria` nem aparecem no mapa.
'''),
md('''
**Para pensar:** quais features parecem ajudar a prever a nota? Alguma parece não ter relação nenhuma?
Lembre: correlação não é causalidade.

*Sua resposta:* …
'''),
nota('''
**Resposta esperada:** `horas_estudo` (a mais forte) e `faltas` ajudam; `idade` e `renda_familiar` parecem não ter relação.
`turno` e `monitoria` não aparecem no mapa porque são texto: depois do one-hot, o modelo do Lab 02 mostra se elas pesam.
Correlação não é causa: a monitoria pode atrair justamente os alunos mais dedicados, por exemplo.
'''),
md('''
## 4 · Separar
### 4.1 Features × alvo — e a coluna que “conta a resposta”
O alvo é `nota_final`. A coluna `situacao` (aprovado/reprovado) é **calculada a partir da nota**: ela só existe *depois* que a nota sai.
Usá-la como feature seria **vazamento de dados** — o modelo “colaria” a resposta.
'''),
nota('''
- Aprovado = nota ≥ 6; reprovado = nota abaixo de 6. A `situacao` separa as notas perfeitamente, sem sobreposição.
- Com `situacao` como feature, o modelo descobriria a regra “nota ≥ 6” e pareceria ótimo, mas na vida real essa coluna **só existe depois** da nota. É vazamento.
'''),
code('''
alvo = 'nota_final'
# TODO: as features são todas as colunas, menos o alvo e a coluna que vaza
X = df.drop(columns=[alvo, ⟦'situacao'⟧])
y = df[alvo]
X.head()
'''),
nota('''
- Sobram **6 features**: 4 numéricas e 2 categóricas.
'''),
md('''
### 4.2 Categorias viram números (one-hot)
Modelos fazem contas: `turno` e `monitoria` precisam virar colunas de 0 e 1.
'''),
code('''
# TODO: uma coluna 0/1 para cada categoria de turno e de monitoria
X = pd.⟦get_dummies⟧(X, columns=['turno', 'monitoria'], dtype=int)
X.head()
'''),
md('''
### 4.3 Separar treino e teste
O teste é a **prova inédita**: fica guardado até o fim. 80% para treino, 20% para teste.
'''),
code('''
# TODO: 80% treino, 20% teste, random_state=42
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=⟦0.2⟧, random_state=42)
print(X_tr.shape, X_te.shape)
'''),
nota('''
- **313 linhas de treino e 79 de teste** (80/20 de 392).
- O `random_state=42` faz todo mundo da turma ter a mesma divisão, então os números batem entre os colegas.
'''),
md('''
### 4.4 Salvar os dados limpos
O Lab 02 começa exatamente daqui.
'''),
code('''
df.to_csv('alunos_limpo.csv', index=False)
print(df.shape, '→ alunos_limpo.csv')
'''),
nota('''
- `(392, 8)`: o `alunos_limpo.csv` é o ponto de partida do Lab 02.
- Ele ainda tem `NaN` nas features e ainda tem `situacao`. Isso é de propósito: quem cuida disso é o `Pipeline` de cada modelo.
'''),
md('''
## Para discutir
1. Apagar os outliers (`NaN`) ou dividir por 10: qual decisão você tomaria? O que muda nos dados?
2. Que outra coluna, num problema real, poderia “contar a resposta” como a `situacao`?
3. Por que o teste precisa ficar guardado até o fim?
'''),
nota('''
**Pontos para a discussão:**
1. Dividir por 10 recupera o valor, se o palpite estiver certo; virar `NaN` é mais conservador e deixa o imputador do Lab 02 preencher com a mediana. Note que o 15 escapou das duas abordagens.
2. Exemplos: “cancelou o plano” para prever churn, data de alta para prever tempo de internação, “nota de recuperação” para prever reprovação.
3. Porque ele faz o papel de dados novos: se o teste ajudar em qualquer decisão (preparo, escolha de modelo), a nota final fica otimista demais.
'''),
]

# ================================================================== LAB 02
lab01 = [
md('''
# Lab 02 · Faça a reta aprender
**Machine Learning na Prática · Dia 1 · Módulo 02: Regressão Linear**

Os dados de alunos já chegam **limpos**, do jeito que você deixou no Lab 01. Agora o foco é o modelo:

| Etapa | O que fazer |
|---|---|
| 1. Olhar | carregar os dados prontos e visualizar horas × nota |
| 2. Ajustar | descida do gradiente com NumPy, acompanhar a MSE, comparar com `LinearRegression` |
| 3. Avaliar | prever alunos novos; MAE, MSE e R² no teste; regressão múltipla |
| 4. Taxa de aprendizado | convergência, lentidão e divergência |

Procure as células marcadas com **`# TODO`** e substitua os `___`.
'''),
*INSTALAR,
md('## 0 · Preparação (célula pronta)'),
code('''
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

plt.rcParams['figure.figsize'] = (8, 4)
'''),
md('''
### Os dados limpos do Lab 01
A célula abaixo gera os mesmos dados e aplica a **mesma limpeza** do Lab 01 (duplicados, turno, outliers, alvo faltante).
Se você ainda tem o arquivo `alunos_limpo.csv` do Lab 01 nesta sessão, ele é usado direto.
'''),
code(GERAR + '\n\n' + LIMPAR + '''

import os
df = pd.read_csv('alunos_limpo.csv') if os.path.exists('alunos_limpo.csv') else limpar(gerar_dados())
print(df.shape)
df.head()
'''),
nota('''
- `(392, 8)`: os mesmos 392 alunos do fim do Lab 01, com o turno já padronizado e sem os 3 outliers gritantes.
'''),
md('''
## 1 · Uma feature, uma reta
Começamos com o caso mais simples: prever `nota_final` só com `horas_estudo`.
Para esta parte, deixamos de fora as linhas sem horas (nas próximas etapas o `Pipeline` cuida delas).
'''),
code('''
d = df.dropna(subset=['horas_estudo'])
x_tr, x_te, y_tr, y_te = train_test_split(d['horas_estudo'].to_numpy(), d['nota_final'].to_numpy(),
                                          test_size=0.2, random_state=42)

# TODO: gráfico de dispersão horas × nota (treino)
plt.scatter(⟦x_tr⟧, ⟦y_tr⟧, alpha=.5)
plt.xlabel('horas de estudo'); plt.ylabel('nota final'); plt.show()
'''),
nota('''
- Sem os 21 faltantes em horas, sobram 371 alunos: **296 no treino e 75 no teste**.
- A nuvem sobe da esquerda para a direita, mas é larga. Uma reta vai capturar a tendência, não cada aluno.
- Repare no ponto isolado em **15 h com nota 0,4**, no canto inferior direito: é o erro de digitação (1,5 → 15) que a limpeza não pegou.
'''),
quadro('''
**Dados para o quadro** (4 alunos inventados, números redondos)

| aluno | horas (x) | nota (y) |
|---|---|---|
| A | 2 | 3 |
| B | 4 | 4 |
| C | 6 | 4 |
| D | 8 | 8 |

**Parte 1 · O erro de uma reta.** Escreva a reta **ŷ = 0,5·x + 1,5** e preencha a tabela coluna por coluna:

| aluno | x | y | ŷ = 0,5x + 1,5 | erro = y − ŷ | erro² |
|---|---|---|---|---|---|
| A | 2 | 3 | 2,5 | 0,5 | 0,25 |
| B | 4 | 4 | 3,5 | 0,5 | 0,25 |
| C | 6 | 4 | 4,5 | −0,5 | 0,25 |
| D | 8 | 8 | 5,5 | **2,5** | **6,25** |

**MSE** = (0,25 + 0,25 + 0,25 + 6,25) / 4 = 7 / 4 = **1,75**

Para comentar:
- erro positivo = o modelo previu **baixo**; negativo = previu **alto**.
- o aluno D sozinho dá 6,25 dos 7: **o quadrado faz o erro grande mandar na MSE**.

**Parte 2 · Um passo do gradiente.** Comece do zero: **w = 0, b = 0, α = 0,01**. O modelo prevê 0 para todos, então **erro = y**.

| aluno | x | erro | x · erro |
|---|---|---|---|
| A | 2 | 3 | 6 |
| B | 4 | 4 | 16 |
| C | 6 | 4 | 24 |
| D | 8 | 8 | 64 |
| **média** | | **4,75** | **27,5** |

- dw = −2 · 27,5 = **−55** → w = 0 − 0,01 · (−55) = **0,55**
- db = −2 · 4,75 = **−9,5** → b = 0 − 0,01 · (−9,5) = **0,095**

Para comentar:
- dw e db são **negativos**: aumentar w e b diminui o erro. Por isso os dois sobem.
- depois desse único passo, a MSE cai de **26,25 para ≈ 4,7**.
- a função abaixo faz exatamente essa conta, com 296 alunos e 3000 vezes.
'''),
gabcode('''
# conferir as contas do quadro
# (nomes com q, de "quadro", para não sobrescrever as variáveis do lab)
xq = np.array([2, 4, 6, 8]); yq = np.array([3, 4, 4, 8])
eq = yq - (0.5 * xq + 1.5)
print('erro:', eq, '| MSE =', (eq ** 2).mean())

wq, bq, alpha = 0.0, 0.0, 0.01
eq = yq - (wq * xq + bq)
dw, db = -2 * (xq * eq).mean(), -2 * eq.mean()
wq, bq = wq - alpha * dw, bq - alpha * db
print(f'dw = {dw} | db = {db} → w = {wq:.3f} | b = {bq:.3f}')
print('MSE antes =', (yq ** 2).mean(), '| depois =', round(((yq - (wq * xq + bq)) ** 2).mean(), 2))
'''),
md('''
## 2 · Descida do gradiente com NumPy
O modelo é $\\hat y = w\\,x + b$ e a perda é a MSE: $L = \\frac{1}{n}\\sum (y - \\hat y)^2$.
As derivadas são:

$$\\frac{\\partial L}{\\partial w} = -\\frac{2}{n}\\sum x\\,(y-\\hat y) \\qquad \\frac{\\partial L}{\\partial b} = -\\frac{2}{n}\\sum (y-\\hat y)$$

e a atualização é $w \\leftarrow w - \\alpha \\, \\frac{\\partial L}{\\partial w}$ (o mesmo para $b$).
'''),
code('''
def descida_gradiente(x, y, alpha=0.02, epocas=3000):
    w, b = 0.0, 0.0
    historico = []
    for _ in range(epocas):
        # TODO: previsão da reta
        y_hat = ⟦w * x + b⟧
        erro = y - y_hat
        historico.append((erro ** 2).mean())          # MSE desta época
        # TODO: gradientes da MSE
        dw = ⟦-2 * (x * erro).mean()⟧
        db = ⟦-2 * erro.mean()⟧
        # TODO: passo contra o gradiente
        w = ⟦w - alpha * dw⟧
        b = ⟦b - alpha * db⟧
    return w, b, historico

w, b, hist = descida_gradiente(x_tr, y_tr)
print(f'w = {w:.3f} | b = {b:.3f} | MSE final = {hist[-1]:.3f}')

plt.plot(hist); plt.yscale('log')
plt.xlabel('época'); plt.ylabel('MSE (treino)'); plt.title('A perda caindo'); plt.show()
'''),
nota('''
- Resultado: **w ≈ 0,381** e **b ≈ 1,772**, com MSE final ≈ 1,235.
- **w**: cada hora a mais de estudo soma cerca de 0,38 ponto na nota prevista.
- **b**: a nota prevista para quem estuda 0 h. Ninguém nos dados estuda menos de 0,5 h, então é uma extrapolação.
- A curva da MSE cai rápido no começo e depois fica **plana**: a partir daí, mais épocas não ensinam nada.
'''),
md('Agora compare com a solução exata do Scikit-learn (mínimos quadrados):'),
code('''
# TODO: ajuste uma LinearRegression (ela espera X em 2D: x_tr.reshape(-1, 1))
reg = LinearRegression().⟦fit⟧(x_tr.reshape(-1, 1), y_tr)
print(f'Scikit-learn: w = {reg.coef_[0]:.3f} | b = {reg.intercept_:.3f}')
print(f'NumPy (GD):   w = {w:.3f} | b = {b:.3f}')

xs = np.linspace(0, 15, 100)
plt.scatter(x_tr, y_tr, alpha=.4)
plt.plot(xs, w * xs + b, 'C1', lw=3, label='descida do gradiente')
plt.plot(xs, reg.predict(xs.reshape(-1, 1)), 'k--', label='LinearRegression')
plt.legend(); plt.xlabel('horas'); plt.ylabel('nota'); plt.show()
'''),
nota('''
- Os dois chegam ao **mesmo w e b** (0,381 e 1,772). A descida do gradiente achou, passo a passo, a mesma resposta que o Scikit-learn calcula de uma vez.
- No gráfico, a reta laranja e a tracejada ficam uma em cima da outra.
'''),
md('''
**Curiosidade:** os dados foram gerados com uma regra escondida em que cada hora de estudo vale **+0,45** ponto.
O seu `w` chegou perto? Por que não é exatamente 0,45? (Dica: as outras colunas também mexem na nota.)
'''),
nota('''
**Resposta esperada:** parte é ruído (a nota tem uma parcela aleatória). Mas a maior parte é **um único ponto**: o aluno em 15 h com nota 0,4.
Ele está longe de todos no eixo x, e pontos assim têm muita “alavanca” sobre a reta. Tirando só ele, o `w` sobe de 0,381 para cerca de **0,43**.
É o mesmo outlier que escapou da regra `> 24` no Lab 01: um erro de limpeza vira erro de modelo.
'''),
md('''
## 3 · Prever e avaliar
### 3.1 Alunos novos
'''),
code('''
novos = np.array([2, 6, 10])
# TODO: use o modelo do Scikit-learn para prever as notas
for h, nota in zip(novos, reg.⟦predict⟧(novos.reshape(-1, 1))):
    print(f'{h:>2} h de estudo → nota prevista {nota:.2f}')
'''),
nota('''
- 2 h → **2,53**; 6 h → **4,06**; 10 h → **5,59**.
- A cada 4 horas a nota sobe 4 × 0,38 ≈ 1,53: a reta é linear.
- Nem com 10 h o modelo prevê aprovação (≥ 6), porque horas sozinhas não bastam: faltas, turno e monitoria também mexem na nota.
'''),
md('''
### 3.2 Métricas no teste
- **MAE**: erro médio na unidade original (pontos de nota)
- **MSE**: média dos erros ao quadrado (pune erros grandes)
- **R²**: quanto melhor que sempre chutar a média (1 = perfeito, 0 = igual à média, pode ser negativo)
'''),
quadro('''
**Mesmos 4 alunos e mesma reta** (ŷ = 0,5·x + 1,5). Os erros já estão no quadro: **0,5 · 0,5 · −0,5 · 2,5**

**Parte 1 · As três métricas**

| métrica | conta | resultado | como ler |
|---|---|---|---|
| **MAE** | (0,5 + 0,5 + 0,5 + 2,5) / 4 | **1,0** | “erra 1 ponto, em média” |
| **MSE** | (0,25 + 0,25 + 0,25 + 6,25) / 4 | **1,75** | em pontos², difícil de ler |
| **R²** | 1 − 7 / 14,75 | **0,53** | “53% melhor do que chutar a média” |

De onde vem o 14,75 do R²: a média das notas é **4,75**. Se o modelo chutasse 4,75 para todos, os erros seriam −1,75 · −0,75 · −0,75 · 3,25, e a soma dos quadrados daria **14,75**. A reta erra só **7**.

**Parte 2 · O efeito do erro grande.** Troque a nota do aluno D de 8 para 6 e refaça:

| | erros | MAE | MSE |
|---|---|---|---|
| D tirou 8 | 0,5 · 0,5 · −0,5 · **2,5** | 1,0 | 1,75 |
| D tirou 6 | 0,5 · 0,5 · −0,5 · **0,5** | 0,5 | 0,25 |

Para comentar:
- um único erro 5× maior **dobra o MAE**, mas **multiplica a MSE por 7**.
- por isso a MSE é usada para **treinar** (empurra forte contra erros grandes) e o MAE para **comunicar** (está na unidade da nota).
'''),
gabcode('''
# conferir as métricas do quadro
xq = np.array([2, 4, 6, 8]); yq_hat = 0.5 * xq + 1.5
for yq in (np.array([3, 4, 4, 8]), np.array([3, 4, 4, 6])):
    print(f'y = {yq} → MAE = {mean_absolute_error(yq, yq_hat):.2f} | MSE = {mean_squared_error(yq, yq_hat):.2f} | R² = {r2_score(yq, yq_hat):.2f}')
'''),
code('''
pred = reg.predict(x_te.reshape(-1, 1))
# TODO: calcule as três métricas no TESTE
print(f'MAE = {⟦mean_absolute_error⟧(y_te, pred):.2f} ponto')
print(f'MSE = {⟦mean_squared_error⟧(y_te, pred):.2f}')
print(f'R²  = {⟦r2_score⟧(y_te, pred):.2f}')
'''),
nota('''
- **MAE = 0,79**: em média, a previsão erra cerca de 0,8 ponto para cima ou para baixo.
- **MSE = 0,97**: está em “pontos ao quadrado”, por isso é difícil de interpretar diretamente; serve para comparar modelos.
- **R² = 0,47**: só com horas, o modelo explica quase metade da variação das notas no teste. O resto vem das outras features e do ruído.
'''),
md('''
### 3.3 Regressão múltipla: todas as features
Agora usamos **todas** as colunas, separadas como no fim do Lab 01 (célula pronta).
O modelo passa a ser $\\hat y = w_1 x_1 + w_2 x_2 + \\dots + b$.

Ainda há faltantes em horas e faltas, e as colunas têm escalas muito diferentes (renda em milhares, faltas em unidades).
O `Pipeline` resolve as duas coisas **na ordem certa**: preencher → padronizar → treinar, e tudo **aprende só com o treino**.
Comparamos pela **validação cruzada no treino**; o teste fica para o fim.
'''),
code('''
X = pd.get_dummies(df.drop(columns=['nota_final', 'situacao']), columns=['turno', 'monitoria'], dtype=int)
y = df['nota_final']
X_tr, X_te, Y_tr, Y_te = train_test_split(X, y, test_size=0.2, random_state=42)

multipla = Pipeline([
    ('imputar', SimpleImputer(strategy='median')),   # preenche os NaN com a mediana do treino
    ('padronizar', StandardScaler()),                # todas as colunas na mesma escala
    ('regressao', LinearRegression()),
])
'''),
code('''
# TODO: MAE da validação cruzada (5 folds) só no treino
# (o Scikit-learn devolve o MAE com sinal negativo — por isso o "-" na frente)
mae_cv = -cross_val_score(multipla, X_tr, Y_tr, cv=⟦5⟧, scoring=⟦'neg_mean_absolute_error'⟧)
print(f'MAE na validação cruzada: {mae_cv.mean():.2f} ± {mae_cv.std():.2f}')

# TODO: treine no treino inteiro e avalie UMA vez no teste
multipla.fit(⟦X_tr⟧, ⟦Y_tr⟧)
pred = multipla.predict(X_te)
print(f'Teste → MAE = {mean_absolute_error(Y_te, pred):.2f} | R² = {r2_score(Y_te, pred):.2f}')
'''),
nota('''
- Validação cruzada: **MAE = 0,74 ± 0,06**. Teste: **MAE = 0,71** e **R² = 0,50**.
- Melhor que a reta só com horas (MAE 0,79 e R² 0,47): as outras features ajudam.
- O teste ficou dentro da faixa prevista pela validação cruzada. É isso que dá confiança de que o modelo generaliza.
- Atenção: os testes das seções 3.2 e 3.3 não são exatamente os mesmos alunos (aqui os faltantes não foram removidos), então a comparação é aproximada.
'''),
code('''
coefs = pd.Series(multipla.named_steps['regressao'].coef_, index=X.columns).round(2)
coefs.sort_values()
'''),
nota('''
- Maior peso: **`horas_estudo` (+0,84)**, depois **`faltas` (−0,39)** e **`turno_noite` (−0,17)**.
- `idade` (+0,07) e `renda_familiar` (−0,07) ficam perto de zero, como a correlação do Lab 01 indicava.
- `monitoria_sim` (+0,13) e `monitoria_não` (−0,13) são **espelhadas**: as duas colunas carregam a mesma informação.
- Como todas as colunas foram **padronizadas**, os coeficientes são comparáveis: +0,84 significa +0,84 ponto por **desvio-padrão** de horas (≈ 2,2 h), e não por hora.
'''),
md('**Para pensar:** quais coeficientes são maiores em módulo? Isso bate com a correlação que você viu no Lab 01? Coeficiente prova causa?'),
nota('''
**Resposta esperada:** horas e faltas, seguidas do turno da noite; isso bate com a correlação do Lab 01 (+0,62 e −0,31).
Coeficiente **não prova causa**: ele mede associação nos dados. Só um experimento (ex.: sortear quem recebe monitoria) mostraria o efeito causal.
'''),
md('''
## 4 · A taxa de aprendizado
Rode a descida do gradiente com taxas diferentes e compare as curvas de perda.
'''),
code('''
# TODO: compare 4 taxas: 0.001 (pequena), 0.01 (boa), 0.023 (quase no limite) e 0.03 (grande demais)
for alpha in [⟦0.001⟧, ⟦0.01⟧, ⟦0.023⟧, ⟦0.03⟧]:
    _, _, h = descida_gradiente(x_tr, y_tr, alpha=alpha, epocas=300)
    plt.plot(np.clip(h, None, 1e3), label=f'α = {alpha}')
plt.yscale('log'); plt.xlabel('época'); plt.ylabel('MSE (treino)')
plt.legend(); plt.show()
'''),
nota('''
Valores depois das 300 épocas (a reta “certa” é w ≈ 0,381 e b ≈ 1,772):

| α | w | b | o que acontece |
|---|---|---|---|
| 0,001 | 0,61 | 0,20 | **lento**: a MSE mal saiu do lugar e `b` quase não foi aprendido |
| 0,01 | 0,51 | 0,93 | desce bem, mas ainda **não convergiu** em 300 épocas |
| 0,023 | 0,43 | 1,43 | a mais rápida, quase no limite |
| 0,03 | ≈ −10⁵³ | ≈ −10⁵² | **diverge**: a MSE explode (o gráfico corta em 1 000) |

- Para estes dados, o limite teórico é α ≈ 0,024. Acima dele, cada passo **ultrapassa** o mínimo por mais do que estava antes, e o erro cresce a cada época.
- Com α = 0,023, o `w` **oscila**: 1,21 → 0,09 → 1,12 → 0,17 → … pulando de um lado para o outro do mínimo, enquanto a MSE ainda cai. A oscilação está nos parâmetros, não na curva.
'''),
md('''
**Para pensar:** qual curva desce devagar? Qual oscila? Qual explode (diverge)?
O que acontece com `w` quando a taxa é grande demais?
'''),
nota('''
**Resposta esperada:** α = 0,001 desce devagar; α = 0,023 oscila nos parâmetros (vai e volta em torno do mínimo); α = 0,03 diverge.
Com taxa grande demais, o `w` troca de sinal e cresce em módulo a cada época, até números astronômicos.
'''),
md('''
## 5 · Desafio extra: regularização
Um polinômio de grau alto em `horas_estudo` pode decorar o treino. A regressão **Ridge** soma à perda a penalidade
$\\lambda \\sum w^2$ (no Scikit-learn, $\\lambda$ se chama `alpha`). Compare pela validação cruzada.
'''),
code('''
def poli(lam):
    passos = [('poli', PolynomialFeatures(degree=10)), ('padronizar', StandardScaler())]
    passos.append(('reg', LinearRegression() if lam == 0 else Ridge(alpha=lam)))
    return Pipeline(passos)

for lam in [0, 0.1, 10, 1000]:
    # TODO: MAE médio da validação cruzada (cv=5) para cada λ
    mae = -cross_val_score(poli(lam), x_tr.reshape(-1, 1), y_tr, cv=5,
                           scoring=⟦'neg_mean_absolute_error'⟧).mean()
    print(f'λ = {lam:>6}: MAE = {mae:.3f}')
'''),
nota('''
| λ | MAE (validação cruzada) | leitura |
|---|---|---|
| 0 | **2,60** | polinômio de grau 10 sem freio: decora o treino e erra feio em dados novos |
| 0,1 | **0,825** | melhor: a penalidade “alisa” a curva |
| 10 | 0,845 | ainda bom |
| 1000 | 0,992 | freio demais: a curva fica quase reta e horizontal (subajuste) |

- Nenhum polinômio regularizado bate a **reta simples** (MAE ≈ 0,79): a relação real é linear, e complexidade extra não paga.
'''),
md('''
## Para discutir
1. O modelo aprende com o **número de épocas** ou com a **atualização guiada pelo erro**?
2. O MAE de ~0,7 ponto é bom ou ruim? Depende de quê?
3. Por que a regressão múltipla erra menos que a reta só com horas?
'''),
nota('''
**Pontos para a discussão:**
1. Com a atualização guiada pelo erro. Épocas são só repetições: se o passo for ruim, mais épocas não ajudam (α = 0,03).
2. Depende da escala e do uso. Numa nota de 0 a 10, 0,7 ponto é razoável para orientar um aluno, mas não para decidir aprovação perto do 6.
3. Porque faltas, turno e monitoria explicam parte da nota que as horas não explicam. O R² sobe de 0,47 para 0,50.
'''),
]

# ================================================================== LAB 03
lab02 = [
md('''
# Lab 03 · Mesmos dados. Três algoritmos
**Machine Learning na Prática · Dia 1 · Módulo 03: KNN, Árvores & Random Forest**

Os dados já chegam **prontos**: o clássico **Iris** (150 flores, 4 medidas, 3 espécies), sem faltantes nem sujeira.
O foco é ver os três modelos funcionando e escolher um com honestidade.

| Etapa | O que fazer |
|---|---|
| 1. Olhar e separar | explorar o Iris e separar treino/teste com estratificação |
| 2. Comparar | KNN × Árvore × Random Forest com validação cruzada no treino |
| 3. Ajustar | variar K e profundidade; desenhar a árvore |
| 4. Avaliar | o escolhido no teste: matriz de confusão e métricas |

Procure as células marcadas com **`# TODO`** e substitua os `___`.
'''),
*INSTALAR,
md('## 0 · Preparação (célula pronta)'),
code('''
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import ConfusionMatrixDisplay, classification_report

iris = load_iris(as_frame=True)
X, y = iris.data, iris.target
nomes = iris.target_names
X.head()
'''),
nota('''
- 4 medidas em centímetros por flor, todas na mesma ordem de grandeza.
- O alvo `target` vale 0, 1 ou 2 (setosa, versicolor, virginica).
'''),
md('## 1 · Olhar e separar'),
code('''
# TODO: quantas flores de cada espécie?
print(y.⟦value_counts⟧())

plt.scatter(X['petal length (cm)'], X['petal width (cm)'], c=y, cmap='viridis', alpha=.8)
plt.xlabel('comprimento da pétala'); plt.ylabel('largura da pétala'); plt.show()
'''),
nota('''
- **50 flores de cada espécie**: classes perfeitamente balanceadas, então a acurácia é uma métrica honesta aqui.
- No gráfico de pétalas, a **setosa** forma um grupo isolado (pétalas pequenas). **Versicolor e virginica** se encostam: é ali que os modelos vão errar.
'''),
md('''
**Estratificar** mantém a mesma proporção de espécies no treino e no teste — importante quando há poucas amostras.
'''),
code('''
# TODO: 25% para teste, estratificando pelo alvo
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=⟦y⟧)
print(y_tr.value_counts().to_dict(), y_te.value_counts().to_dict())
'''),
nota('''
- Treino: 38 / 37 / 37. Teste: 12 / 13 / 13.
- As proporções se mantêm (≈ 1/3 de cada). Sem estratificar, o teste de 38 flores poderia, por azar, ficar com pouquíssimas de uma espécie.
'''),
md('''
## 2 · KNN × Árvore × Random Forest
- **KNN** guarda os exemplos e decide pela votação dos vizinhos. Usa **distâncias**, então vai num `Pipeline` com padronização.
- **Árvore** aprende perguntas do tipo “pétala ≤ 2,45?”. Não liga para escala.
- **Random Forest** treina muitas árvores, cada uma com um sorteio diferente, e decide pelo voto.

Os três têm a mesma interface (`fit`, `predict`), então dá para comparar todos num único `for`, pela **validação cruzada no treino**.
'''),
code('''
modelos = {
    # TODO: KNN com padronização dentro do pipeline
    'KNN (K=5)': Pipeline([('padronizar', ⟦StandardScaler()⟧), ('knn', KNeighborsClassifier(n_neighbors=5))]),
    'Árvore': DecisionTreeClassifier(random_state=42),
    'Random Forest': RandomForestClassifier(n_estimators=200, random_state=42),
}

for nome, modelo in modelos.items():
    # TODO: acurácia da validação cruzada com 5 folds, só no treino
    acc = cross_val_score(modelo, ⟦X_tr⟧, ⟦y_tr⟧, cv=⟦5⟧, scoring='accuracy')
    print(f'{nome:<14} {acc.mean():.3f} ± {acc.std():.3f}')
'''),
nota('''
- KNN **0,946 ± 0,034**; árvore **0,929 ± 0,044**; random forest **0,946 ± 0,034**.
- As diferenças são **menores que o desvio** entre folds: estatisticamente, os três empatam neste problema.
- A árvore única é a mais instável (maior desvio), e a floresta reduz essa variância ao combinar 200 árvores.
'''),
md('''
## 3 · Variar K e profundidade
Compare a acurácia **no treino** com a da **validação cruzada**. Quando as duas se afastam, o modelo está decorando.
'''),
code('''
def treino_vs_cv(modelo):
    acc_tr = modelo.fit(X_tr, y_tr).score(X_tr, y_tr)
    acc_cv = cross_val_score(modelo, X_tr, y_tr, cv=5).mean()
    return f'treino {acc_tr:.3f} | validação {acc_cv:.3f}'

for k in [1, 5, 15, 61]:
    # TODO: KNN com K = k
    knn = Pipeline([('padronizar', StandardScaler()), ('knn', KNeighborsClassifier(n_neighbors=⟦k⟧))])
    print(f'KNN, K = {k:<4}', treino_vs_cv(knn))

for p in [1, 2, 3, None]:
    # TODO: árvore com profundidade máxima = p
    arvore = DecisionTreeClassifier(max_depth=⟦p⟧, random_state=42)
    print(f'Árvore, prof. = {str(p):<4}', treino_vs_cv(arvore))
'''),
nota('''
**KNN:** K = 1 dá 100% no treino, mas 0,946 na validação cruzada. Entre K = 3 e 15, a validação fica estável em ≈ 0,95. Com K = 31 e 61, as duas curvas **caem juntas** (0,87 e 0,73): o modelo ficou simples demais.

**Árvore:** profundidade 1 = 0,65 (uma pergunta só separa 2 das 3 espécies). Com profundidade 2 ou 3, a validação chega a ≈ 0,93–0,94. De 4 em diante, o treino vai a 99–100% e a validação **não melhora** (0,93).

- **Sobreajuste**: a distância entre treino e validação aumenta. **Subajuste**: as duas curvas ficam baixas.
'''),
md('''
**Para pensar:** com K = 1 e com a árvore sem limite (`None`), a acurácia no treino é 100%. Isso significa que são os melhores modelos?

Uma árvore rasa é fácil de ler. Veja as perguntas que ela aprendeu:
'''),
nota('''
**Resposta esperada:** não. 100% no treino com K = 1 é trivial: cada flor é a própria vizinha mais próxima.
A árvore sem limite cresce até separar cada ponto. O que importa é a validação cruzada, e nela esses modelos não são os melhores.
'''),
code('''
arvore = DecisionTreeClassifier(max_depth=2, random_state=42).fit(X_tr, y_tr)
plt.figure(figsize=(10, 5))
plot_tree(arvore, feature_names=X.columns, class_names=nomes, filled=True); plt.show()
'''),
nota('''
- A árvore inteira cabe em **duas perguntas**, e as duas são sobre `petal length (cm)`:
  - comprimento da pétala ≤ 2,45 → **setosa** (nó puro);
  - senão, ≤ 4,85 → **versicolor**, e acima disso → **virginica**.
- As sépalas nem aparecem: a árvore escolheu sozinha a feature mais informativa.
- Com só 2 níveis, ela acerta 96% do treino. É um modelo que dá para **explicar** a qualquer pessoa.
'''),
md('''
## 4 · Avaliar o escolhido no teste
Escolha um modelo **pela validação cruzada** (não pelo teste!). Só agora o teste é usado — uma única vez.
'''),
code('''
# TODO: escolha o modelo (ex.: modelos['Random Forest']) e treine no treino inteiro
escolhido = ⟦modelos['Random Forest']⟧.fit(X_tr, y_tr)
pred = escolhido.predict(X_te)

ConfusionMatrixDisplay.from_predictions(y_te, pred, display_labels=nomes); plt.show()
# TODO: precision, recall e F1 por classe
print(⟦classification_report⟧(y_te, pred, target_names=nomes))
'''),
nota('''
Matriz de confusão (linhas = real, colunas = previsto):

| | setosa | versicolor | virginica |
|---|---|---|---|
| **setosa** | 12 | 0 | 0 |
| **versicolor** | 0 | 12 | 1 |
| **virginica** | 0 | 3 | 10 |

- Acurácia no teste: **0,89** (34 de 38), um pouco abaixo da validação cruzada (0,946). Com só 38 flores, cada erro vale 2,6 pontos percentuais.
- A setosa nunca erra. **Todos os 4 erros** são entre versicolor e virginica, justamente as espécies que se encostam no gráfico.
- Virginica tem recall 0,77: 3 das 13 foram chamadas de versicolor. Versicolor tem precision 0,80, porque recebeu esses 3 “intrusos”.
'''),
md('''
## 5 · Desafios extras (se sobrar tempo)
### 5.1 Classifique uma flor nova
Invente as medidas de duas flores e veja o que o modelo diz — e com quanta certeza.
'''),
code('''
# TODO: troque as medidas (comprimento e largura da sépala, comprimento e largura da pétala, em cm)
novas = pd.DataFrame([[5.0, 3.4, 1.5, 0.2],
                      [6.0, 2.9, ⟦4.9⟧, ⟦1.6⟧]], columns=X.columns)
print(nomes[escolhido.predict(novas)])
escolhido.predict_proba(novas).round(2)
'''),
md('**Para pensar:** em qual das duas o modelo ficou em dúvida? Olhe o gráfico de pétalas: onde essa flor cairia?'),
md('''
### 5.2 O que a floresta olhou?
A Random Forest conta quanto cada feature ajudou a separar as classes, somando todas as árvores.
'''),
code('''
rf = modelos['Random Forest'].fit(X_tr, y_tr)
# TODO: importância de cada feature, da maior para a menor
pd.Series(rf.⟦feature_importances_⟧, index=X.columns).sort_values(ascending=False).round(3)
'''),
md('''
## Para discutir
1. O modelo que foi melhor **no treino** deve necessariamente ser o escolhido?
2. Por que escolher pela validação cruzada e só depois olhar o teste?
3. Onde o modelo errou na matriz de confusão? Essas espécies se parecem no gráfico de pétalas?
'''),
nota('''
**Pontos para a discussão:**
1. Não. Ir bem no treino pode ser decoreba (K = 1, árvore sem limite). Escolhe-se pela validação cruzada.
2. Se o teste for usado para escolher, ele vira parte do treino e deixa de medir o desempenho em dados novos: a nota final sai otimista.
3. Todos os erros foram entre versicolor e virginica, que se sobrepõem no gráfico de pétalas. A setosa, isolada, nunca erra.
'''),
]

# ================================================================== LAB 04 (dia 2)
CONSUMO = r'''def gerar_dados(n=300, seed=42):
    rng = np.random.default_rng(seed)
    perfis = {  # média e desvio de: consumo_kwh, pct_noite, aumento_verao, pct_fim_semana
        'residencial básico':      ([170, 48, 18, 33], [45, 6, 6, 4]),
        'residencial climatizado': ([520, 62, 55, 34], [90, 7, 10, 4]),
        'comércio diurno':         ([640, 18, 30, 12], [120, 6, 8, 4]),
        'residencial com solar':   ([120, 84, 6, 26], [35, 5, 4, 4]),
    }
    tamanhos = rng.multinomial(n, [.32, .24, .24, .20])
    blocos = []
    for (nome, (media, desvio)), k in zip(perfis.items(), tamanhos):
        b = pd.DataFrame(rng.normal(media, desvio, (k, 4)),
                         columns=['consumo_kwh', 'pct_noite', 'aumento_verao', 'pct_fim_semana'])
        b['perfil_real'] = nome
        blocos.append(b)
    df = pd.concat(blocos, ignore_index=True)
    df['consumo_kwh'] = df['consumo_kwh'].clip(40).round(0)
    for c in ['pct_noite', 'aumento_verao', 'pct_fim_semana']:
        df[c] = df[c].clip(0, 100).round(1)
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)'''

lab03 = [
md('''
# Lab 04 · Encontre perfis de consumo
**Machine Learning na Prática · Dia 2 · Módulo 04: K-Means & Clustering**

Uma distribuidora de energia tem a medição de **300 unidades consumidoras** e quer criar tarifas e campanhas por perfil.
O problema: **ninguém disse quais perfis existem**. Não há coluna-alvo, não há rótulo. É aprendizado **não supervisionado**:
o algoritmo procura grupos de clientes parecidos entre si, e a interpretação fica com a gente.

| Etapa | Pergunta que ela responde | Ferramenta |
|---|---|---|
| 1. Explorar | que medidas descrevem cada cliente, e quanto cada uma varia? | `describe`, gráfico de dispersão |
| 2. Padronizar e agrupar | as medidas estão na mesma régua? como o K-Means forma os grupos? | `StandardScaler`, `KMeans` |
| 3. Escolher o K | quantos grupos os dados sustentam? | inércia (cotovelo) e silhouette |
| 4. Interpretar | o que cada grupo significa, e a escala mudou o resultado? | centroides, `groupby`, `crosstab` |

Procure as células marcadas com **`# TODO`** e substitua os `___`. Rode as células em ordem (`Shift + Enter`).
'''),
md('''
### Como cada etapa está organizada
Todas as etapas seguem o mesmo roteiro, para você saber sempre **por que** está rodando cada célula:

| | |
|---|---|
| **Objetivo** | o que queremos descobrir nesta etapa |
| **Ideia** | o conceito por trás, em poucas linhas |
| **Antes de rodar** | um palpite seu: o que você espera ver? |
| **Como ler** | o que significa cada parte da saída ou do gráfico |
| **Para pensar** | uma pergunta para conferir se a ideia ficou |

Fazer o palpite **antes** de rodar é o que transforma a saída em aprendizado: quando o resultado contraria o palpite, é ali que está a lição.

### Os conceitos de hoje, em uma tela
| Conceito | Em uma frase |
|---|---|
| **Cluster** | um grupo de pontos mais parecidos entre si do que com os de fora. “Parecido” = **perto**, numa distância. |
| **Centroide** | o “cliente médio” de um grupo: a média de cada coluna dentro dele. |
| **K-Means** | (1) escolha K e sorteie K centroides; (2) cada ponto vai para o centroide mais próximo; (3) cada centroide vira a média do seu grupo; (4) repita 2 e 3 até nada mudar. |
| **Inércia** | soma das distâncias² de cada ponto ao seu centroide. Quanto menor, mais compactos os grupos. **Sempre cai** quando K aumenta. |
| **Silhouette** | para cada ponto, compara a distância ao próprio grupo (*a*) com a distância ao grupo vizinho (*b*): $s = (b - a) / \\max(a, b)$. Vai de −1 a 1; perto de 1 = bem encaixado. |
| **Padronizar** | o K-Means mede distâncias, então uma coluna em centenas (kWh) “grita” mais alto que uma em dezenas (%). O `StandardScaler` coloca todas com média 0 e desvio 1. |

### Cola rápida
| Para… | use |
|---|---|
| padronizar | `StandardScaler().fit_transform(df)` |
| criar o modelo | `KMeans(n_clusters=4, n_init=10, random_state=42)` |
| treinar e já receber o grupo de cada linha | `km.fit_predict(X)` |
| centroides (na escala padronizada) | `km.cluster_centers_` |
| inércia do modelo treinado | `km.inertia_` |
| grupo de cada linha depois do `fit` | `km.labels_` |
| silhouette média | `silhouette_score(X, km.labels_)` |
| voltar à unidade original | `scaler.inverse_transform(...)` |
| média de cada coluna por grupo | `df.groupby('grupo').mean()` |
| cruzar dois agrupamentos | `pd.crosstab(a, b)` |
'''),
*INSTALAR,
md('## 0 · Preparação (célula pronta)'),
code('''
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA

pd.set_option('display.width', 120)
plt.rcParams['figure.figsize'] = (7, 4)
print('Tudo pronto!')
'''),
md('''
### O dataset: consumo de energia
Dados **sintéticos**, gerados aqui mesmo. Cada linha é uma unidade consumidora, com 4 medidas de um ano de faturas:

| coluna | significado | unidade |
|---|---|---|
| `consumo_kwh` | consumo médio por mês | kWh |
| `pct_noite` | parte do consumo entre 18h e 6h | % |
| `aumento_verao` | quanto o consumo sobe no verão em relação ao inverno | % |
| `pct_fim_semana` | parte do consumo no sábado e no domingo | % |

O gerador sabe de que perfil cada cliente veio, mas guarda essa informação em outro arquivo (`perfis_reais.csv`),
que **só abrimos no final**, para conferir. No mundo real esse arquivo não existe.
'''),
code(CONSUMO + '''

dados = gerar_dados()
dados.drop(columns='perfil_real').to_csv('consumo.csv', index=False)
dados[['perfil_real']].to_csv('perfis_reais.csv', index=False)
print('consumo.csv criado!')'''),
md('''
## 1 · Explorar
**Objetivo:** conhecer as medidas antes de agrupar. Todo agrupamento depende de **quais colunas** entram e de **como elas variam**.

**Ideia:** no dia 1, olhávamos os dados para escolher features e achar sujeira. Aqui há um motivo a mais: o K-Means vai **medir distâncias** entre clientes,
e a distância é feita com os números destas colunas, do jeito que estiverem.
'''),
code('''
# TODO: leia o arquivo 'consumo.csv'
df = pd.read_csv(⟦'consumo.csv'⟧)
df.head()
'''),
nota('''
- 4 colunas numéricas e **nenhuma coluna-alvo**: não há o que prever, só o que descobrir.
- Repare na ordem de grandeza: `consumo_kwh` está nas **centenas**; as outras três, nas **dezenas**.
'''),
md('''
**Como ler o `describe`:** a linha **`std`** (desvio-padrão) é o “tamanho típico” de uma diferença entre dois clientes naquela coluna.
Compare os `std` entre si: é isso que vai pesar na distância.
'''),
code('''
# TODO: estatísticas de cada coluna. Compare as linhas mean e std (desvio-padrão)
df.⟦describe⟧().round(1)
'''),
nota('''
- Desvio-padrão: `consumo_kwh` **237**, `pct_noite` 24,2, `aumento_verao` 17,7, `pct_fim_semana` 9,7.
- O consumo varia **≈ 24 vezes mais** que `pct_fim_semana` em números absolutos. Numa distância sem padronizar, uma diferença de 100 kWh pesa como 100 pontos percentuais de fim de semana, que nem existem.
- A mediana do consumo (223,5) fica bem abaixo da média (351,5): há um grupo de clientes que consome muito e puxa a média para cima. É a primeira pista de que há perfis diferentes.
'''),
md('''
### 1.1 Olhar com os olhos primeiro
Com só duas colunas, dá para desenhar cada cliente como um ponto. É o que o K-Means “vê”, só que ele enxerga as 4 colunas ao mesmo tempo.

**Antes de rodar:** quantos grupos você acha que vai enxergar?

**Como ler:** cada ponto é um cliente. Pontos próximos = clientes com hábitos parecidos **nestas duas medidas**. Uma “nuvem” separada das outras é um candidato a grupo.
'''),
code('''
plt.scatter(df['consumo_kwh'], df['pct_noite'], s=15, alpha=0.6)
plt.xlabel('consumo médio (kWh/mês)'); plt.ylabel('consumo à noite (%)')
plt.title('Cada ponto é uma unidade consumidora'); plt.show()
'''),
nota('''
- Dá para ver **4 nuvens**: consumo baixo com noite média (≈ 170 kWh, 50 %), consumo baixo com noite alta (≈ 120 kWh, 85 %), consumo alto com noite baixa (≈ 640 kWh, 17 %) e consumo alto com noite média-alta (≈ 520 kWh, 62 %).
- Repare nos eixos: o eixo x vai de 0 a 1 000; o y, de 0 a 100. **O gráfico estica cada eixo para caber**, então os olhos já estão “padronizando”. O K-Means, não: para ele, 100 kWh de distância valem 100 pontos de noite.
- Com 4 colunas não dá mais para desenhar. É por isso que precisamos de um algoritmo.
'''),
md('''
**Para pensar:** a figura sugere grupos. O que garante que não estamos vendo padrões onde não há? (Guarde a pergunta: a silhouette, na etapa 3, ajuda a responder.)
'''),
md('''
**Por que a escala importa?** O K-Means decide quem está perto de quem pela distância em linha reta:
$d = \\sqrt{(\\Delta\\,\\text{consumo})^2 + (\\Delta\\,\\text{noite})^2 + \\dots}$.
Se uma coluna tem números 10 vezes maiores, ela domina a soma e as outras quase não contam.
'''),
quadro('''
**Três clientes, só duas colunas:**

| cliente | consumo_kwh | pct_noite |
|---|---|---|
| A | 200 | 50 |
| B | 300 | 50 |
| C | 200 | 80 |

**Sem padronizar:** d(A, B) = √(100² + 0²) = **100** · d(A, C) = √(0² + 30²) = **30** → “C é mais parecido com A”.

**Padronizando** (dividindo cada diferença pelo desvio da coluna: 237 kWh e 24 %):
d(A, B) = 100 / 237 = **0,42** · d(A, C) = 30 / 24 = **1,25** → agora **B** é o mais parecido com A.

Para comentar:
- 100 kWh a mais é menos de meio desvio; 30 pontos de consumo noturno é mais de um desvio inteiro: **C tem um hábito bem diferente**.
- A conclusão inverteu só porque mudamos a régua. É isso que a etapa 4 vai mostrar com o K-Means.
'''),
md('''
## 2 · Padronizar e agrupar
### 2.1 Padronizar
**Objetivo:** colocar as 4 colunas na mesma régua, para que todas contem na distância.

**Ideia:** o `StandardScaler` calcula a média e o desvio de cada coluna e transforma cada valor em $z = (x - \\text{média}) / \\text{desvio}$:
“quantos desvios acima (ou abaixo) da média este cliente está”. Um cliente com z = +2 em `pct_noite` consome à noite bem mais que o típico; z = 0 é exatamente a média.

Aqui não precisamos de `train_test_split`: o objetivo é **descrever** estes 300 clientes.

**Como ler:** depois de padronizar, a linha `mean` deve dar 0 e a linha `std` deve dar 1 em **todas** as colunas.
'''),
code('''
scaler = StandardScaler()
# TODO: aprenda a média e o desvio de cada coluna E transforme os dados, num só comando
X = scaler.⟦fit_transform⟧(df)

pd.DataFrame(X, columns=df.columns).describe().loc[['mean', 'std']].round(2)
'''),
nota('''
- Depois de padronizar, **todas** as colunas têm média 0 e desvio 1: a mesma régua para todas. (O `-0.0` é só um número minúsculo, como −0,0000001, arredondado.)
- `X` agora é um array do NumPy (sem nomes de colunas). Por isso o `pd.DataFrame(X, columns=df.columns)` para enxergar.
- `scaler.mean_` e `scaler.scale_` guardam as médias e os desvios: vamos usá-los na etapa 4 para voltar à unidade original.
'''),
md('''
### 2.2 O K-Means por dentro, rodada a rodada
**Objetivo:** ver o algoritmo trabalhando antes de usar a versão pronta do Scikit-learn.

**Ideia:** a função abaixo é o K-Means escrito à mão, usando só `consumo_kwh` e `pct_noite` (padronizados) para dar para desenhar.
Em cada rodada ela faz os dois passos do slide:
1. **Atribuir:** calcula a distância² de cada cliente a cada centroide e manda o cliente para o **mais próximo** (`argmin` = “posição do menor valor”);
2. **Atualizar:** move cada centroide para a **média** dos clientes que ficaram com ele.

**Como ler:** cada painel é uma rodada. As cores são os grupos **daquela rodada**; o X preto é o centroide. O título mostra a **inércia**, que nunca pode subir.
'''),
code('''
def kmeans_passo_a_passo(P, k=4, rodadas=4, semente=1):
    """K-Means à mão, em 2 dimensões, desenhando cada rodada."""
    rng = np.random.default_rng(semente)
    C = P[rng.choice(len(P), k, replace=False)]          # 1. sorteia k clientes como centroides iniciais
    fig, eixos = plt.subplots(1, rodadas, figsize=(4 * rodadas, 3.6), sharex=True, sharey=True)
    for t, ax in enumerate(eixos):
        d2 = ((P[:, None, :] - C[None, :, :]) ** 2).sum(axis=2)   # distância² de cada ponto a cada centroide
        # TODO: cada ponto vai para o centroide mais próximo (a POSIÇÃO do menor valor de cada linha)
        grupo = d2.⟦argmin⟧(axis=1)
        inercia = d2.min(axis=1).sum()
        ax.scatter(P[:, 0], P[:, 1], c=grupo, cmap='tab10', vmin=0, vmax=9, s=12, alpha=0.7)
        ax.scatter(C[:, 0], C[:, 1], c='black', marker='X', s=180)
        ax.set_title(f'rodada {t} · inércia {inercia:.0f}')
        ax.set_xlabel('consumo (z)')
        # TODO: cada centroide vira a MÉDIA dos pontos do seu grupo
        C = np.array([P[grupo == j].⟦mean⟧(axis=0) if np.any(grupo == j) else C[j] for j in range(k)])
    eixos[0].set_ylabel('noite (z)')
    plt.tight_layout(); plt.show()

kmeans_passo_a_passo(X[:, :2])
'''),
nota('''
- Inércia por rodada: **314 → 128 → 58 → 51**. Na rodada 0, os centroides sorteados caíram mal e as cores cortam as nuvens; a cada rodada eles “escorregam” para o meio de uma nuvem.
- A inércia **só desce**: atribuir ao mais próximo nunca aumenta a distância de ninguém, e a média é o ponto que minimiza a soma das distâncias² do grupo.
- Depois de 4 ou 5 rodadas nada mais muda: o algoritmo **convergiu** (inércia final 50,9 nestas duas colunas).
'''),
md('''
**Antes de rodar:** e se o sorteio inicial fosse outro? Troque a semente para **7** e rode mais rodadas.
'''),
code('''
# TODO: rode com semente=7 e 6 rodadas. Compare a inércia final com a de antes (51)
kmeans_passo_a_passo(X[:, :2], rodadas=⟦6⟧, semente=⟦7⟧)
'''),
nota('''
- Com a semente 7, a inércia para em **≈ 144**, quase 3 vezes pior que 51, e **não melhora mais**: dois centroides dividem a mesma nuvem e outras duas nuvens ficam com um centroide só.
- Isso é um **mínimo local**: nenhum dos dois passos consegue sair dali sozinho.
- É exatamente por isso que o `KMeans` do Scikit-learn tem `n_init`: ele repete o algoritmo com vários sorteios e fica com a menor inércia.
'''),
md('''
### 2.3 K-Means de verdade, com as 4 colunas
Agora a versão do Scikit-learn, usando as **4** colunas padronizadas. Três parâmetros que você vai usar sempre:
- **`n_clusters`**: o K, quantos grupos procurar (o algoritmo **não** descobre isso sozinho);
- **`n_init=10`**: roda o algoritmo 10 vezes, com sorteios iniciais diferentes, e fica com a melhor (menor inércia). É a proteção contra o que você acabou de ver com a semente 7;
- **`random_state=42`**: fixa os sorteios para todo mundo obter o mesmo resultado.

**Como ler:** `grupos` traz um número por cliente; o `value_counts` diz quantos clientes caíram em cada grupo.
'''),
code('''
# TODO: crie o K-Means com 4 grupos
km = KMeans(n_clusters=⟦4⟧, n_init=10, random_state=42)

# TODO: treine e receba, numa só chamada, o número do grupo de cada cliente
grupos = km.⟦fit_predict⟧(X)

print(grupos[:10])
pd.Series(grupos).value_counts().sort_index()
'''),
nota('''
- `grupos` é um array com um número (0, 1, 2 ou 3) para cada um dos 300 clientes.
- Tamanhos: **103 · 61 · 77 · 59**. Os grupos não precisam ter o mesmo tamanho.
- Os números são **só etiquetas**: o grupo 0 não é “melhor” nem “primeiro” que o 3. Com outro `random_state`, os mesmos grupos poderiam receber outros números.
'''),
md('''
**Como ler os centroides padronizados:** cada linha é o “cliente médio” de um grupo, em **desvios em relação à média geral**.
Valores perto de 0 = típico; acima de +1 ou abaixo de −1 = o que **caracteriza** aquele grupo. Leia cada linha procurando os números grandes.
'''),
code('''
print(f'Inércia: {km.⟦inertia_⟧:.1f}')

# TODO: os centroides (um por grupo), ainda na escala padronizada
pd.DataFrame(km.⟦cluster_centers_⟧, columns=df.columns).round(2)
'''),
nota('''
- **Inércia = 149,9**: a soma das distâncias² de cada cliente ao centroide do seu grupo, em unidades padronizadas. Sozinho, o número não diz muito; ele serve para **comparar** valores de K (etapa 3).
- Cada linha é um centroide, lido em **desvios em relação à média**:
  - grupo 0: consumo **−0,74** e `pct_fim_semana` +0,66 → consome pouco, distribuído pela semana toda;
  - grupo 1: `pct_noite` **+1,42** e consumo **−1,00** → consome pouco e quase só à noite;
  - grupo 2: consumo **+1,23**, `pct_noite` **−1,37** e `pct_fim_semana` **−1,47** → consome muito, de dia e em dias úteis;
  - grupo 3: `aumento_verao` **+1,64** e consumo +0,72 → consome bastante e dispara no verão.
- Dá para interpretar, mas “+1,64 desvio” não é natural para quem decide. Na etapa 4 voltamos para kWh e %.
'''),
md('''
### 2.4 Por que `n_init=10`?
**Antes de rodar:** com **uma tentativa só** (`n_init=1`), a inércia vai dar sempre 149,9?

**Como ler:** cada linha é um sorteio inicial diferente (`random_state`) com uma única tentativa. Compare com os 149,9 do modelo acima.
'''),
code('''
for r in range(10):
    # TODO: uma única tentativa por modelo
    km1 = KMeans(n_clusters=4, n_init=⟦1⟧, random_state=r).fit(X)
    print(r, round(km1.inertia_, 1))
'''),
nota('''
- Com `random_state=0`, a tentativa única trava em **260,7**: um mínimo local, como a semente 7 da função feita à mão. Os outros 9 sorteios chegam a 149,9.
- `n_init=10` faz exatamente este `for` por dentro e fica com a menor inércia. Custa 10 vezes mais tempo, mas protege contra um sorteio ruim.
'''),
md('''
## 3 · Quantos grupos?
**Objetivo:** escolher o K com critério, e não no chute.

**Ideia:** testamos K de 2 a 8 e comparamos duas medidas que olham para coisas diferentes:

- **Inércia** (compactação): sempre cai quando K aumenta (com K = 300, cada cliente é o próprio centroide e a inércia é zero).
  Por isso não buscamos o menor valor, e sim o **cotovelo**: o ponto a partir do qual aumentar K quase não ajuda mais.
  A coluna `queda_%` mostra quanto a inércia caiu em relação ao K anterior.
- **Silhouette** (separação): média de $s = (b - a)/\\max(a, b)$ sobre todos os clientes. Ela **não** melhora sozinha com K: o maior valor é um bom candidato.

**Antes de rodar:** pelo gráfico da etapa 1, em que K você aposta?
'''),
quadro('''
**Silhouette de um cliente só.** Distância média dele aos colegas do próprio grupo: **a = 0,5**. Distância média aos clientes do grupo vizinho mais próximo: **b = 2,0**.

s = (2,0 − 0,5) / max(0,5 ; 2,0) = 1,5 / 2,0 = **0,75** → bem encaixado.

| a | b | s | leitura |
|---|---|---|---|
| 0,5 | 2,0 | **0,75** | perto dos colegas, longe dos vizinhos |
| 1,0 | 1,0 | **0** | na fronteira entre dois grupos |
| 2,0 | 0,5 | **−0,75** | estaria melhor no grupo vizinho |

A silhouette do modelo é a **média** de s sobre todos os pontos.
'''),
code('''
linhas = []
for k in range(2, 9):
    # TODO: K-Means com k grupos (mesmos n_init e random_state de antes)
    modelo = KMeans(n_clusters=⟦k⟧, n_init=10, random_state=42).fit(X)
    # TODO: silhouette média: precisa dos dados e do grupo de cada ponto
    sil = silhouette_score(⟦X⟧, ⟦modelo.labels_⟧)
    linhas.append({'K': k, 'inercia': modelo.inertia_, 'silhouette': sil})

tabela = pd.DataFrame(linhas).set_index('K')
tabela['queda_%'] = (-tabela['inercia'].pct_change() * 100)
tabela.round(3)
'''),
md('''
**Como ler os dois gráficos:**
- **Esquerda (inércia):** procure onde a curva **dobra**, deixando de despencar e passando a descer devagar. Esse “joelho” é o cotovelo.
- **Direita (silhouette):** procure o **pico**. Antes dele, grupos diferentes estão juntos; depois dele, grupos verdadeiros estão sendo cortados.
'''),
code('''
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.5))
ax1.plot(tabela.index, tabela['inercia'], 'o-')
ax1.set_xlabel('K'); ax1.set_ylabel('inércia'); ax1.set_title('Cotovelo: onde a queda perde força?')
ax2.plot(tabela.index, tabela['silhouette'], 'o-', color='tab:green')
ax2.set_xlabel('K'); ax2.set_ylabel('silhouette'); ax2.set_title('Silhouette: onde fica o pico?')
plt.tight_layout(); plt.show()
'''),
nota('''
| K | inércia | silhouette | queda |
|---|---|---|---|
| 2 | 620,6 | 0,508 | — |
| 3 | 274,2 | 0,600 | **56 %** |
| 4 | **149,9** | **0,616** | **45 %** |
| 5 | 135,9 | 0,506 | 9 % |
| 6 | 124,0 | 0,439 | 9 % |

- **Cotovelo em K = 4**: até 4, cada grupo a mais derruba a inércia pela metade; depois, só 9 % por grupo. O 5º grupo não encontra estrutura nova, só corta um grupo existente.
- **Silhouette máxima em K = 4** (0,616). As duas medidas concordam, o que nem sempre acontece.
- Silhouette entre 0,5 e 0,7 indica grupos razoavelmente separados.
'''),
md('''
**Para pensar:** se a inércia sempre cai, por que não escolher K = 8? E se o cotovelo apontasse 3 e a silhouette apontasse 4, quem decide?
'''),
nota('''
**Resposta esperada:** com K grande demais, os grupos ficam tão pequenos que deixam de ser “perfis”: viram quase clientes individuais, e ninguém cria 8 tarifas diferentes.
Quando as métricas discordam, decide o **uso**: quantos grupos a equipe consegue tratar de forma diferente, e se os grupos fazem sentido quando a gente os interpreta (etapa 4).
'''),
md('''
## 4 · Interpretar os grupos
**Objetivo:** transformar “grupo 0, 1, 2, 3” em perfis com nome, e conferir se a escala mudou o resultado.

**Ideia:** o algoritmo entrega **números**; o significado vem de olhar o que cada grupo tem de diferente. Para isso, os números precisam voltar à unidade de quem decide (kWh e %).

### 4.1 Centroides na unidade original
`scaler.inverse_transform` desfaz a padronização: $x = z \\times \\text{desvio} + \\text{média}$.
'''),
code('''
# TODO: volte os centroides para kWh e %
centroides = pd.DataFrame(scaler.⟦inverse_transform⟧(km.cluster_centers_), columns=df.columns)
centroides.round(1)
'''),
nota('''
| grupo | consumo (kWh) | noite (%) | verão (%) | fim de semana (%) |
|---|---|---|---|---|
| 0 | 177 | 48 | 18 | 33 |
| 1 | 114 | 85 | 6 | 26 |
| 2 | 642 | 17 | 29 | 12 |
| 3 | 523 | 62 | 55 | 34 |

- Agora os números falam a língua de quem decide: o grupo 2 consome **642 kWh** por mês e só **17 %** à noite.
- Um centroide é uma média: nenhum cliente precisa ser exatamente assim.
'''),
md('''
### 4.2 Perfil de cada grupo
Outra forma de chegar ao mesmo resultado, sem o `scaler`: colocar o grupo como coluna na tabela original e tirar a média por grupo.
'''),
code('''
df['grupo'] = grupos

# TODO: média de cada coluna por grupo
perfil = df.⟦groupby⟧('grupo').mean().round(1)
perfil['clientes'] = df['grupo'].value_counts()
perfil
'''),
nota('''
- Os valores **batem** com os centroides da 4.1: no K-Means, o centroide final é exatamente a média dos pontos do grupo.
- Nomes possíveis (a interpretação é nossa, não do algoritmo):
  - **0 · residencial básico** (103): consumo baixo e bem distribuído;
  - **1 · residencial com solar** (61): pouquíssima energia da rede, e quase toda à noite. De dia, os painéis abastecem a casa;
  - **2 · comércio diurno** (77): consumo alto, de dia e em dias úteis;
  - **3 · residencial climatizado** (59): consumo alto que **dispara no verão** (+55 %): ar-condicionado.
'''),
md('''
**Como ler:** o mesmo gráfico da etapa 1, agora pintado pelo grupo. O X é o centroide de cada grupo, já em kWh e %.
O gráfico só mostra 2 das 4 colunas: se dois grupos parecerem encostados aqui, eles podem estar separados em `aumento_verao` ou `pct_fim_semana`.
'''),
code('''
plt.scatter(df['consumo_kwh'], df['pct_noite'], c=df['grupo'], cmap='tab10', vmin=0, vmax=9, s=15, alpha=0.6)
plt.scatter(centroides['consumo_kwh'], centroides['pct_noite'], c='black', marker='X', s=200)
for g, linha in centroides.iterrows():
    plt.annotate(f'grupo {g}', (linha['consumo_kwh'], linha['pct_noite']), xytext=(8, 8), textcoords='offset points')
plt.xlabel('consumo médio (kWh/mês)'); plt.ylabel('consumo à noite (%)'); plt.show()
'''),
nota('''
- Cada nuvem da etapa 1 ganhou uma cor só: o K-Means encontrou as mesmas 4 nuvens que os olhos viram, mas usando também as outras duas colunas.
- Os X ficam no meio de cada nuvem, porque são a média dela.
'''),
md('''
**Para pensar:** dê um nome a cada grupo. Que ação a distribuidora poderia tomar para cada um? (ex.: tarifa por horário, campanha de eficiência no verão…)
'''),
md('''
### 4.3 E se não padronizássemos?
**Antes de rodar:** lembre do cálculo do quadro (A, B e C). O que você espera que aconteça com os grupos?

Mesmo K = 4, mesmo `random_state`, mas com os dados **crus** (`df` sem a coluna `grupo`).
`pd.crosstab` cruza os dois agrupamentos: cada célula conta quantos clientes caíram no grupo da linha (padronizado) **e** no da coluna (cru).
Se os dois agrupamentos concordassem, cada linha teria **um** número grande e zeros no resto.
'''),
code('''
cru = df.drop(columns='grupo')
# TODO: o mesmo K-Means, agora nos dados SEM padronizar
km_cru = KMeans(n_clusters=4, n_init=10, random_state=42).fit(⟦cru⟧)

print(pd.crosstab(df['grupo'], km_cru.labels_, rownames=['padronizado'], colnames=['cru']))
cru.groupby(km_cru.labels_).mean().round(1)
'''),
nota('''
- Sem padronização, **básico e solar (grupos 0 e 1) caem juntos** num único grupo cru: eles diferem em `pct_noite` (48 % × 85 %), mas têm consumo parecido, e só o consumo “grita”.
- Em troca, o **comércio é cortado em 3 grupos** (37 · 22 · 18) que só diferem no tamanho da conta, e a maior parte dos climatizados se mistura com um pedaço do comércio.
- Na média por grupo cru, cada grupo é uma **faixa de consumo** (152, 484, 639 e 803 kWh): o K-Means virou uma régua de kWh e ignorou os hábitos.
'''),
md('''
**Como ler:** os mesmos clientes, nas mesmas posições, pintados por dois agrupamentos. À esquerda, com padronização; à direita, sem.
Procure as **fronteiras**: elas seguem as nuvens ou cortam o gráfico em faixas?
(As cores de um painel não correspondem às do outro, porque os números dos grupos são etiquetas. Compare **quem ficou junto**, não a cor.)
'''),
code('''
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
ax1.scatter(cru['consumo_kwh'], cru['pct_noite'], c=df['grupo'], cmap='tab10', vmin=0, vmax=9, s=12)
ax1.set_title('com padronização'); ax1.set_xlabel('consumo (kWh)'); ax1.set_ylabel('noite (%)')
ax2.scatter(cru['consumo_kwh'], cru['pct_noite'], c=km_cru.labels_, cmap='tab10', vmin=0, vmax=9, s=12)
ax2.set_title('sem padronização'); ax2.set_xlabel('consumo (kWh)')
plt.tight_layout(); plt.show()
'''),
nota('''
- À direita, as fronteiras são **linhas verticais**: o K-Means cru só olha o consumo. A nuvem de cima à esquerda (solar) e a do meio à esquerda (básico) ficaram com a mesma cor.
- À esquerda, cada nuvem tem a sua cor, inclusive as duas de consumo baixo, que só se separam pela noite.
- Moral: o algoritmo é o mesmo; o que mudou foi a **régua**. Com distâncias (o KNN da semana passada, o K-Means de hoje), padronizar não é detalhe.
'''),
md('''
## 5 · Desafios extras (se sobrar tempo)
### 5.1 Espiar a resposta
Só porque os dados são sintéticos, sabemos o perfil verdadeiro de cada cliente. O K-Means acertou?
'''),
code('''
reais = pd.read_csv('perfis_reais.csv')['perfil_real']
# TODO: cruze o perfil real com o grupo encontrado
pd.crosstab(reais, ⟦df['grupo']⟧)
'''),
nota('''
- Com padronização, **298 de 300** clientes caíram no grupo do seu perfil verdadeiro. Os 2 “erros” são residências climatizadas com verão fraco, que foram parar no básico.
- O algoritmo nunca viu esses nomes: ele reencontrou os perfis só pelas distâncias.
'''),
md('''
### 5.2 PCA: as 4 colunas num gráfico só
**Ideia:** os gráficos acima mostram só 2 das 4 colunas. A PCA procura as direções de **maior variação** nos dados padronizados
e resume cada cliente em 2 números (PC1 e PC2), cada um uma **mistura** das 4 colunas. Assim dá para desenhar tudo de uma vez.
'''),
code('''
pca = PCA(n_components=2)
X2 = pca.fit_transform(X)
# TODO: quanto da variação total cada componente guarda?
print(pca.⟦explained_variance_ratio_⟧.round(3))
pd.DataFrame(pca.components_, columns=df.columns[:4], index=['PC1', 'PC2']).round(2)
'''),
nota('''
- PC1 guarda **57 %** da variação e PC2 **29 %**: com 2 números por cliente, ficamos com 87 % da informação das 4 colunas.
- PC1 opõe `consumo_kwh` (+0,61) e `aumento_verao` (+0,36) a `pct_noite` (−0,54) e `pct_fim_semana` (−0,46): valores altos = consumo grande, de dia e em dias úteis. É o eixo “comércio × residência”.
- PC2 é quase só `aumento_verao` (+0,76) e `pct_fim_semana` (+0,58): separa quem dispara no verão.
'''),
code('''
plt.scatter(X2[:, 0], X2[:, 1], c=df['grupo'], cmap='tab10', vmin=0, vmax=9, s=15, alpha=0.7)
plt.xlabel('PC1 (57 % da variação)'); plt.ylabel('PC2 (29 %)')
plt.title('As 4 colunas resumidas em 2'); plt.show()
'''),
nota('''
- Os 4 grupos aparecem como 4 nuvens bem separadas, mesmo com só 2 números por cliente.
- O comércio (verde) fica isolado à direita: PC1 alto = consumo grande, de dia. O climatizado (vermelho) sobe sozinho em PC2, o eixo do verão. Básico (azul) e solar (laranja) ficam à esquerda, lado a lado.
- Repare que nenhuma das 4 colunas originais, sozinha, separaria os 4 grupos tão bem: a PCA encontrou as **misturas** que separam.
'''),
md('''
### 5.3 DBSCAN: grupos por densidade
O DBSCAN não pede K: junta pontos que têm pelo menos `min_samples` vizinhos dentro de um raio `eps`. Quem fica isolado vira **ruído** (rótulo −1).
'''),
code('''
for eps in [0.3, 0.5, 0.8, 1.0]:
    # TODO: rode o DBSCAN com raio eps e pelo menos 5 vizinhos
    rot = DBSCAN(eps=⟦eps⟧, min_samples=5).fit_predict(X)
    print(f'eps = {eps}: {len(set(rot) - {-1})} grupos, {(rot == -1).sum()} pontos de ruído')
'''),
nota('''
| eps | grupos | ruído |
|---|---|---|
| 0,3 | 5 | **180** |
| 0,5 | 4 | 48 |
| 0,8 | 4 | 1 |
| 1,0 | **2** | 0 |

- Com raio pequeno, 180 dos 300 clientes viram ruído: quase ninguém tem 5 vizinhos tão perto.
- Com `eps = 0,8`, o DBSCAN encontra os **mesmos 4 grupos**, sem que ninguém tenha dito K = 4.
- Com `eps = 1,0`, o raio fica grande demais: os grupos vizinhos se encostam e se fundem em 2 (77 × 223), algo como comércio × residências.
- Ele troca a escolha do K pela escolha do `eps`, e funciona bem em formatos que o K-Means corta errado (luas, anéis).
'''),
md('''
## Resumo do método
| Passo | O que fizemos | O que pode dar errado |
|---|---|---|
| 1. Escolher as medidas | 4 hábitos de consumo | medidas irrelevantes viram ruído na distância |
| 2. Pôr na mesma régua | `StandardScaler` | sem isso, a coluna de números grandes decide sozinha (4.3) |
| 3. Agrupar | `KMeans` com `n_init=10` | um sorteio ruim trava num mínimo local (semente 7) |
| 4. Escolher o K | cotovelo + silhouette | K grande demais corta grupos verdadeiros |
| 5. Interpretar | centroides em kWh e %, `groupby` | grupos sem ação prática não servem para nada |

## Para discutir
1. O cluster é útil para uma decisão real, ou só visualmente convincente?
2. O K-Means **sempre** devolve K grupos, mesmo em dados sem estrutura nenhuma. Como saber se os grupos são reais?
3. Por que o KNN da semana passada e o K-Means de hoje precisam dos dados padronizados?
'''),
nota('''
**Pontos para a discussão:**
1. Um agrupamento é útil quando cada grupo leva a uma **ação diferente** (tarifa, campanha, manutenção). Quatro grupos bem separados que recebem o mesmo tratamento não servem para nada.
2. Olhando a silhouette (perto de 0 = sem estrutura), testando a estabilidade (outros `random_state`, outra amostra) e, principalmente, interpretando: os perfis fazem sentido para quem conhece o negócio?
3. Os dois decidem por **distância**. Sem padronizar, a coluna com números maiores manda e as outras quase não contam (etapa 4.3).
'''),
]

# ================================================================== LAB 06 (dia 2)
lab05 = [
md('''
# Lab 06 · Brinque com o próximo token
**Machine Learning na Prática · Dia 2 · Módulo 06: Modelos de Linguagem (LLMs)**

Um LLM não escreve a resposta inteira de uma vez: a cada passo ele dá uma **nota (logit)** para cada token possível,
transforma as notas em **probabilidades** com o softmax e **sorteia** o próximo token. Depois o token escolhido volta para o contexto e tudo se repete.

Neste lab você vai fazer essa última etapa com as próprias mãos, usando os mesmos números do slide **“O céu hoje está …”**.
Não há download nem modelo grande: só NumPy. O DistilGPT2 de verdade fica para o **extra**, e o lab funciona sem ele.

| Etapa | Pergunta que ela responde | Ferramenta |
|---|---|---|
| 1. Logits → probabilidades | como notas soltas viram uma distribuição que soma 1? | `np.exp`, softmax |
| 2. Temperatura | o que muda quando dividimos os logits por T? | `softmax(logits / T)` |
| 3. Amostrar | por que a mesma pergunta pode gerar respostas diferentes? | `rng.choice(..., p=probs)` |
| Extra | e num modelo de verdade? | DistilGPT2 (opcional) |

Procure as células marcadas com **`# TODO`** e substitua os `___`. Rode as células em ordem (`Shift + Enter`).
'''),
md('''
### Como cada etapa está organizada
| | |
|---|---|
| **Objetivo** | o que queremos descobrir nesta etapa |
| **Ideia** | o conceito por trás, em poucas linhas |
| **Antes de rodar** | um palpite seu: o que você espera ver? |
| **Como ler** | o que significa cada parte da saída ou do gráfico |
| **Para pensar** | uma pergunta para conferir se a ideia ficou |

### Os conceitos de hoje, em uma tela
| Conceito | Em uma frase |
|---|---|
| **Token** | o pedaço de texto que o modelo enxerga: uma palavra, parte de uma palavra ou um sinal. |
| **Logit** | a “nota” crua que o modelo dá a cada token candidato. Pode ser qualquer número, até negativo; só importa quem é maior. |
| **Softmax** | transforma logits em probabilidades: $p_i = e^{z_i} / \\sum_j e^{z_j}$. Todas ficam entre 0 e 1 e somam 1. |
| **Temperatura (T)** | divide os logits antes do softmax: $p_i = e^{z_i/T} / \\sum_j e^{z_j/T}$. T baixa concentra; T alta espalha. **Não retreina nada.** |
| **Amostrar** | sortear o próximo token de acordo com as probabilidades: o mais provável sai mais vezes, mas não sempre. |
| **Laço autorregressivo** | o token sorteado entra no contexto e o modelo prevê o próximo, de novo e de novo. |

### Cola rápida
| Para… | use |
|---|---|
| exponencial de cada elemento | `np.exp(z)` |
| soma de um array | `z.sum()` |
| gerador de números aleatórios com semente | `rng = np.random.default_rng(42)` |
| sortear com probabilidades | `rng.choice(tokens, size=10, p=probs)` |
| contar quantas vezes cada valor saiu | `pd.Series(amostras).value_counts()` |
'''),
md('## 0 · Preparação (célula pronta)'),
code('''
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option('display.width', 120)
plt.rcParams['figure.figsize'] = (7, 3.5)

# Os mesmos números do slide “O céu hoje está …” (ilustrativos: não vêm de um LLM real)
contexto = 'O céu hoje está'
tokens = np.array(['azul', 'nublado', 'limpo', 'escuro', 'lindo', 'cinza'])
logits = np.array([3.0, 2.4, 1.6, 1.0, 0.6, 0.3])

pd.DataFrame({'token': tokens, 'logit': logits})
'''),
nota('''
- São as notas que um modelo daria a 6 candidatos para continuar “O céu hoje está …”. Um LLM real dá uma nota para **cada token do vocabulário** (dezenas de milhares), mas a conta é a mesma.
- Os logits **não** somam 1 e não são probabilidades: são só notas. `azul` (3,0) é o favorito; `cinza` (0,3), o menos cotado.
'''),
md('''
## 1 · Logits → softmax → probabilidades
**Objetivo:** transformar as notas em probabilidades.

**Ideia:** o softmax faz duas coisas: (1) passa cada logit pela **exponencial**, $e^{z}$, que deixa tudo positivo e aumenta a distância entre os maiores; (2) **divide pela soma**, para o total dar 1.
É o mesmo softmax que fecha a CNN do módulo 05, quando ela dá a probabilidade de cada classe.

**Antes de rodar:** `azul` tem logit 3,0 e `nublado` 2,4. Você acha que a probabilidade de `azul` vai ser só um pouco maior, ou bem maior?
'''),
quadro('''
**Softmax com só três tokens** (logits 3,0 · 2,4 · 1,6):

| token | z | e^z | p = e^z / soma |
|---|---|---|---|
| azul | 3,0 | 20,1 | 20,1 / 36,1 = **0,56** |
| nublado | 2,4 | 11,0 | 11,0 / 36,1 = **0,30** |
| limpo | 1,6 | 5,0 | 5,0 / 36,1 = **0,14** |
| **soma** | | **36,1** | **1,00** |

- A diferença de logit entre azul e nublado é só 0,6, mas a exponencial transforma isso em quase **o dobro** de probabilidade (e^0,6 ≈ 1,8).
- Somar uma constante a todos os logits não muda nada (ela cancela na divisão). Por isso importam as **diferenças entre os logits**.
'''),
code('''
def softmax(z):
    z = z - np.max(z)  # evita estouro numérico
    # TODO: exponencial de cada logit
    e = ⟦np.exp(z)⟧
    # TODO: divida pela soma, para as probabilidades somarem 1
    return e / ⟦e.sum()⟧

probs = softmax(logits)
print('soma:', probs.sum().round(3))
pd.DataFrame({'token': tokens, 'logit': logits, 'probabilidade': probs.round(3)})
'''),
nota('''
| token | logit | probabilidade |
|---|---|---|
| azul | 3,0 | **0,479** |
| nublado | 2,4 | 0,263 |
| limpo | 1,6 | 0,118 |
| escuro | 1,0 | 0,065 |
| lindo | 0,6 | 0,043 |
| cinza | 0,3 | 0,032 |

- A soma dá **1,0**: agora é uma distribuição de probabilidade.
- `azul` fica com quase metade (48 %), mas **não** com tudo: em mais da metade das vezes o modelo diria outra coisa, se sorteasse.
- A ordem é a mesma dos logits: o softmax não troca ninguém de lugar, transforma as diferenças em probabilidades.
'''),
md('''
**Como ler:** cada barra é a chance de aquele token ser o próximo. É o gráfico de barras do slide, agora calculado por você.
'''),
code('''
plt.barh(tokens[::-1], probs[::-1], color='tab:purple')
plt.xlabel('probabilidade'); plt.title(f'“{contexto} …”')
plt.xlim(0, 1); plt.show()
'''),
md('''
**Para pensar:** por que não usar os logits direto, dividindo cada um pela soma (3,0 / 8,9…)? Pense num logit negativo.
'''),
nota('''
**Resposta esperada:** logits podem ser negativos (ou a soma pode dar zero), e aí a divisão daria “probabilidade negativa”, que não existe.
A exponencial garante que tudo fique positivo e ainda **premia** os maiores logits.
'''),
md('''
## 2 · Temperatura
**Objetivo:** ver como a temperatura muda a distribuição **sem mudar o modelo**.

**Ideia:** antes do softmax, dividimos todos os logits por T.
- **T < 1** (ex.: 0,2): os logits ficam mais afastados → o favorito “engole” quase tudo. Respostas **previsíveis**.
- **T = 1**: a distribuição original do modelo.
- **T > 1** (ex.: 2): os logits ficam mais próximos → a probabilidade se **espalha** entre os candidatos. Respostas mais **variadas**.

**Antes de rodar:** com T = 0,2, qual será a probabilidade de `azul`? E com T = 2?
'''),
code('''
def softmax_T(z, T=1.0):
    # TODO: divida os logits pela temperatura antes do softmax
    return softmax(⟦z / T⟧)

tabela = pd.DataFrame({f'T = {T}': softmax_T(logits, T) for T in [0.2, 0.5, 1.0, 2.0]}, index=tokens)
tabela.round(3)
'''),
nota('''
| token | T = 0,2 | T = 0,5 | T = 1 | T = 2 |
|---|---|---|---|---|
| azul | **0,952** | 0,718 | 0,479 | 0,316 |
| nublado | 0,047 | 0,216 | 0,263 | 0,234 |
| limpo | 0,001 | 0,044 | 0,118 | 0,157 |
| escuro | 0,000 | 0,013 | 0,065 | 0,116 |
| lindo | 0,000 | 0,006 | 0,043 | 0,095 |
| cinza | 0,000 | 0,003 | 0,032 | 0,082 |

- Com **T = 0,2**, `azul` fica com **95 %**: quase sempre o mesmo token. No limite T → 0, é sempre o maior logit (escolha “gulosa”).
- Com **T = 2**, `azul` cai para 32 % e até `cinza` sobe de 3 % para 8 %.
- Em todas as colunas a **ordem** é a mesma: a temperatura muda a concentração, não o ranking. E nenhum peso do modelo foi alterado.
'''),
md('''
**Como ler:** cada grupo de barras é um token; cada cor, uma temperatura. Compare a altura de `azul` entre as cores, e depois a de `cinza`.
'''),
code('''
tabela.plot.bar(rot=0, figsize=(9, 3.5), colormap='viridis')
plt.ylabel('probabilidade'); plt.title('Mesmos logits, temperaturas diferentes'); plt.show()
'''),
md('''
**Para pensar:** temperatura baixa deixa a resposta mais **previsível**. Isso a torna mais **verdadeira**?
'''),
nota('''
**Resposta esperada:** não. A temperatura só escolhe com mais ou menos ousadia **entre as opções que o modelo já pontuou**.
Se o modelo dá nota alta a uma informação errada, T baixa vai repetir o erro com confiança. Mais variedade ≠ mais verdade, e menos variedade também não.
Para reduzir alucinações: dar fontes (RAG), pedir citações verificáveis, usar ferramentas e revisar.
'''),
md('''
## 3 · Amostrar com semente fixa
**Objetivo:** sortear tokens como um LLM faz, e entender por que a resposta muda de uma vez para outra.

**Ideia:** `rng.choice(tokens, p=probs)` sorteia um token, e cada um tem a chance indicada em `probs`.
A **semente** (`seed`) fixa a sequência de sorteios: mesma semente → mesmos sorteios. É o mesmo papel do `random_state` do dia 1.

**Como ler:** cada linha mostra 10 sorteios do próximo token para “O céu hoje está …”, numa temperatura.
'''),
code('''
rng = np.random.default_rng(42)
for T in [0.2, 1.0, 2.0]:
    # TODO: sorteie 10 tokens usando as probabilidades com temperatura T
    amostras = rng.choice(tokens, size=10, p=⟦softmax_T(logits, T)⟧)
    print(f'T = {T}:', ' · '.join(amostras))
'''),
nota('''
- Com **T = 0,2**: 9 vezes `azul` e 1 vez `nublado`. A resposta fica repetitiva e previsível.
- Com **T = 1**: `azul` 4 vezes, `nublado` 3, `limpo` 2 e até um `lindo`.
- Com **T = 2**: `azul` só 3 vezes; aparecem `escuro` (2), `cinza`, `lindo`… Os menos prováveis ganham espaço.
- Rode a célula de novo: como `rng` é criado **dentro** da célula com a mesma semente, a saída se repete idêntica. Troque 42 por outro número e os sorteios mudam.
'''),
md('''
### 3.1 O sorteio respeita as probabilidades?
**Antes de rodar:** se sortearmos **1 000** vezes com T = 1, em quantas sairá `azul`?
'''),
code('''
rng = np.random.default_rng(0)
# TODO: 1000 sorteios com T = 1
mil = rng.choice(tokens, size=⟦1000⟧, p=softmax_T(logits, 1.0))

comparacao = pd.DataFrame({'esperado': softmax_T(logits, 1.0),
                           'observado': pd.Series(mil).value_counts(normalize=True).reindex(tokens).fillna(0)},
                          index=tokens)
comparacao.round(3)
'''),
nota('''
- Com 1 000 sorteios, a frequência observada fica **perto** da probabilidade: `azul` sai em 45 % (esperado 48 %), `nublado` em 27 % (esperado 26 %), `cinza` em 3,4 % (esperado 3,2 %). Com só 10 sorteios, o acaso pesa muito mais.
- É por isso que o mesmo prompt gera respostas diferentes: cada token é um sorteio, e uma resposta tem **centenas** de tokens.
'''),
md('''
### 3.2 O laço autorregressivo
**Ideia:** um LLM repete o sorteio token por token: o token escolhido entra no contexto e muda as notas do próximo passo.
A tabela `proximos` faz o papel do modelo: para cada última palavra, diz os candidatos e os logits (também ilustrativos).
Um modelo de verdade olha **o contexto inteiro** (atenção), não só a última palavra; aqui simplificamos para caber numa célula.

**Como ler:** cada linha é uma frase gerada a partir de “O céu hoje está”, com uma semente diferente.
'''),
code('''
proximos = {
    'está':    (['azul', 'nublado', 'limpo', 'escuro'], [3.0, 2.4, 1.6, 1.0]),
    'azul':    (['e', '.', ','],                         [2.0, 1.6, 1.0]),
    'nublado': (['e', '.', ','],                         [1.8, 1.7, 1.0]),
    'limpo':   (['e', '.'],                              [1.5, 1.8]),
    'escuro':  (['e', '.'],                              [2.0, 1.2]),
    ',':       (['sem', 'com', 'muito'],                 [2.0, 1.8, 1.0]),
    'e':       (['sem', 'com', 'muito'],                 [2.0, 1.8, 1.0]),
    'sem':     (['nuvens', 'vento', 'chuva'],            [3.0, 1.6, 1.4]),
    'com':     (['sol', 'vento', 'chuva', 'nuvens'],     [2.2, 1.8, 1.7, 1.2]),
    'muito':   (['quente', 'frio', 'bonito'],            [2.2, 1.4, 1.6]),
}

def gerar(T=1.0, semente=0, max_tokens=8):
    rng = np.random.default_rng(semente)
    frase = contexto.split()
    for _ in range(max_tokens):
        if frase[-1] not in proximos:          # chegou num token sem continuação: fim
            break
        candidatos, z = proximos[frase[-1]]
        # TODO: sorteie o próximo token entre os candidatos, com temperatura T
        prox = rng.choice(candidatos, p=⟦softmax_T(np.array(z), T)⟧)
        # TODO: o token sorteado volta para o contexto
        frase.⟦append⟧(prox)
        if prox == '.':
            break
    return ' '.join(frase).replace(' ,', ',').replace(' .', '.')

for s in range(5):
    print(f'semente {s}:', gerar(T=1.0, semente=s))
'''),
nota('''
- Cada semente gera uma frase diferente a partir do **mesmo** contexto: “… azul, sem chuva”, “… azul e com sol”, “… escuro e muito quente”…
- Repare no laço: a palavra sorteada vira a “última palavra” e decide os candidatos do passo seguinte. É o ciclo do slide “O Transformer transforma contexto em previsão”.
- A semente 0 gera **“O céu hoje está nublado e sem nuvens”**: cada passo é plausível, mas a frase se contradiz, porque este “modelo” só olha a última palavra. A **atenção** de um Transformer existe justamente para olhar o contexto inteiro (e, mesmo assim, plausível não é verdadeiro).
'''),
code('''
# TODO: agora com temperatura bem baixa (ex.: 0.1). As 5 frases mudam?
for s in range(5):
    print(f'semente {s}:', gerar(T=⟦0.1⟧, semente=s))
'''),
nota('''
- Com T = 0,1, 4 das 5 sementes dão **a mesma frase**, “O céu hoje está azul e sem nuvens”, e a quinta só troca o final (“… e com sol”). Em cada passo o maior logit domina.
- Isso responde à pergunta do lab: a resposta varia porque **cada token é sorteado**. Com temperatura baixa ou semente fixa, a resposta fica reproduzível.
'''),
md('''
**Para pensar:** por que a mesma pergunta, feita duas vezes ao mesmo chatbot, pode gerar respostas diferentes? O que o serviço poderia fazer para a resposta ser sempre a mesma?
'''),
nota('''
**Resposta esperada:** porque a resposta é gerada por **amostragem**, token por token: cada passo é um sorteio, e um token diferente no começo muda todo o resto (o contexto muda).
Para repetir a resposta: temperatura perto de 0 (escolha gulosa) e/ou semente fixa. Mesmo assim, versões diferentes do modelo ou do prompt mudam o resultado.
'''),
md('''
## Extra · Um modelo de verdade: DistilGPT2 (opcional)
O **DistilGPT2** é uma versão pequena (≈ 82 milhões de parâmetros) do GPT-2, treinada em inglês. As células abaixo baixam o modelo (≈ 350 MB).
**Se o download falhar ou demorar, pule:** nada do que veio antes depende disto.

**Ideia:** é exatamente o que você fez, só que com logits **de verdade**: o modelo dá uma nota para cada um dos 50 257 tokens do vocabulário.
'''),
code('''
try:
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    tok = AutoTokenizer.from_pretrained('distilgpt2')
    gpt = AutoModelForCausalLM.from_pretrained('distilgpt2')
    gpt.eval()
    TEM_GPT = True
    print('DistilGPT2 carregado!')
except Exception as erro:
    TEM_GPT = False
    print('Sem DistilGPT2 agora (tudo bem, o resto do lab não depende dele):', type(erro).__name__)
'''),
md('''
### Como o modelo corta o texto em tokens
**Como ler:** cada item é um token; o `Ġ` marca um espaço antes da palavra. Compare a frase em inglês com a em português:
o GPT-2 foi treinado quase só em inglês, então corta o português em **muito mais** pedaços.
'''),
code('''
if TEM_GPT:
    for frase in ['The sky today is', 'O céu hoje está']:
        pedacos = tok.tokenize(frase)
        print(f'{len(pedacos)} tokens:', pedacos, '→ IDs', tok.encode(frase))
'''),
nota('''
- “The sky today is” vira **4 tokens**, um por palavra: `['The', 'Ġsky', 'Ġtoday', 'Ġis']`.
- “O céu hoje está” vira **8**: `['O', 'Ġc', 'Ã©', 'u', 'Ġho', 'je', 'Ġest', 'Ã¡']`. O “é” e o “á” viram pedaços de bytes (`Ã©`, `Ã¡`) e “hoje” é cortado em dois.
- Cada modelo tem seu tokenizador, e ele reflete a língua dos dados de treino. Em português, o mesmo texto custa o dobro de tokens neste modelo (e o preço de uma API é por token).
'''),
md('''
### Os logits reais do próximo token
**Antes de rodar:** quais palavras você espera depois de “The sky today is”?
'''),
code('''
if TEM_GPT:
    ids = tok('The sky today is', return_tensors='pt')
    with torch.no_grad():
        z_real = gpt(**ids).logits[0, -1].numpy()     # um logit para cada token do vocabulário
    print('logits no vocabulário:', z_real.shape)

    top = np.argsort(z_real)[::-1][:8]                 # os 8 maiores logits
    cand = [tok.decode([i]) for i in top]
    # TODO: use a SUA função softmax_T nos logits do vocabulário inteiro (T = 1)
    p_real = ⟦softmax_T(z_real, 1.0)⟧
    display(pd.DataFrame({'token': cand, 'logit': z_real[top].astype(float).round(2), 'probabilidade': p_real[top].round(3)}))
'''),
nota('''
- O vetor de logits tem **50 257** posições: uma por token do vocabulário do GPT-2.
- O topo: “ the” (**0,091**), “ a” (0,080), “ full” (0,033), “ clear” (0,024), “ so”, “ falling”, “ bright”, “ filled”. Bem menos concentrado que o nosso exemplo de 6 tokens: a probabilidade se espalha por milhares de opções.
- Repare que os logits são **negativos** (≈ −64 a −66). A função softmax já subtrai o maior logit para evitar estouro numérico, sem mudar as probabilidades.
- Os números podem variar um pouco conforme a versão das bibliotecas.
'''),
md('''
### Gerar texto com temperaturas diferentes
`generate` faz o laço autorregressivo da etapa 3.2 por você: sorteia, acrescenta, repete.
'''),
code('''
if TEM_GPT:
    for T in [0.3, 1.0, 1.8]:
        torch.manual_seed(42)                                # semente fixa: a mesma saída a cada execução
        saida = gpt.generate(**ids, do_sample=True, temperature=T, max_new_tokens=15,
                             pad_token_id=tok.eos_token_id)
        print(f'T = {T}:', tok.decode(saida[0]))
'''),
nota('''
Saída obtida (pode variar com a versão das bibliotecas):
- **T = 0,3:** “The sky today is a blue sky. It’s the sky that is the sky that…”: previsível e **repetitivo**, o modelo entra em laço.
- **T = 1,0:** “The sky today is more than 300 meters below the earth, more than 200,000 feet low…”: gramatical, mas sem sentido nenhum.
- **T = 1,8:** “The sky today is more lit,” a spokeswoman told AFP.”: uma citação **inventada**, atribuída a uma agência de notícias.
- O texto **soa** como inglês, mas o modelo não sabe como está o céu hoje: é texto plausível, não verificado. A citação falsa da AFP é um exemplo direto do slide “Plausível não é verdadeiro”.
'''),
md('''
## Resumo
| Passo | O que fizemos | Onde isso aparece num LLM |
|---|---|---|
| 1. Softmax | logits → probabilidades que somam 1 | última camada, a cada token gerado |
| 2. Temperatura | dividir os logits por T | um controle de quem usa o modelo, sem retreinar |
| 3. Amostrar | sortear com `p = probs` e semente | por que respostas variam (e como fixá-las) |
| 3.2 Laço | o token sorteado volta para o contexto | geração autorregressiva, token por token |

## Para discutir
1. Por que a mesma pergunta pode gerar respostas diferentes?
2. Temperatura baixa resolve alucinação? O que resolve melhor?
3. Onde estão, neste lab, as ideias do dia 1 (dados, perda, gradiente) e as do K-Means e do KNN?
'''),
nota('''
**Pontos para a discussão:**
1. Cada token é **sorteado** da distribuição do softmax; um token diferente no início muda o contexto e, com ele, todo o resto. Temperatura e semente controlam essa variação.
2. Não: T baixa só deixa o modelo mais previsível, inclusive quando ele está errado. Ajuda mais dar fontes (RAG), pedir citações verificáveis, usar ferramentas e revisar.
3. Os logits saem de uma rede treinada com **perda + descida do gradiente** sobre muito texto (os dados). Os embeddings de cada token são vetores onde **vizinhos** (KNN) têm sentidos parecidos e podem ser **agrupados** (K-Means), como vimos nos slides.
'''),
]

# ================================================================== LAB 05 (dia 2)
labvisao = [
md("# Lab 05 · Como uma CNN enxerga?\n**Machine Learning na Prática · Dia 2 · Módulo 05: Visão Computacional**\n\nVamos reconhecer dígitos manuscritos (0 a 9). O dataset Digits do scikit-learn contém 1.797 imagens reais de 8 × 8 pixels em tons de cinza. Já vem com a biblioteca, sem download.\n\nPrimeiro calcularemos convolução, ReLU e pooling com NumPy. Como extra guiado, uma CNN pequena aprende filtros com os próprios dados. Não é necessário GPU. A parte principal independe de PyTorch.\n\nPreencha somente os `___` e execute as células na ordem."),
md("## 1 · Uma imagem é uma matriz de números\nCada número é a intensidade de um pixel: de 0 a 16 neste dataset. Dividimos por 16 para obter intensidades entre 0 e 1 (constante conhecida, não estatística do teste)."),
code("import numpy as np\nimport matplotlib.pyplot as plt\nfrom sklearn.datasets import load_digits\n\ndigits = load_digits()\nX = digits.images / 16.0\ny = digits.target\n\nprint('Imagens:', X.shape, '| Rótulos:', y.shape)\ni = 0\nimg = X[i]\nprint('Imagem:', img.shape, '| Rótulo:', y[i])\nplt.imshow(img, cmap='gray', vmin=0, vmax=1)\nplt.colorbar()\nplt.show()"),
md("X tem shape (1797, 8, 8): número de imagens, altura e largura. Para usar a imagem como dados tabulares, transforme-a em um vetor de 64 números. Complete o reshape."),
code("# TODO: achatar uma imagem\nvetor = img.reshape(⟦-1⟧)\nprint(vetor.shape)\nprint(vetor)"),
nota("reshape(-1) infere o comprimento, que é 64. Uma CNN preserva a estrutura espacial nas convoluções em vez de começar achatando a imagem."),
md("## 2 · Convolução: uma janela de 3 × 3\nUm filtro percorre a imagem. Em cada posição, multiplica os 9 pixels pelos 9 pesos do filtro e soma. Sem padding, uma imagem 8 × 8 vira um mapa 6 × 6. Tecnicamente a operação é correlação cruzada, chamada de convolução nas CNNs.\n\nO laço já está pronto. Complete a soma dos produtos elemento a elemento."),
code("def convolucao(imagem, filtro):\n    h, w = imagem.shape\n    kh, kw = filtro.shape\n    mapa = np.zeros((h - kh + 1, w - kw + 1))\n    for i in range(mapa.shape[0]):\n        for j in range(mapa.shape[1]):\n            janela = imagem[i:i+kh, j:j+kw]\n            # TODO: multiplicar janela e filtro e somar\n            mapa[i, j] = ⟦np.sum(janela * filtro)⟧\n    return mapa\n\nvertical = np.array([[-1, 0, 1],\n                     [-1, 0, 1],\n                     [-1, 0, 1]])\nhorizontal = vertical.T\nmapa_v = convolucao(img, vertical)\nmapa_h = convolucao(img, horizontal)\n\nfig, ax = plt.subplots(1, 3, figsize=(9, 3))\nfor a, m, titulo in zip(ax, [img, mapa_v, mapa_h],\n                        ['Original', 'Bordas verticais', 'Bordas horizontais']):\n    a.imshow(m, cmap='gray' if titulo == 'Original' else 'coolwarm')\n    a.set_title(titulo)\n    a.axis('off')\nplt.show()\nprint(mapa_v.shape)"),
nota("np.sum(janela * filtro) multiplica elemento a elemento e soma. O mapa tem shape (6, 6). O sinal e a intensidade representam a resposta do filtro, não uma probabilidade. Troque i na etapa 1 e execute novamente para comparar."),
md("## 3 · ReLU e max pooling\nReLU troca valores negativos por zero. Max pooling escolhe o maior valor de cada janela 2 × 2, com passo 2. O mapa 6 × 6 vira 3 × 3. Complete as duas operações."),
code("# TODO: ReLU = máximo entre o valor e zero\nativacao = ⟦np.maximum(mapa_v, 0)⟧\n\ndef max_pooling(mapa):\n    h, w = mapa.shape\n    saida = np.zeros((h // 2, w // 2))\n    for i in range(h // 2):\n        for j in range(w // 2):\n            bloco = mapa[2*i:2*i+2, 2*j:2*j+2]\n            # TODO: maior valor do bloco\n            saida[i, j] = ⟦bloco.max()⟧\n    return saida\n\nreduzido = max_pooling(ativacao)\nfig, ax = plt.subplots(1, 3, figsize=(9, 3))\nfor a, m, titulo in zip(ax, [mapa_v, ativacao, reduzido],\n                        ['Convolução (6×6)', 'ReLU (6×6)', 'Pooling (3×3)']):\n    a.imshow(m, cmap='viridis')\n    a.set_title(titulo)\n    a.axis('off')\nplt.show()\nprint('Shapes:', mapa_v.shape, ativacao.shape, reduzido.shape)"),
nota("ReLU mantém o shape e zera respostas negativas. Pooling reduz as dimensões e retém a resposta mais forte em cada região. Os filtros acima são fixos e escolhidos por nós, não aprendidos."),
md("## 4 · CNN de verdade (extra guiado)\nSe houver tempo e PyTorch estiver disponível, execute as próximas células. A CNN aprende os filtros. A arquitetura usa 8 filtros 3 × 3, ReLU, pooling, achatamento e uma camada densa com 10 logits.\n\nO loop de treinamento já está pronto. Complete os três componentes da arquitetura. O teste não participa do treino. CrossEntropyLoss recebe logits diretamente (não aplique softmax antes dela)."),
code("import torch\nfrom torch import nn\nfrom sklearn.model_selection import train_test_split\nfrom torch.utils.data import TensorDataset, DataLoader\n\ntorch.manual_seed(42)\ntorch.set_num_threads(2)\nX_tr, X_te, y_tr, y_te = train_test_split(\n    X, y, test_size=0.25, random_state=42, stratify=y)\n# PyTorch: (batch, canais, altura, largura)\nxtr = torch.tensor(X_tr[:, None, :, :], dtype=torch.float32)\nxte = torch.tensor(X_te[:, None, :, :], dtype=torch.float32)\nytr = torch.tensor(y_tr, dtype=torch.long)\nyte = torch.tensor(y_te, dtype=torch.long)\nloader = DataLoader(TensorDataset(xtr, ytr), batch_size=64, shuffle=True)\n\nmodelo = nn.Sequential(\n    nn.Conv2d(1, 8, kernel_size=⟦3⟧),  # (N, 8, 6, 6)\n    nn.⟦ReLU⟧(),\n    nn.MaxPool2d(⟦2⟧),                  # (N, 8, 3, 3)\n    nn.Flatten(),                       # (N, 72)\n    nn.Linear(8 * 3 * 3, 10)             # (N, 10)\n)\nprint(modelo)\nprint('Logits de duas imagens:', modelo(xtr[:2]).shape)"),
code("# Treinamento pronto: previsão -> perda -> gradientes -> atualização\notimizador = torch.optim.Adam(modelo.parameters(), lr=0.01)\ncriterio = nn.CrossEntropyLoss()\nmodelo.train()\nfor epoca in range(5):\n    perdas = []\n    for xb, yb in loader:\n        otimizador.zero_grad()\n        logits = modelo(xb)\n        perda = criterio(logits, yb)\n        perda.backward()\n        otimizador.step()\n        perdas.append(perda.item())\n    print(f'Época {epoca + 1}: loss = {np.mean(perdas):.3f}')"),
code("# Avaliação final: somente agora usamos o teste\nmodelo.eval()\nwith torch.no_grad():\n    logits = modelo(xte)\n    pred = logits.argmax(dim=1)\n    probs = logits.softmax(dim=1)\n    print('Acurácia:', (pred == yte).float().mean().item())\n    print('Probabilidades da primeira imagem:', probs[0].numpy().round(2))\n    print('Real:', yte[0].item(), '| Previsto:', pred[0].item())\nplt.imshow(X_te[0], cmap='gray')\nplt.title(f'Real: {y_te[0]} | Previsto: {pred[0].item()}')\nplt.show()"),
nota("Conv2d recebe 1 canal e aprende 8 filtros. ReLU e pooling repetem as operações manuais para cada filtro. Flatten gera 72 entradas; Linear produz 10 logits. A loss deve diminuir em geral; valores exatos podem variar por versão do PyTorch. argmax seleciona a classe de maior logit; softmax transforma logits em probabilidades, ponte para o Lab 06."),
md("## Para discutir\n1. Qual a diferença entre pixel e resposta de um filtro?\n2. O que muda ao trocar um filtro vertical por um horizontal?\n3. Por que ReLU e pooling não são a mesma operação?\n4. Na CNN, quem aprende os filtros? Por que a saída tem 10 números?\n5. Como os 10 logits viram probabilidades? Vamos explorar isso no Lab 06."),
nota("1. Pixel é intensidade de entrada; resposta é soma ponderada local. 2. Muda a orientação das bordas detectadas. 3. ReLU altera valores; pooling reduz o mapa. 4. Os pesos são aprendidos por retropropagação e otimizador; há 10 classes. 5. Softmax normaliza as exponenciais dos logits.")
]

# ================================================================== DESAFIO 07 (dia 2)
lab07 = [
md('''
# Desafio 07 · Sua missão: construir um modelo
**Machine Learning na Prática · Dia 2 · Módulo 07: Desafio Final**

Hora de juntar tudo dos dois dias. Vocês recebem um dataset novo e vão construir um modelo,
avaliá-lo com honestidade e **interpretar** o que ele aprendeu. A entrega é este notebook preenchido, com as respostas escritas da etapa 4.

**O problema:** o **Wine Dataset** traz a análise química de **178 vinhos** da mesma região da Itália, feitos com **3 cultivares** (variedades de uva) diferentes.
Cada vinho tem **13 medidas** de laboratório (teor alcoólico, flavonoides, intensidade de cor, prolina…).
A missão é descobrir a cultivar de um vinho novo só pela química.

| Etapa | O que entregar |
|---|---|
| 1. Explorar | features, alvo e classes; quanto cada coluna varia |
| 2. Separar e montar | treino/teste estratificado; **dois pipelines** sem vazamento |
| 3. Comparar | validação cruzada **só no treino**; ajustar um hiperparâmetro |
| 4. Avaliar e interpretar | o escolhido no teste, **uma vez**; que medidas ele usa, onde erra ou hesita e por quê |

Procure as células marcadas com **`# TODO`** e substitua os `___`. Agora há menos dicas: vocês já viram todos os comandos nos módulos 01 a 04.
'''),
md('''
### As regras do jogo (o que o professor vai perguntar)
| Pergunta | Por que importa |
|---|---|
| O pré-processamento está **dentro** do pipeline? | um `StandardScaler` treinado antes do `train_test_split` aprende a média e o desvio **com o teste**: é vazamento. |
| O teste foi usado para **escolher** o modelo ou o hiperparâmetro? | se foi, a nota do teste deixa de medir dados novos e sai otimista. Escolhe-se pela validação cruzada. |
| A métrica faz sentido para o problema? | com classes parecidas em tamanho, a acurácia ajuda; a matriz de confusão mostra **onde** o modelo erra. |

### Cola rápida (tudo isso já apareceu nos módulos 01 a 04)
| Para… | use |
|---|---|
| quantas linhas de cada classe | `y.value_counts()` |
| separar com a mesma proporção de classes | `train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)` |
| padronizar + modelo, sem vazamento | `Pipeline([('padronizar', StandardScaler()), ('modelo', ...)])` |
| validação cruzada no treino | `cross_val_score(pipe, X_tr, y_tr, cv=5)` |
| quanto cada medida pesa para o modelo | `permutation_importance(pipe, X_te, y_te, n_repeats=10, random_state=42)` |
| treinar e prever | `pipe.fit(X_tr, y_tr)` · `pipe.predict(X_te)` |
| confiança de cada previsão | `pipe.predict_proba(X_te)` |
| matriz de confusão | `ConfusionMatrixDisplay.from_predictions(y_te, pred)` |
| precision, recall e F1 | `classification_report(y_te, pred)` |
'''),
*INSTALAR,
md('## 0 · Preparação (célula pronta)'),
code('''
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, accuracy_score
from sklearn.inspection import permutation_importance

pd.set_option('display.width', 140)
vinhos = load_wine(as_frame=True)
X, y = vinhos.data, vinhos.target
nomes = np.array(['cultivar 0', 'cultivar 1', 'cultivar 2'])
print(X.shape)
X.head()
'''),
nota('''
- `(178, 13)`: 178 vinhos, 13 medidas químicas, **nenhum faltante** (o dataset vem limpo, como o Iris do Lab 03).
- O alvo `y` vale 0, 1 ou 2: a cultivar de cada vinho.
- Já no `head` dá para ver a mistura de escalas: `proline` passa de 1 000; `hue` fica perto de 1.
'''),
md('''
## 1 · Explorar
**Objetivo:** conhecer alvo e features antes de escolher qualquer modelo.

**Antes de rodar:** as 3 cultivares devem ter o mesmo número de vinhos? E as 13 colunas, estão na mesma régua?
'''),
code('''
# TODO: quantos vinhos de cada cultivar?
y.⟦value_counts⟧().sort_index()
'''),
nota('''
- **59 · 71 · 48** vinhos: não é perfeitamente balanceado, mas nenhuma classe é rara. A acurácia é uma métrica razoável; mesmo assim, vale **estratificar** a separação.
- Um modelo que chutasse sempre a cultivar 1 acertaria 71 / 178 = **40 %**. Esse é o piso que qualquer modelo precisa superar.
'''),
code('''
# TODO: estatísticas de cada coluna. Compare as linhas mean e std
X.⟦describe⟧().T[['mean', 'std', 'min', 'max']].round(2)
'''),
nota('''
- `proline` tem desvio **≈ 315**; `magnesium`, 14; a maioria das outras fica entre 0,1 e 3 (`hue` 0,23, `nonflavanoid_phenols` 0,12).
- Num modelo de **distância** (KNN), a prolina sozinha decidiria quem é vizinho de quem. É o mesmo problema do consumo em kWh no Lab 04: precisa padronizar.
- Para a árvore e a floresta a escala não importa: elas fazem perguntas do tipo “prolina ≤ 755?”, uma coluna de cada vez.
'''),
md('''
**Como ler:** cada ponto é um vinho, pintado pela cultivar real. Se as cores formam regiões separadas, essas duas medidas já ajudam a distinguir as cultivares.
Troque as colunas para procurar um par melhor (os nomes estão em `X.columns`).
'''),
code('''
# TODO: escolha duas colunas para o gráfico (ex.: 'flavanoids' e 'proline')
col_x, col_y = ⟦'flavanoids'⟧, ⟦'proline'⟧
for c in range(3):
    plt.scatter(X.loc[y == c, col_x], X.loc[y == c, col_y], label=nomes[c], alpha=0.7, s=20)
plt.xlabel(col_x); plt.ylabel(col_y); plt.legend(); plt.show()

X.groupby(y).mean().round(2).T
'''),
nota('''
- Com `flavanoids` × `proline` as três cultivares quase se separam: **cultivar 0** = prolina alta (≈ 1 116); **cultivar 2** = flavonoides baixos (≈ 0,78); **cultivar 1** = prolina baixa e flavonoides médios.
- `color_intensity` também ajuda: a cultivar 1 tem cor bem mais clara (≈ 3,1) que as outras duas (5,5 e 7,4).
- Há algumas sobreposições entre as cultivares 1 e 2: é ali que os modelos vão errar, se errarem.
'''),
md('''
## 2 · Separar e montar dois pipelines
**Objetivo:** guardar um teste que o modelo **nunca** viu e montar dois candidatos em que o pré-processamento faz parte do modelo.

**Ideia:** dentro de um `Pipeline`, o `StandardScaler` aprende a média e o desvio **só com os dados do `fit`**.
Na validação cruzada, isso significa: em cada fold, só com a parte de treino daquele fold. É assim que o pipeline impede o vazamento.
'''),
code('''
# TODO: 25% para teste, estratificando pelo alvo, random_state=42
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=⟦0.25⟧, random_state=42, stratify=⟦y⟧)
print(len(X_tr), 'vinhos no treino ·', len(X_te), 'no teste')
print(y_tr.value_counts().sort_index().to_dict(), y_te.value_counts().sort_index().to_dict())
'''),
nota('''
- **133** vinhos no treino e **45** no teste; as proporções se mantêm (44 / 53 / 36 e 15 / 18 / 12).
- A partir daqui, `X_te` e `y_te` ficam **guardados** até a etapa 4.
'''),
quadro('''
**Onde mora o vazamento:**

| Errado | Certo |
|---|---|
| `X_pad = StandardScaler().fit_transform(X)` e depois `train_test_split(X_pad, …)` | `train_test_split(X, …)` e o `StandardScaler` dentro do `Pipeline` |
| o scaler viu a média e o desvio dos 45 vinhos do teste | o scaler só vê o treino (e, na validação cruzada, só o treino de cada fold) |

- Neste dataset a diferença numérica é pequena (a validação cruzada dá 0,955 dos dois jeitos), mas o **procedimento** errado não fica certo só porque o número coincidiu. Em dados com imputação, seleção de features ou classes raras, o vazamento infla a nota bem mais.
'''),
md('''
**Os dois candidatos.** Montem dois pipelines com o mesmo formato. Sugestão (vocês podem trocar o segundo por uma árvore, por exemplo):
- **KNN** decide pelos vizinhos, então **precisa** de padronização;
- **Random Forest** não liga para escala, mas também vai num `Pipeline`, para os dois terem a mesma interface.
'''),
code('''
pipes = {
    # TODO: KNN com padronização DENTRO do pipeline
    'KNN (K=5)': Pipeline([('padronizar', ⟦StandardScaler()⟧), ('modelo', KNeighborsClassifier(n_neighbors=5))]),
    # TODO: Random Forest com 200 árvores e random_state=42
    'Random Forest': Pipeline([('modelo', ⟦RandomForestClassifier(n_estimators=200, random_state=42)⟧)]),
}
pipes
'''),
md('''
## 3 · Comparar com validação cruzada
**Objetivo:** escolher o modelo **sem tocar no teste**.

**Ideia:** a validação cruzada divide o **treino** em 5 partes, treina em 4 e mede na 5ª, cinco vezes. A média diz quão bem o modelo generaliza; o desvio, quão estável ele é.

**Antes de rodar:** quem vai melhor, KNN ou floresta? E um KNN **sem** padronização?
'''),
code('''
candidatos = dict(pipes)
candidatos['KNN sem padronizar'] = KNeighborsClassifier(n_neighbors=5)    # só para comparar

for nome, modelo in candidatos.items():
    # TODO: acurácia da validação cruzada com 5 folds, só no treino
    acc = cross_val_score(modelo, ⟦X_tr⟧, ⟦y_tr⟧, cv=⟦5⟧)
    print(f'{nome:<20} {acc.mean():.3f} ± {acc.std():.3f}')
'''),
nota('''
| modelo | validação cruzada |
|---|---|
| KNN (K=5) | **0,955 ± 0,036** |
| Random Forest | **0,970 ± 0,015** |
| KNN sem padronizar | 0,677 ± 0,133 |

- Os dois pipelines vão muito bem e a diferença entre eles (0,015) é **menor que o desvio** do KNN: estão praticamente empatados.
- O **KNN sem padronizar** despenca para 0,68, e com desvio enorme: a prolina (desvio 315) decide sozinha quem é vizinho de quem. É a lição do Lab 04 aparecendo num problema supervisionado.
'''),
md('''
### 3.1 Ajustar um hiperparâmetro (ainda sem o teste)
Teste vários K para o KNN, comparando treino e validação cruzada, como no Lab 03. Quando os dois se afastam, o modelo está decorando.
'''),
code('''
for k in [1, 3, 5, 7, 11, 15, 25]:
    # TODO: KNN padronizado com K = k
    knn = Pipeline([('padronizar', StandardScaler()), ('modelo', KNeighborsClassifier(n_neighbors=⟦k⟧))])
    acc_tr = knn.fit(X_tr, y_tr).score(X_tr, y_tr)
    acc_cv = cross_val_score(knn, X_tr, y_tr, cv=5).mean()
    pipes[f'KNN (K={k})'] = knn
    print(f'K = {k:<3} treino {acc_tr:.3f} | validação {acc_cv:.3f}')
'''),
nota('''
| K | treino | validação |
|---|---|---|
| 1 | 1,000 | 0,954 |
| 5 | 0,992 | 0,955 |
| 11 | 0,970 | 0,970 |
| **15** | 0,977 | **0,977** |
| 25 | 0,970 | 0,977 |

- K = 1 decora o treino (100 %), mas não generaliza melhor. De K = 11 a 25, treino e validação ficam juntos em ≈ 0,97–0,98.
- Com K = 15, o KNN empata com a floresta (0,977 × 0,970). Qualquer um dos dois é uma escolha defensável; o que **não** vale é decidir olhando o teste.
'''),
md('''
**Decisão do grupo:** qual modelo vocês escolhem, e por quê? Escrevam **antes** de rodar a etapa 4.

*Nossa escolha:* …
'''),
nota('''
**Uma escolha defensável:** a Random Forest (0,970 ± 0,015), pelo **menor desvio** entre folds e por não depender de padronização.
O KNN com K = 15 (0,977) é igualmente válido. Vale elogiar o grupo que justificar pela validação cruzada e pelo desvio, não pelo teste.
'''),
md('''
## 4 · Avaliar no teste e interpretar
**Objetivo:** medir o escolhido em dados novos, **uma única vez**.

**Como ler a matriz de confusão:** linhas = cultivar real, colunas = cultivar prevista. A diagonal são os acertos; fora dela, cada número é um tipo de erro.
'''),
code('''
# TODO: o modelo escolhido pelo grupo (ex.: pipes['Random Forest'] ou pipes['KNN (K=15)']), treinado no treino inteiro
escolhido = ⟦pipes['Random Forest']⟧.fit(X_tr, y_tr)
pred = escolhido.predict(X_te)

print(f'Acurácia no teste: {accuracy_score(y_te, pred):.3f}')
ConfusionMatrixDisplay.from_predictions(y_te, pred, display_labels=nomes); plt.show()
# TODO: precision, recall e F1 por classe
print(⟦classification_report⟧(y_te, pred, target_names=nomes))
'''),
nota('''
- **Random Forest:** acurácia **1,000** no teste (45 de 45), matriz de confusão só com a diagonal (15 / 18 / 12).
- **KNN com K = 15:** também 1,000. **KNN com K = 5:** 0,933, com 3 erros, todos entre as cultivares 1 e 2 (as que se sobrepõem no gráfico).
- 100 % em 45 vinhos **não** quer dizer que o modelo nunca erra: a validação cruzada (≈ 0,97) é a estimativa mais realista, e o teste é pequeno (cada vinho vale 2,2 pontos).
'''),
md('''
### 4.1 Que medidas o modelo usa?
**Objetivo:** descobrir em que o modelo se apoia para decidir.

**Ideia:** a **importância por permutação** embaralha uma coluna de cada vez (o resto fica igual) e mede quanto a acurácia cai.
Se embaralhar a coluna derruba a acurácia, o modelo dependia dela; se nada muda, ela não fazia diferença.
Funciona com **qualquer** modelo, inclusive com o KNN, que não tem `feature_importances_`.

**Antes de rodar:** pelo gráfico e pela tabela de médias da etapa 1, que medidas devem aparecer no topo?
'''),
code('''
# TODO: importância por permutação do modelo escolhido, nos dados de teste
imp = permutation_importance(escolhido, ⟦X_te⟧, ⟦y_te⟧, n_repeats=10, random_state=42)

importancia = pd.DataFrame({'queda_na_acuracia': imp.importances_mean, 'desvio': imp.importances_std},
                           index=X.columns).sort_values('queda_na_acuracia', ascending=False)
importancia.round(3).head(8)
'''),
nota('''
| medida | queda na acurácia (RF) |
|---|---|
| `flavanoids` | **0,064** |
| `proline` | 0,060 |
| `color_intensity` | 0,040 |
| `alcohol` | 0,029 |
| `hue` | 0,027 |

- Na Random Forest, as medidas do topo são **as mesmas** que separavam as cultivares no gráfico e na tabela de médias da etapa 1: flavonoides, prolina e cor.
- As quedas parecem pequenas porque o teste tem só 45 vinhos: 0,064 ≈ 3 vinhos a mais errados quando os flavonoides são embaralhados. Sozinha, nenhuma medida é indispensável, porque há colunas parecidas que a substituem (ex.: `total_phenols` e `flavanoids`).
- Se o grupo escolheu o **KNN (K = 15)**, o topo muda: `alcohol` (0,089), `proline` (0,078), `hue` (0,053). Dois modelos com a mesma acurácia podem se apoiar em medidas diferentes, e esse é um bom ponto para a interpretação.
'''),
md('''
### 4.2 Onde o modelo erra ou hesita?
Se o modelo errou, olhe **qual** vinho e com quanta confiança. Se não errou nada, olhe os vinhos em que ele teve **menos confiança**: são os candidatos ao próximo erro.

**Como ler:** `confiança` é a maior probabilidade que o modelo deu; as colunas de cada cultivar mostram como ele dividiu a aposta.
Compare as medidas desses vinhos com as médias de cada cultivar (a tabela da etapa 1).
'''),
code('''
proba = escolhido.predict_proba(X_te)
analise = X_te[['alcohol', 'flavanoids', 'color_intensity', 'proline']].copy()
analise['real'] = nomes[y_te.values]
analise['previsto'] = nomes[pred]
# TODO: a confiança do modelo = a MAIOR probabilidade de cada linha
analise['confiança'] = proba.⟦max⟧(axis=1).round(2)
analise[list(nomes)] = proba.round(2)

erros = analise[analise['real'] != analise['previsto']]
print(f'{len(erros)} erro(s) no teste')
(erros if len(erros) else analise).sort_values('confiança').head(5)
'''),
nota('''
- Com a Random Forest não há erros: a tabela mostra os 5 vinhos de **menor confiança**. O primeiro (índice 66) é da cultivar 1, mas o modelo deu **0,53** para ela e **0,42** para a cultivar 0: ele tem `flavanoids` alto (3,18) como a cultivar 0, mas prolina baixa (502) como a cultivar 1.
- Com o KNN de K = 5, os 3 erros (índices 118, 134 e 112) são vinhos com química “de fronteira” entre as cultivares 1 e 2, previstos com confiança de apenas 0,6 a 0,8.
- O padrão: o modelo hesita (ou erra) quando **a química de um vinho mistura duas cultivares**.
'''),
md('''
### 4.3 A interpretação do grupo
Respondam por escrito, em poucas linhas, usando os resultados acima. É esta célula que o professor vai ler.

1. **Que modelo vocês escolheram, e por quê?** (use a validação cruzada da etapa 3, não o teste)
2. **O que a métrica no teste diz?** Ela bate com a validação cruzada? Dá para confiar num teste de 45 vinhos?
3. **O que o modelo aprendeu?** Que medidas separam as cultivares, e como cada cultivar se diferencia (use a 4.1 e a tabela de médias da etapa 1)?
4. **Onde ele erra ou hesita, e por quê?** (use a 4.2)
5. **O que vocês fariam a seguir** para confiar mais no modelo, ou para usá-lo de verdade num laboratório?

*Nossas respostas:*

1. …
2. …
3. …
4. …
5. …
'''),
nota('''
**Exemplo de interpretação:**
1. Random Forest em pipeline: validação cruzada 0,970 ± 0,015, o menor desvio. Empatou com o KNN padronizado com K = 15 (0,977); qualquer um dos dois seria defensável.
2. Acurácia 1,00 no teste (45 de 45), acima da validação cruzada (≈ 0,97). Com 45 vinhos, cada erro vale 2,2 pontos: a validação cruzada é a estimativa mais realista, e o 100 % não garante que ele nunca erra.
3. O modelo se apoia em flavonoides, prolina e intensidade de cor. Cultivar 0: prolina alta (≈ 1 116). Cultivar 1: cor clara (≈ 3,1) e prolina baixa. Cultivar 2: flavonoides baixos (≈ 0,78) e cor intensa.
4. Não errou, mas hesitou no vinho 66 (53 % de confiança): flavonoides de cultivar 0 e prolina de cultivar 1. As dúvidas aparecem nos vinhos de química “de fronteira”.
5. Testar com vinhos de outras safras e produtores, ver se bastam as 4 ou 5 medidas mais importantes (laboratório mais barato) e definir o que fazer quando a confiança for baixa (ex.: abaixo de 70 %, mandar para análise humana).
'''),
md('''
## 5 · Extra (para quem terminar antes)
'''),
md('''
### 5.1 O Wine sem rótulos: o K-Means reencontra as cultivares?
Esqueça `y` por um momento: padronize as 13 medidas, rode o K-Means com K = 3 (Lab 04) e cruze os grupos com as cultivares reais.
'''),
code('''
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

X_pad = StandardScaler().fit_transform(X)      # aqui não há teste: só descrevemos os 178 vinhos
# TODO: K-Means com 3 grupos
grupos = KMeans(n_clusters=⟦3⟧, n_init=10, random_state=42).fit_predict(X_pad)
print(pd.crosstab(nomes[y], grupos, rownames=['cultivar'], colnames=['grupo']))

X2 = PCA(n_components=2).fit_transform(X_pad)
plt.scatter(X2[:, 0], X2[:, 1], c=grupos, cmap='tab10', vmin=0, vmax=9, s=20)
plt.xlabel('PC1'); plt.ylabel('PC2'); plt.title('Wine: 13 medidas resumidas em 2, cor = grupo do K-Means'); plt.show()
'''),
nota('''
- Sem nunca ver a cultivar, o K-Means encontra 3 grupos que coincidem quase totalmente com as cultivares reais: **172 de 178** vinhos. Só 6 vinhos da cultivar 1 (3 + 3) caem nos grupos das outras.
- No gráfico da PCA (o mesmo exemplo do slide da PCA: 13 features em 2), os 3 grupos aparecem como 3 nuvens.
- É a ponte entre os dois dias: o supervisionado aprende com o rótulo; o não supervisionado, quando os grupos são reais, **reencontra** a estrutura sem ele.
'''),
md('''
## Para discutir
1. O pré-processamento estava dentro do pipeline? Em que momento o `StandardScaler` aprendeu a média e o desvio?
2. O teste foi usado para escolher o modelo ou o K?
3. Que padrão o modelo aprendeu? Onde ele errou (ou quase errou), e por quê?
4. O que essa lógica (dados → previsão → erro → ajuste → avaliação) tem em comum com os LLMs?
'''),
nota('''
**Pontos para a discussão:**
1. Sim: o scaler está no `Pipeline`, então aprende só no `fit`, com o treino (e, na validação cruzada, com o treino de cada fold).
2. Não: modelo e K foram escolhidos pela validação cruzada; o teste rodou uma vez, no fim.
3. A química de cada cultivar: prolina alta (cultivar 0), cor clara (cultivar 1), flavonoides baixos (cultivar 2). Os erros ficam entre as cultivares 1 e 2, onde a química se sobrepõe.
4. É o mesmo ciclo: um LLM também aprende minimizando um erro (prever o próximo token), é avaliado em dados que não viu e pode “decorar” os dados de treino. A escala muda; a lógica não.
'''),
]


save('01_dados_e_datasets', lab00)
save('02_regressao_linear', lab01)
save('03_classificacao', lab02)
save('04_clustering', lab03)
save('05_visao_computacional', labvisao)
save('06_llms', lab05)

save('07_desafio_final', lab07)
