# Le scenius mode de Paris

Carte interactive des lieux qui rendent une pratique de mode possible à Paris : tissus et merceries, fablabs et ateliers, écoles, bibliothèques et musées, scènes et tiers-lieux, incubateurs, salons et concept stores. Le plan couvre Paris et ses 29 communes limitrophes.

**Voir la carte :** https://djibvoyez-boop.github.io/scenius-mode-paris/

- des lieux à Paris et dans les communes limitrophes (Aubervilliers, Pantin, Saint-Ouen, Saint-Denis, Montreuil, Bagnolet, Boulogne-Billancourt, Montrouge), avec pour chacun ce qu'il apporte, ses domaines et sa distance à l'Atelier Chardon Savard
- deux lectures : par catégorie ou par domaine, les quatre repères du cours (personnel, pédagogique, physique, institutionnel)
- cinq dérives à pied, un calendrier, une liste « Hors carte » et des « Sites importants » (formalités, propriété des créations, accompagnement, filière)
- un bouton « Ajouter un lieu » : recherche d'adresse (Géoplateforme de l'IGN) ou point placé à la main, domaines, liens ; les ajouts restent dans le navigateur

Relevé de décembre 2026. Les positions sont indicatives : l'adresse fait foi. Les lieux marqués « à vérifier » n'ont pas pu être confirmés.

## Mettre à jour

Les données sont dans `src/places.json` (lieux, dérives, calendrier, hors carte, sites importants dans `liens`). Après modification :

```
cd src
python3 build.py
```

Le script régénère `index.html` à la racine.

## Fond de plan

Contours des arrondissements : Code for America, [click_that_hood](https://github.com/codeforamerica/click_that_hood). Contours de Paris et des 29 communes limitrophes (`src/geo/communes-limitrophes.geojson`) : [france-geojson](https://github.com/gregoiredavid/france-geojson). Seine tracée à la main dans Paris et le long des limites des communes riveraines au-delà ; canal tracé à la main.
