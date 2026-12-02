# 해외여행 검색 결과의 분기별 키워드와 토픽

‘해외여행’ 검색 결과의 제목과 요약에서 분기별로 자주 나온 단어를 살펴보고, 비슷한 문서를 K-Means와 LDA로 묶어 본 수업 팀 프로젝트입니다. 분석 범위는 2023년 1분기부터 2025년 4분기까지이며, 보관된 표본은 네이버 카페 검색 결과 3,366건입니다.

## 실행 없이 결과 보기

| 파일 | 확인할 수 있는 내용 |
|---|---|
| [전처리 데이터 CSV](data/travel_preprocessed.csv) | 3,366행. 게시글 제목, 검색 결과 요약, 검색 분기, 플랫폼, URL, 형태소 분석 결과 |
| [분기별 수집 건수](results/quarter_counts.csv) | 12개 분기별 표본 크기 |
| [K-Means 엘보 그래프](results/kmeans_elbow_graph.png) · [군집별 건수](results/cluster_counts.csv) | K에 따른 군집 내 제곱합과 기존 6개 군집의 문서 수 |
| [LDA 토픽별 건수](results/topic_counts.csv) · [LDA 시각화 HTML](results/lda_visualization.html) | 문서별 대표 토픽 집계와 별도 시각화 모델의 토픽 분포. HTML은 다운로드한 후 브라우저에서 열면 됩니다. |
| [2025년 4분기 요약문 워드클라우드](results/wordcloud_docs_2025_4Q.png) | 검색 결과 요약에서 자주 등장한 단어 |

![2025년 4분기 해외여행 검색 결과 요약의 단어 빈도 워드클라우드](results/wordcloud_docs_2025_4Q.png)

## 분석 흐름

1. Selenium으로 분기별 네이버 블로그·카페 검색 결과를 읽고, 광고 문구에 걸린 결과와 중복 제목을 제외했습니다.
2. Kiwi로 제목·요약을 분석해 명사와 영문 토큰을 추출하고 불용어를 제거했습니다.
3. 요약문 토큰을 TF-IDF로 벡터화해 K-Means 군집을 만들고, 분기별 단어 빈도와 LDA 토픽을 확인했습니다.

## 프로젝트 회고

- **잘된 점** — 동일 검색어와 분기 구간으로 데이터를 정리하고, 전처리 결과를 저장해 재수집 없이 분석을 반복할 수 있었습니다. 분기별 빈도표, K-Means, LDA로 같은 표본을 여러 관점에서 살펴봤습니다.
- **아쉬웠던 점** — 코드의 수집 대상에는 블로그가 포함됐지만 보관된 CSV의 플랫폼은 모두 네이버 카페입니다. 검색 결과 요약과 노출 순서에도 영향을 받으므로 해석 범위는 이 표본에 한정됩니다. 저장된 K-Means 결과에서는 한 군집에 2,370건(70.4%)이 집중됐습니다.
- **토픽 해석** — 과제의 LDA 시각화는 15회 학습, 문서별 대표 토픽은 10회 학습 모델에서 생성했습니다. 파일을 읽을 때 각 결과에 해당하는 모델을 기준으로 토픽 번호를 해석하세요.

## 실행

프로젝트 루트에서 가상환경을 만든 뒤 JupyterLab으로 `travel_topic_analysis.ipynb`를 열어 실행하세요. 기본 모드는 저장된 전처리 CSV를 읽고 결과를 `outputs/`에 씁니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
jupyter lab
```

`assets/NanumGothicBold.ttf`가 있으면 분기별 워드클라우드 PNG도 생성합니다. 새 수집은 Chrome과 ChromeDriver, `assets/stopwords-ko.txt`, `assets/news-stopwords.txt`를 준비하고 첫 코드 셀의 `REFRESH`를 켜서 실행합니다. `news-stopwords.txt`는 수업에서 사용한 `3.30.기사불용어` 파일입니다.

| 단계 | 파일 |
|---|---|
| 수집 | [collection.py](travel_analysis/collection.py) |
| 전처리 | [preprocessing.py](travel_analysis/preprocessing.py) |
| 분석 | [analysis.py](travel_analysis/analysis.py) |
| 시각화 | [visualization.py](travel_analysis/visualization.py) |

## 수집본과 저장 결과

수업 프로젝트 폴더의 체크포인트에 남아 있던 전처리 CSV와 대표 시각화를 보존했습니다. 분기별 건수는 전처리 CSV, 군집·토픽별 건수는 동일한 행 순서가 확인된 최종 체크포인트 CSV에서 집계했습니다. 새로 실행한 결과는 라이브러리 버전에 따라 군집이나 토픽의 번호와 구성이 달라질 수 있습니다.

검증 환경(Python 3.13, scikit-learn 1.9.1, Gensim 4.4.0)에서 저장된 CSV로 노트북을 실행했습니다. 문서 3,366개의 K-Means 군집과 LDA 대표 토픽 라벨이 각각 기존 저장 결과와 일치했고, 분기별 단어 빈도표 24개와 분석 시각화를 다시 생성했습니다.
