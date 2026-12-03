import json, numpy as np, soundfile as sf
FPS = 30
a, sr = sf.read("voix.wav")
if a.ndim > 1: a = a.mean(axis=1)
n = int(np.ceil(len(a)/sr*FPS))
env = []
w = int(sr/FPS)
for f in range(n):
    seg = a[f*w:(f+1)*w]
    env.append(float(np.sqrt(np.mean(seg**2))) if len(seg) else 0.0)
env = np.array(env)
p95 = np.percentile(env, 95)
env = np.clip(env/(p95 if p95 > 0 else 1), 0, 1)
json.dump({"fps": FPS, "env": [round(float(x), 4) for x in env]}, open("envelope.json", "w"))
print(n, "images —", round(n/FPS, 2), "s — p95 =", round(float(p95), 5))
