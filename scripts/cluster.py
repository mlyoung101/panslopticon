# Copyright (c) 2026 Mel Young.
#
# This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. If a copy of the MPL
# was not distributed with this file, You can obtain one at https://mozilla.org/MPL/2.0/.
import pickle
import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import umap
import umap.plot
from IPython import embed
from sentence_transformers import SentenceTransformer
from sklearn.decomposition import PCA

LIMIT = 500


def load_data() -> tuple[list, list]:
    conn = sqlite3.connect("data/panslop.db")
    spam = conn.execute(
        f"SELECT text FROM full_text WHERE lower(file) = 'readme.md' ORDER BY RANDOM() LIMIT {LIMIT}"
    ).fetchall()
    ham = conn.execute(
        f"SELECT text FROM ham_full_text WHERE lower(file) = 'readme.md' ORDER BY RANDOM() LIMIT {LIMIT}"
    ).fetchall()
    conn.close()

    return [x[0] for x in spam], [x[0] for x in ham]


def cluster():
    print("Loading data...")
    spam, ham = load_data()

    transformer = SentenceTransformer("Qwen/Qwen3-VL-Embedding-2B")
    spam_transformed = transformer.encode(spam, show_progress_bar=True)
    ham_transformed = transformer.encode(ham, show_progress_bar=True)

    with open("data/spam_transformed.dat", "wb") as f:
        pickle.dump(spam_transformed, f)

    with open("data/ham_transformed.dat", "wb") as f:
        pickle.dump(ham_transformed, f)

    # perform UMPA embedding
    print("Perform UMAP")
    merged = np.concat([spam_transformed, ham_transformed], axis=0)

    embedding = umap.UMAP().fit(merged)
    labels = (["ham"] * LIMIT) + (["spam"] * LIMIT)

    embed()

    umap.plot.points(embedding, labels=labels)  # FIXME
    plt.show()


if __name__ == "__main__":
    print("Running...")
    cluster()
