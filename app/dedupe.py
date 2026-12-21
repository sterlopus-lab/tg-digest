import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _norm(t: str) -> str:
    t = re.sub(r"https?://\S+|@\w+", " ", t.lower())
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def cluster(posts, threshold):
    """Жадная кластеризация по TF-IDF. Возвращает список кластеров:
    [{'rep': row, 'members': [rows]}]. Репрезентант — самый длинный пост."""
    if not posts:
        return []
    texts = [_norm(p["text"]) for p in posts]
    m = TfidfVectorizer(ngram_range=(1, 2), min_df=1,
                        sublinear_tf=True).fit_transform(texts)
    sim = cosine_similarity(m)
    order = sorted(range(len(posts)), key=lambda i: -len(texts[i]))
    clusters, assigned = [], {}
    for i in order:
        for ci, cl in enumerate(clusters):
            if sim[i][cl["rep_i"]] >= threshold:
                cl["members"].append(posts[i])
                assigned[i] = ci
                break
        else:
            clusters.append({"rep_i": i, "rep": posts[i], "members": [posts[i]]})
    return clusters
