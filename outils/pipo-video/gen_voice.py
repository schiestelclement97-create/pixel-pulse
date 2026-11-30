import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

SENTENCES = [
 ("Ouvre la bouche.", ["Ouvre la bouche."]),
 ("Là, maintenant, tu fabriques de la salive :", ["Là, maintenant,", "tu fabriques de la salive :"]),
 ("entre un demi-litre et un litre et demi par jour.", ["entre un demi-litre", "et un litre et demi par jour."]),
 ("Tu l'avales sans t'en rendre compte.", ["Tu l'avales", "sans t'en rendre compte."]),
 ("Et elle tombe où ?", ["Et elle tombe où ?"]),
 ("Dans un bain d'acide.", ["Dans un BAIN D'ACIDE."]),
 ("À jeun, ton estomac est à pH un virgule cinq.", ["À jeun, ton estomac", "est à pH 1,5."]),
 ("En laboratoire, on a plongé une lame de rasoir dans de l'acide gastrique reconstitué :", ["En laboratoire,", "on a plongé une lame de rasoir", "dans de l'acide gastrique :"]),
 ("Vingt-quatre heures plus tard, elle avait perdu un tiers de son poids.", ["24 heures plus tard,", "elle avait perdu", "un tiers de son poids."]),
 ("Rongée.", ["Rongée."]),
 ("Alors pourquoi ton estomac ne se mange pas lui-même ?", ["Alors pourquoi ton estomac", "ne se mange pas lui-même ?"]),
 ("Parce qu'il triche.", ["Parce qu'il TRICHE."]),
 ("Les cellules de sa surface sont remplacées en trois jours.", ["Les cellules de sa surface", "sont remplacées en 3 jours."]),
 ("Trois jours.", ["TROIS JOURS."]),
 ("Il se refait une peau neuve avant que l'acide ait le temps de gagner.", ["Il se refait une peau neuve", "avant que l'acide", "ait le temps de gagner."]),
 ("Et juste en dessous, il y a quelque chose d'encore plus bizarre :", ["Et juste en dessous,", "il y a encore plus bizarre :"]),
 ("un deuxième cerveau.", ["un DEUXIÈME CERVEAU."]),
 ("Abonne-toi, c'est la partie deux !", ["Abonne-toi,", "c'est la partie 2 !"]),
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
    # per-subtitle split, proportional to syllables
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
sf.write("pipo_ep1_raw.wav", audio, SR)
json.dump({"total": round(len(audio)/SR,3), "subs": timeline}, open("timeline.json","w"), ensure_ascii=False, indent=1)
print("durée totale:", round(len(audio)/SR,2), "s —", len(timeline), "sous-titres")
