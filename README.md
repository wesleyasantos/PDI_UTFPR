# Projeto PDI - PPGComp (UNIOESTE / UTFPR)

Projeto da disciplina **Processamento Digital de Imagens** - UTFPR.
Professor: Fabio Alexandre Spanhol

**Integrantes:** 
- Wesley Antonio Santos de Andrade Sobreira ([@wesleyasantos](https://github.com/wesleyasantos))
- Eduarda Thais Tomasi ([@Eduardathais](https://github.com/Eduardathais)).

**Tema:** (a) frutas, base **ft-DB**. 10 classes, 101 instâncias, 4 fotos por instância, **404 imagens** PNG de 512x512.


## 1. Download da base de imagens

| Arquivo | Tamanho | Link |
|---|---|---|
| `ft-DB.tar.gz` | 158 MB | **[Baixar ft-DB.tar.gz](https://github.com/wesleyasantos/PDI_UTFPR/releases/latest/download/ft-DB.tar.gz)** (página dos [releases](https://github.com/wesleyasantos/PDI_UTFPR/releases)) |

SHA-256: `44c6b76b512b10c7110c717961576e218e32f3decfdb63e006a48411da9b5260`

```bash
tar -xzf ft-DB.tar.gz   # cria a pasta ft-DB/
```

Conteúdo do arquivo:

```
ft-DB/
├── apple/ banana/ guava/ kiwi/ lime/ mango/ orange/ peach/ pear/ plum/   # uma pasta por classe (PNG)
├── class_codes.csv          # tabela de codificação das classes (0..9)
└── equipment_metadata.json  # metadados da base
```

O arquivo foi gerado por [`scripts/make_tarball.py`](scripts/make_tarball.py). As mesmas imagens também estão no repositório, em `data/dataset/ft-DB/`.

### Classes (ordem alfabética)

| id | classe | id | classe |
|---|---|---|---|
| 0 | apple | 5 | mango |
| 1 | banana | 6 | orange |
| 2 | guava | 7 | peach |
| 3 | kiwi | 8 | pear |
| 4 | lime | 9 | plum |

Tabela em [`data/class_codes.csv`](data/class_codes.csv). São 10 instâncias por classe, exceto banana, com 11 (40 imagens por classe, 44 na banana).

### Nome dos arquivos

`<CLASSID>-<SEQ>-V1|V2-B|W.png`, por exemplo `0-01-V1-B.png`:

- `CLASSID`: código da classe (0..9)
- `SEQ`: número da instância (fruta) dentro da classe (01, 02, ...)
- `V1` / `V2`: dois ângulos de visão
- `B` / `W`: fundo escuro (*black*) / fundo claro (*white*)

### Metadados

[`data/equipment_metadata.json`](data/equipment_metadata.json): base, aparelho (iPhone 15 Pro Max), câmera, configurações de captura, iluminação, aquisição, imagem original (HEIC) e processamento aplicado (corte quadrado central e redução para 512x512, PNG, sRGB). A função que exibe os metadados está no notebook 01.
[`data/rename_map.csv`](data/rename_map.csv) relaciona o nome original de cada foto do celular ao nome final.


## 2. Notebooks (Google Colab)

Cada etapa do enunciado tem um notebook. Os links abrem direto no Colab, a partir do GitHub.

| Etapa | Notebook | Abrir no Colab |
|---|---|---|
| 1. Base de imagens (montage por classe e metadados) | [`01_base_imagens.ipynb`](notebooks/01_base_imagens.ipynb) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wesleyasantos/PDI_UTFPR/blob/main/notebooks/01_base_imagens.ipynb) |
| 2. Anotação de bounding boxes (CVAT) | [`02_anotacao_bbox.ipynb`](notebooks/02_anotacao_bbox.ipynb) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wesleyasantos/PDI_UTFPR/blob/main/notebooks/02_anotacao_bbox.ipynb) |
| 3. Data augmentation | [`03_data_augmentation.ipynb`](notebooks/03_data_augmentation.ipynb) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wesleyasantos/PDI_UTFPR/blob/main/notebooks/03_data_augmentation.ipynb) |
| 4. Normalização (equalização de histograma) | [`04_normalizacao.ipynb`](notebooks/04_normalizacao.ipynb) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wesleyasantos/PDI_UTFPR/blob/main/notebooks/04_normalizacao.ipynb) |
| 5. Segmentação e bounding rectangle | [`05_segmentacao.ipynb`](notebooks/05_segmentacao.ipynb) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wesleyasantos/PDI_UTFPR/blob/main/notebooks/05_segmentacao.ipynb) |
| 6. Classificação (SVM e CNN) | [`06_classificacao.ipynb`](notebooks/06_classificacao.ipynb) | [![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/wesleyasantos/PDI_UTFPR/blob/main/notebooks/06_classificacao.ipynb) |

### Como executar

**No Colab:** abra o link, escolha *Ambiente de execução > Executar tudo*. Para o notebook 06, use GPU (*Alterar tipo de ambiente de execução > GPU*). O repositório é público: a primeira célula de cada notebook detecta o Colab, clona o repositório em `/content/PDI_UTFPR` e entra na pasta `notebooks/`. Não precisa de token.

**Local:** com Python 3.10+,

```bash
pip install -r requirements.txt
cd notebooks
jupyter lab
```

Execute os notebooks de dentro da pasta `notebooks/` (todos os caminhos são relativos a ela, `../data`). Os notebooks 03 e 04 geram datasets grandes (~1 GB e ~450 MB). Localmente, o notebook 06 usa o Keras 3 sobre PyTorch (`KERAS_BACKEND=torch`, definido na primeira célula), e no Colab usa o padrão (TensorFlow).


## 3. Estrutura do repositório e caminhos dos dados

```
Projeto_PDI/
├── docs/Prj-PDI-PPGComp-001.pdf     # enunciado
├── notebooks/                       # 01 a 06 (um por etapa)
├── scripts/                         # preparação da base (HEIC -> PNG, renomear, tar.gz)
├── data/
│   ├── dataset/ft-DB/<classe>/      # ETAPA 1: 404 PNG originais, uma pasta por classe
│   ├── class_codes.csv              # tabela de codificação das classes
│   ├── equipment_metadata.json      # metadados da base
│   ├── rename_map.csv               # nome original -> nome final das fotos
│   ├── annotations/
│   │   ├── annotations_fruits_db.zip     # ETAPA 2: bounding boxes (CVAT for images 1.1, XML)
│   │   └── annotations_gt_masks.zip      # ETAPA 5: polígonos do ground truth (CVAT for images 1.1)
│   ├── augmented_dataset/<classe>/  # ETAPA 3: gerado pelo notebook 03 (não versionado)
│   ├── normalized_dataset/<classe>/ # ETAPA 4: gerado pelo notebook 04 (não versionado)
│   ├── masks/
│   │   ├── gt/<classe>/             # ETAPA 5: máscaras manuais (204 imagens, 0/1)
│   │   ├── gt_upload/               # imagens enviadas ao CVAT para a segmentação manual
│   │   ├── gt_selecao.csv           # quais imagens têm ground truth (>= 50% por classe)
│   │   ├── pred/<classe>/           # máscaras automáticas do U²-Net (404 imagens)
│   │   └── bboxes_u2net.csv         # bounding rectangle de cada máscara (entrada da etapa 6)
│   └── splits/split.csv             # ETAPA 6: divisão 80/10/10 (treino/validação/teste)
├── results/models/                  # pesos da CNN (gerados pelo notebook 06, não versionados)
├── release/                         # ft-DB.tar.gz (publicado nos releases do GitHub)
└── requirements.txt
```

Os datasets `augmented_dataset/` e `normalized_dataset/` não ficam no repositório por causa do tamanho. Para gerá-los, basta executar o notebook 03 (o 04 executa o 03 sozinho, via `%run`).


## 4. O que cada etapa faz

1. **Base de imagens.** 404 fotos (iPhone 15 Pro Max), corte quadrado e 512x512 PNG. O notebook 01 exibe as imagens por classe com `skimage.util.montage` e os metadados com uma função própria.
2. **Anotação.** Bounding box e classe de cada objeto, feitos no CVAT. O notebook 02 desenha as caixas sobre as imagens originais.
3. **Data augmentation.** O `augmented_dataset` tem 2424 imagens (6 versões de cada original, ou seja, mais que as 3x pedidas). Funções: logaritmo, exponencial, filtro da média por convolução, espelhamento horizontal (*flip*) e ruído gaussiano. Sufixos dos arquivos: `_log`, `_exp`, `_media`, `_flip`, `_ruido` (a original fica sem sufixo). O notebook traz a formalização matemática.
4. **Normalização.** Equalização de histograma (em tons de cinza), gerando o `normalized_dataset`. Calcula o protótipo médio, o histograma médio e a variância do histograma de cada classe, com a formalização matemática.
5. **Segmentação.** Ground truth manual no CVAT (204 imagens, 50% de cada classe) e segmentação automática com **U²-Net** (via `rembg`). Gera o bounding rectangle de cada máscara. Resultados: IoU médio **0,979**, Dice médio **0,989** e IoU médio das caixas contra as manuais **0,974**.
6. **Classificação.** Divisão 80/10/10 **por instância (fruta)**, ou seja, as 4 fotos de uma fruta ficam sempre no mesmo subconjunto (320 / 40 / 44 imagens, sem vazamento entre treino e teste).
   - **SVM** (kernel RBF) sobre as características da ResNet50 pré-treinada (pooling global, 2048 dimensões) das imagens recortadas pelo bounding rectangle. C e gamma escolhidos na validação.
   - **CNN** (ResNet50 congelada, com camadas novas treinadas) nas imagens do `augmented_dataset`, sem bounding box, com os mesmos subconjuntos.
   - Métricas: acurácia, acurácia média (*balanced accuracy*) e F1-score; matrizes de confusão; curvas ROC (SVM x CNN).
   - Resultado no teste: 1,00 em todas as métricas para os dois modelos. A análise no notebook discute por que o teste (11 frutas) não separa os modelos.


## 5. Observações

- O repositório é público, e os notebooks não usam nenhum segredo ou token.
- Para reproduzir a divisão da etapa 6, a semente é fixa (`SEED = 42`), e o `data/splits/split.csv` fica no repositório.
- As fotos HEIC originais (`data/dataset/ft-DB-heic/`) não são versionadas (são pesadas). Os scripts em `scripts/` mostram como o PNG foi produzido a partir delas.
