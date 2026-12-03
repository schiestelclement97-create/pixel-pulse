import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

# ---- Épisode 2 : « Tu as un deuxième cerveau dans le ventre » ----
SENTENCES = [
 ("Dans ton ventre, il y a des neurones.", ["Dans ton ventre,", "il y a des NEURONES."]),
 ("Quatre cents à six cents millions de neurones.", ["400 à 600 MILLIONS", "de neurones."]),
 ("Autant que dans ta moelle épinière.", ["Autant que dans", "ta moelle épinière."]),
 ("C'est pour ça qu'on l'appelle le deuxième cerveau :", ["C'est pour ça qu'on l'appelle", "le DEUXIÈME CERVEAU :"]),
 ("ton intestin décide tout seul, il n'attend pas l'avis d'en haut.", ["ton intestin décide tout seul,", "il n'attend pas", "l'avis d'en haut."]),
 ("Il mesure deux à quatre mètres pendant que tu es vivant.", ["Il mesure 2 à 4 mètres", "pendant que tu es vivant."]),
 ("Les sept mètres des livres d'école ?", ["Les 7 mètres", "des livres d'école ?"]),
 ("C'est mesuré juste après la mort, quand tout se relâche.", ["C'est mesuré", "juste après la mort,", "quand tout se relâche."]),
 ("Et sa surface, on t'a dit un terrain de tennis.", ["Et sa surface, on t'a dit", "un TERRAIN DE TENNIS."]),
 ("Faux.", ["FAUX."]),
 ("Des chercheurs l'ont vraiment mesurée :", ["Des chercheurs", "l'ont vraiment mesurée :"]),
 ("trente à quarante mètres carrés.", ["30 à 40 m² seulement."]),
 ("La moitié d'un terrain de badminton.", ["La moitié d'un", "terrain de BADMINTON."]),
 ("Déjà pas mal pour un tuyau.", ["Déjà pas mal", "pour un tuyau."]),
 ("Mais l'organe le plus gourmand de ton corps, ce n'est pas lui.", ["Mais l'organe", "le plus GOURMAND de ton corps,", "ce n'est pas lui."]),
 ("Abonne-toi, partie trois !", ["Abonne-toi,", "partie 3 !"]),
]
GAP = {".":0.18, "?":0.30, "!":0.32, ":":0.14, ",":0.10}

k = Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
voice = 0.30*k.get_voice_style("ff_siwis") + 0.60*k.get_voice_style("am_puck") + 0.10*k.get_voice_style("am_liam")

SR = 24000
chunks, timeline, t = [], [], 0.0
def syl(s):
    import re
    return max(1, len(re.findall(r'[aeiouyàâéèêëîïôöùûü]+', s.lower())))

for text, subs in SENTENCES:
    speed = 1.10 if text.rstrip().endswith("!") else 1.04
    s, sr = k.create(text, voice=voice, speed=speed, lang="fr-fr")
    assert sr == SR, sr
    dur = len(s)/SR
    tot = sum(syl(x) for x in subs); st = t
    for x in subs:
        d = dur*syl(x)/tot
        timeline.append({"text": x, "start": round(st,3), "end": round(st+d,3)})
        st += d
    chunks.append(s)
    gap = GAP.get(text.rstrip()[-1], 0.15)
    chunks.append(np.zeros(int(gap*SR), dtype=s.dtype))
    t += dur + gap

audio = np.concatenate(chunks)
sf.write("pipo_ep2_raw.wav", audio, SR)
json.dump({"total": round(len(audio)/SR,3), "subs": timeline}, open("timeline.json","w"), ensure_ascii=False, indent=1)
print("durée totale:", round(len(audio)/SR,2), "s —", len(timeline), "sous-titres")
