# 노트북 01/02 코드를 그대로 옮겨 조각 1,2 를 계산하고 조각 3(CNN 파라미터)는 구조에서 계산한다.
# 필요: numpy==2.1.3 scipy==1.16.3 scikit-learn==1.6.1 , mnist.npz (storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz)
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONHASHSEED="0")
import numpy as np
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.tree import DecisionTreeClassifier
from scipy.optimize import linear_sum_assignment
np.random.seed(42)
d = np.load("mnist.npz")
# --- nb01 K-Means (그대로) ---
x = d["x_train"].astype("float32") / 255.0; y = d["y_train"]; xt = d["x_test"].astype("float32") / 255.0; yt = d["y_test"]
xf = x.reshape(len(x), -1); xtf = xt.reshape(len(xt), -1)
pca = PCA(n_components=50, random_state=42); xp = pca.fit_transform(xf); xtp = pca.transform(xtf)
km = KMeans(n_clusters=10, n_init=10, random_state=42).fit(xp)
counts = np.zeros((10, 10), dtype=int)
for c, l in zip(km.labels_, y): counts[c, l] += 1
r, c2 = linear_sum_assignment(-counts)
m = {int(a): int(b) for a, b in zip(r, c2)}
acc = np.mean(np.array([m[c] for c in km.predict(xtp)]) == yt)
piece1 = "".join(str(m[c]) for c in range(10))
print("piece1", piece1, "test acc %.4f" % acc, "mapping", m)
# --- nb02 Decision Tree (그대로) ---
x2 = d["x_train"].astype("float32"); xt2 = d["x_test"].astype("float32")
xf2 = x2.reshape(len(x2), -1); xtf2 = xt2.reshape(len(xt2), -1)
rng = np.random.default_rng(42); sub = rng.choice(len(xf2), size=10000, replace=False)
xs, ys = xf2[sub], y[sub]
depths = [3, 5, 8, 10, 12, 15, 20, None]; tacc = []
for dd in depths:
    c = DecisionTreeClassifier(max_depth=dd, random_state=42).fit(xs, ys); tacc.append(c.score(xtf2, yt))
best = depths[int(np.argmax(tacc))]
ft = DecisionTreeClassifier(max_depth=best, random_state=42).fit(xf2, y)
imp = ft.feature_importances_; top = np.argsort(imp)[::-1][:3]
print("best_depth", best, "test acc %.4f" % ft.score(xtf2, yt), "argmax", int(imp.argmax()), "top3", [(int(i), round(float(imp[i]), 4)) for i in top])
# --- nb03 CNN 파라미터 수 (구조에서 직접) ---
conv1 = 3*3*1*32 + 32; conv2 = 3*3*32*64 + 64; flat = 5*5*64; d1 = flat*128 + 128; d2 = 128*10 + 10
print("piece3", conv1 + conv2 + d1 + d2, (conv1, conv2, flat, d1, d2))
