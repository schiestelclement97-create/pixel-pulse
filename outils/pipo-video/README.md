# Chaîne de production des Shorts Pipo

Tout ce qu'il faut pour fabriquer un Short Pipo (vidéo 1080×1920 30 i/s + voix) sans dépendre
d'un service payant. Rien ici n'est publié sur le site : ce dossier est un outil, pas une page.

## 1. La voix (Kokoro, gratuite, toujours la même)

Modèle à télécharger une fois (HuggingFace est bloqué, GitHub ne l'est pas) :

```
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
apt-get install -y espeak-ng && pip install kokoro-onnx soundfile --break-system-packages
```

Voix de Pipo = mélange `ff_siwis` 30 % + `am_puck` 60 % + `am_liam` 10 %, `lang="fr-fr"`,
vitesse 1,04 (1,10 si la phrase finit par « ! »). Voir `gen_voice.py`.

Traitement audio appliqué ensuite (fiche personnage) :

```
ffmpeg -i brut.wav -af "highpass=f=70,equalizer=f=180:t=q:w=1.2:g=2.5,\
equalizer=f=3200:t=q:w=1.2:g=-2.5,equalizer=f=7500:t=q:w=1.2:g=-2,\
acompressor=threshold=-18dB:ratio=2.5:attack=12:release=180:makeup=1.5,\
aecho=0.85:0.9:35|60:0.12|0.07,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -ac 1 voix.wav
```

`gen_voice.py` écrit aussi `timeline.json` : le minutage de chaque sous-titre, calculé sur la
durée réelle de chaque phrase générée.

## 2. Le lip-sync

`gen_envelope.py` lit `voix.wav` et écrit `envelope.json` : l'ouverture de la bouche suit la
puissance (RMS) de la voix, image par image, normalisée sur le 95ᵉ centile. La bouche ne
s'ouvre donc jamais sur du silence.

## 3. La vidéo

`scene.html` reprend la géométrie exacte de la fiche personnage (corps 2,5 × 3,3 × 2,15 u,
lunettes, écharpe, ventre, reflet, joues) en Three.js, plus le décor : dégradé #7ED6DF → #FFF4D6,
bulles, pilule de titre, cartes d'info, sous-titres. `window.renderAt(t)` place tout à l'instant t
— aucune animation autonome, donc le rendu est reproductible image par image.

`render.js` capture les 30 images par seconde dans Chromium (Playwright) :

```
npm install three@0.160.0
python3 -m http.server 8765 --bind 127.0.0.1 &   # les modules ES ne marchent pas en file://
node render.js                                    # ~4 min pour 41 s de vidéo
ffmpeg -framerate 30 -i frames/%05d.jpg -i voix.wav -c:v libx264 -crf 19 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart sortie.mp4
```

Chromium doit être lancé avec `--no-proxy-server` (sinon il passe par le proxy et n'atteint pas
le serveur local).

## 4. Pour un nouvel épisode

Changer uniquement : la liste `SENTENCES` dans `gen_voice.py`, les `CARDS` et le titre de la série
dans `render.js` / `scene.html`. Le reste ne bouge pas — c'est ce qui garantit que Pipo est
identique d'une vidéo à l'autre.

## 5. Épisodes produits

| # | Titre | Durée | Branche |
|---|-------|-------|---------|
| 1 | Ton estomac est un bain d'acide | 41 s | `pipo-video-pipeline` |
| 2 | Tu as un 2e cerveau dans le ventre | 34 s | `pipo-episode-2` |

Les scripts des parties 3 à 5 sont dans le doc « Pipo — série Dans ton corps, maintenant ».
Vérifier chaque chiffre dans sa source avant de le faire dire à Pipo : pour la partie 2, deux
chiffres du script ont dû être corrigés (intestin grêle 2–4 m et non 3–5 m chez le vivant ;
surface 30–40 m² et non 30 m²).
