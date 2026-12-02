"""분기별 키워드와 군집·토픽 시각화를 저장한다."""

from collections import Counter
from itertools import chain

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def save_quarter_keywords(frame, output_dir, font_path=None):
    for quarter, group in frame.groupby("Quarter", sort=True):
        for label, column in (("title", "title_token_noun"), ("docs", "docs_token_noun")):
            counts = Counter(chain.from_iterable(group[column]))
            top = counts.most_common(2000)
            pd.DataFrame(top, columns=["Word", "Count"]).to_csv(
                output_dir / f"{label}_top_{quarter}.csv", index=False, encoding="utf-8-sig"
            )
            if font_path is not None and top:
                from wordcloud import WordCloud

                cloud = WordCloud(
                    font_path=str(font_path), background_color="white", colormap="Accent",
                    width=600, height=400, max_words=2000,
                ).generate_from_frequencies(dict(top))
                cloud.to_file(str(output_dir / f"wordcloud_{label}_{quarter}.png"))


def save_elbow_chart(scores, output_path):
    figure, axis = plt.subplots(figsize=(10, 6))
    axis.plot(list(scores), list(scores.values()), marker="o")
    axis.set(xlabel="K", ylabel="SSE", xticks=list(scores), title="Elbow Method for Optimal K")
    figure.savefig(output_path, bbox_inches="tight", dpi=300)
    plt.close(figure)


def save_lda_chart(model, corpus, dictionary, output_path):
    import pyLDAvis
    from pyLDAvis.gensim_models import prepare

    def project_topics(distributions):
        # PCoA may return complex coordinates with negligible imaginary parts.
        return np.real_if_close(pyLDAvis.js_PCoA(distributions))

    visualization = prepare(model, corpus, dictionary, mds=project_topics, n_jobs=1)
    pyLDAvis.save_html(visualization, str(output_path))
