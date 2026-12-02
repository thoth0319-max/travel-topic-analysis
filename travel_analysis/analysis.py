"""TF-IDF, K-Means, LDA 분석."""

from gensim.corpora import Dictionary
from gensim.models import LdaModel
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer


def vectorize_documents(documents):
    vectorizer = TfidfVectorizer(min_df=0.01, max_df=0.95)
    matrix = vectorizer.fit_transform(" ".join(words) for words in documents)
    return matrix, vectorizer.get_feature_names_out()


def fit_clusters(matrix, n_clusters=6):
    return KMeans(n_clusters=n_clusters, n_init=10, random_state=0).fit(matrix)


def elbow_scores(matrix):
    return {k: fit_clusters(matrix, k).inertia_ for k in range(1, 10)}


def cluster_keywords(model, features, top_n=10):
    return {i: features[center.argsort()[-top_n:][::-1]].tolist()
            for i, center in enumerate(model.cluster_centers_)}


def build_corpus(documents):
    dictionary = Dictionary(documents)
    return [dictionary.doc2bow(words) for words in documents], dictionary


def fit_topics(corpus, dictionary, passes):
    return LdaModel(corpus, num_topics=6, id2word=dictionary, passes=passes, random_state=0)


def assign_topics(model, corpus):
    distributions = model.get_document_topics(corpus)
    return [max(distributions[i], key=lambda item: item[1])[0] for i in range(len(corpus))]
