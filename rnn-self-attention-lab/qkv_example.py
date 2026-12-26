"""Three-token numerical example shown in the tutorial."""
import numpy as np
X = np.array([[1.,0.],[0.,1.],[.5,.5]])
Wq = np.eye(2)
Wk = np.diag([2.,1.])
Wv = np.diag([4.,2.])
Q, K, V = X@Wq, X@Wk, X@Wv
scores = Q@K.T / np.sqrt(2)
exp = np.exp(scores-scores.max(axis=-1,keepdims=True))
weights = exp/exp.sum(axis=-1,keepdims=True)
output = weights@V
np.set_printoptions(precision=3)
print("scores:\n",scores)
print("weights:\n",weights)
print("weighted output:\n",output)
np.testing.assert_allclose(weights.sum(axis=-1),1)
