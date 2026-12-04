# Chaîne de production des histoires de Léo

Même principe que `outils/pipo-video/`, mais pour la chaîne enfants 3-6 ans :
une vidéo 1080×1920 30 i/s fabriquée entièrement dans le bac à sable, sans
service payant. Ce dossier est un outil, il n'est publié sur aucune page du site.

## 1. La voix (Kokoro, gratuite)

```
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -O https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
apt-get install -y espeak-ng && pip install kokoro-onnx soundfile --break-system-packages
```

Narratrice = `ff_siwis` pur, `lang="fr-fr"`, vitesse 0,92 (plus lente que Pipo :
le public a 3 à 6 ans). Les silences entre phrases sont longs exprès (0,42 s
après un point) pour laisser respirer les images.

Masterisation ensuite :

```
ffmpeg -i brut.wav -af "highpass=f=80,equalizer=f=220:t=q:w=1.1:g=1.8,\
equalizer=f=4500:t=q:w=1.3:g=-1.5,\
acompressor=threshold=-19dB:ratio=2.2:attack=15:release=220:makeup=1.5,\
loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -ac 1 voix.wav
```

`gen_voice.py` écrit `timeline.json` : le minutage de chaque sous-titre **et**
de chaque phrase, avec son numéro de scène. Les bornes des 5 scènes sont donc
calculées sur la durée réelle de la voix, jamais écrites à la main.

## 2. La vidéo

`scene.html` contient Léo (fiche `FICHE-LEO.md`) et sa chambre : lit, table de
nuit, veilleuse étoile, fenêtre avec lune et étoiles, poster, étagère, tapis.
Cinq états de lumière et cinq poses, interpolés en 0,9 s autour de chaque
changement de scène — donc pas de coupe sèche. `window.renderAt(t)` place tout
à l'instant t, sans animation autonome : le rendu est reproductible.

```
npm install three@0.160.0
python3 -m http.server 8765 --bind 127.0.0.1 &   # les modules ES ne marchent pas en file://
node render.js                                    # ~4 min pour 31 s de vidéo
node render.js 20,300,800                         # juste quelques images, pour vérifier
ffmpeg -framerate 30 -i frames/%05d.jpg -i voix.wav -c:v libx264 -crf 19 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart sortie.mp4
```

Chromium doit être lancé avec `--no-proxy-server`.

## 3. Pour un nouvel épisode

Changer uniquement `SENTENCES` dans `gen_voice.py` (avec le numéro de scène de
chaque phrase), puis, dans `scene.html`, les tables `CAM`, `LIGHT`, `LEOP` si le
décor change, et le texte de la morale. Léo lui-même ne bouge pas d'un épisode
à l'autre : c'est ce qui fait la série.

Pas de musique dans le fichier livré : elle est ajoutée dans CapCut.

## 4. Épisodes produits

- **Épisode 1 — « Léo a peur du noir »** (04/12/2026) : 31 s, 23 sous-titres,
  voix de 30,56 s. Livré en MP4 + MP3 + SRT.

Correctif du 04/12/2026 : la visière de la casquette était tracée sur l'arrière
du crâne (`thetaStart` à 0,70 π, soit autour de −Z) et noyée sous la calotte —
Léo portait de fait un bonnet, ce que la fiche interdit. Elle est maintenant
centrée sur +Z, plus large que la calotte et inclinée de 0,34 rad, donc lisible
de face.
