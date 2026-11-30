# Versions CrazyGames des jeux Volkaz

Ce dossier contient les 6 jeux préparés pour être soumis à CrazyGames.
**Cette branche n'est pas faite pour être fusionnée dans `main`** : ce sont des
versions à part, destinées à CrazyGames uniquement. Le site garde ses propres
versions, en français et avec AdSense.

## Ce qu'il y a dans chaque dossier

| Dossier | Jeu | Taille du ZIP |
|---|---|---|
| `pulse-studio/` | Pulse Studio Tycoon | 236 Ko |
| `sainte-agathe/` | Sainte-Agathe : Hôpital Hanté | 415 Ko |
| `city-empire/` | City Empire | 203 Ko |
| `tv-empire/` | TV Empire Tycoon | 139 Ko |
| `zen/` | Zen Games | 98 Ko |
| `pulse-forge/` | Pulse Forge | 60 Ko |

Chaque dossier contient le jeu décompressé (modifiable), et le fichier `.zip`
du même nom est la version prête à téléverser telle quelle.

## Ce qui a été changé par rapport aux versions du site

Les exigences de CrazyGames imposaient cinq corrections, appliquées à tous les jeux :

1. **SDK CrazyGames v3 ajouté.** L'événement `gameplayStart` est obligatoire,
   même en Basic Launch. Aucun des jeux ne l'avait : c'était la cause probable
   du refus de Pulse Studio Tycoon.
2. **Plus aucune dépendance externe.** three.js et toutes les polices sont
   embarquées dans le dossier. CrazyGames impose des chemins relatifs.
3. **AdSense retiré.** Les publicités externes sont interdites. À la place, une
   couche maison : si la pub CrazyGames est disponible elle se lance, sinon le
   bonus est accordé quand même, pour qu'un bouton de pub ne soit jamais sans effet.
4. **Anglais par défaut**, via la locale du SDK, avec repli sur l'anglais.
   City Empire (733 textes) et TV Empire Tycoon (223 textes) ont été traduits
   intégralement ; les autres étaient déjà bilingues.
5. **Cross-promotion retirée** (`pp-more.js`), ainsi que le service worker et le
   manifeste PWA, inutiles dans une iframe de portail.

## Comment soumettre

developer.crazygames.com → nouveau jeu → type HTML5 → téléverser le `.zip`.
Orientation : paysage et portrait. Les 6 jeux font moins de 20 Mo, donc ils sont
éligibles à la page d'accueil mobile.

## Points à surveiller

- **Zen Games** ouvre une fenêtre « cadeau du jour » au premier lancement, avant
  le menu. CrazyGames n'autorise qu'un clic avant le gameplay : si un refus
  arrive, c'est le premier endroit à regarder.
- **Pulse Studio Tycoon** reste affiché dans une colonne de 560 px sur écran
  large. Jouable, mais une mise en page desktop augmenterait les chances au
  Full Launch.
- Le classement en ligne (Supabase) reste actif sur Pulse Studio Tycoon et se
  coupe tout seul sur Zen Games.
