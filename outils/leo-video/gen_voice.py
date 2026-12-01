import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

# Narratrice de la serie "Les histoires de Leo" : douce, lente, chaleureuse.
# Voix = ff_siwis pur (seule voix francaise de Kokoro), vitesse 0,92.
SENTENCES = [
 (1, "Ce soir, Leo doit dormir tout seul.",               ["Ce soir, Léo doit", "dormir tout seul."]),
 (1, "C'est l'heure de dormir.",                      ["C'est l'heure de dormir."]),
 (1, "Leo eteint la lumiere.",                         ["Léo éteint la lumière."]),
 (2, "D'un coup, la chambre devient toute noire.",     ["D'un coup,", "la chambre devient toute noire."]),
 (2, "Les ombres ont des formes bizarres.",               ["Les ombres ont", "des formes bizarres."]),
 (2, "Leo a un petit peu peur.",                       ["Léo a un petit peu peur."]),
 (3, "Alors il respire tout doucement.",               ["Alors il respire", "tout doucement."]),
 (3, "Un... deux... trois.",                           ["Un… deux… trois."]),
 (3, "Et la peur devient toute petite.",               ["Et la peur", "devient toute petite."]),
 (4, "Leo allume sa veilleuse etoile.",                ["Léo allume", "sa veilleuse étoile."]),
 (4, "La chambre brille comme un calin.",              ["La chambre brille", "comme un câlin."]),
 (5, "Le noir, c'est juste la lumiere qui dort.",      ["Le noir, c'est juste", "la lumière qui dort."]),
 (5, "Bonne nuit, Leo.",                               ["Bonne nuit, Léo."]),
 (5, "Abonne-toi pour la prochaine histoire de Leo !", ["Abonne-toi pour", "la prochaine histoire de Léo !"]),
]
GAP = {".":0.42, "?":0.46, "!":0.40, ":":0.22, ",":0.18}

k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
voice = k.get_voice_style("ff_siwis")
SR = 24000
syl = lambda s: max(1, len(re.findall(r'[aeiouyàâéèêëîïôöùûü]+', s.lower())))

chunks, subs, sents, t = [], [], [], 0.0
for scene, text, parts in SENTENCES:
    s, sr = k.create(text, voice=voice, speed=0.92, lang="fr-fr")
    assert sr == SR, sr
    dur = len(s) / SR
    sents.append({"scene": scene, "start": round(t, 3), "end": round(t + dur, 3)})
    tot = sum(syl(x) for x in parts); st = t
    for x in parts:
        d = dur * syl(x) / tot
        subs.append({"text": x, "start": round(st, 3), "end": round(st + d, 3)})
        st += d
    chunks.append(s)
    gap = GAP.get(text.rstrip()[-1], 0.30)
    chunks.append(np.zeros(int(gap * SR), dtype=s.dtype))
    t += dur + gap

audio = np.concatenate(chunks)
sf.write("leo_ep1_raw.wav", audio, SR)
json.dump({"total": round(len(audio)/SR, 3), "subs": subs, "sents": sents},
          open("timeline.json", "w"), ensure_ascii=False, indent=1)
print("duree:", round(len(audio)/SR, 2), "s —", len(subs), "sous-titres")
