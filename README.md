# Sujet 15 — Reconnaissance des plaques d'immatriculation marocaines

**Module :** Vision par Ordinateur — **Monôme : Aya IDRISSI**

Localiser une plaque d'immatriculation marocaine sur une image de véhicule
et lire automatiquement ses caractères, **y compris la lettre arabe**,
puis présenter le résultat au format officiel :

```
12345 | أ | 6
 └─┬─┘   └┬┘ └┬┘
   │      │    └── code régional (préfecture / province)
   │      └─────── lettre arabe, indicatif de série
   └────────────── numéro de série (1 à 99999)
```

*(L'exemple ci-dessus est entièrement fictif.)*

## Problématique

Les systèmes de reconnaissance de plaques (ALPR) sont pensés le plus
souvent pour les plaques latines. La plaque marocaine pose un problème
spécifique : elle mélange chiffres latins, **une lettre arabe** et un
code régional, dans un format strict qu'on peut exploiter pour valider —
ou rejeter — une lecture. Ce mini-projet construit la chaîne complète :
localisation, redressement, lecture OCR bilingue et contrôle de
cohérence, avec une évaluation quantitative honnête des taux de réussite.

## Méthode (résumé)

1. **Localisation** — méthode classique : Canny + fermeture
   morphologique, contours filtrés par aire et rapport largeur/hauteur
   (2,0 à 5,5), tri par score. Interface optionnelle pour un détecteur
   pré-entraîné type YOLO (`DetecteurYOLO`, aucun poids fourni).
2. **Redressement et prétraitement** — transformation de perspective
   vers 520 × 110 px, niveaux de gris, CLAHE, seuillage adaptatif,
   morphologie ; segmentation par composantes connexes disponible.
3. **Reconnaissance** — EasyOCR (arabe + anglais) par défaut, Tesseract
   en alternative ; réordonnancement des blocs de gauche à droite.
4. **Mise en forme et cohérence** — format officiel, série 1–99999,
   lettre dans la liste des séries connues, code régional plausible
   (1–99), conversion des chiffres orientaux.

Détail complet : [`docs/methode.md`](docs/methode.md).

## Installation

Prérequis : Python 3.10+.

```bash
git clone <url-du-depot>
cd vision-plaques-marocaines
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Pour le moteur Tesseract (optionnel) : installer aussi le binaire
système et les données arabes, par ex. sous Debian/Ubuntu :
`sudo apt install tesseract-ocr tesseract-ocr-ara`.

## Exécution

### Ligne de commande

```bash
# Lecture simple
python main.py --image data/photos/voiture_01.jpg

# Choix du moteur OCR + images intermédiaires de débogage
python main.py --image photo.jpg --ocr-engine easyocr --debug-dir debug/

# Résultat écrit dans un fichier
python main.py --image photo.jpg --output resultat.txt
```

Options : `--image` (obligatoire), `--output`, `--debug-dir`,
`--ocr-engine {auto,easyocr,tesseract}`.

### Évaluation

Préparer un CSV de vérité terrain (voir `data/README.md`) et un CSV de
prédictions au même format, puis :

```bash
python -m src.evaluate --verite data/verite_terrain.csv --predictions predictions.csv
```

Métriques : taux de localisation, exactitude au caractère (Levenshtein)
et exactitude à la plaque entière (objectif indicatif du sujet : > 80 %).

### Tests

```bash
pytest tests/
# Sans pytest, exécution directe possible :
python tests/test_format_plate.py
python tests/test_synthetic.py
```

Les tests qui exigent OpenCV sont ignorés proprement si la dépendance
manque.

### Démo web (vitrine)

Le dossier `web/` contient un site statique de présentation du projet
(voir « Hébergement Netlify »). Il permet d'afficher une image choisie
par l'utilisateur, mais **il ne fait pas la reconnaissance en ligne** :
l'OCR Python tourne en local. Pour le visualiser :
ouvrir `web/index.html` dans un navigateur, ou servir le dossier avec
`python -m http.server --directory web`.

## Structure du dépôt

```
.
├── README.md                  # ce fichier
├── requirements.txt
├── netlify.toml               # publication Netlify du dossier web/
├── main.py                    # CLI : image -> plaque formatée
├── src/
│   ├── detection.py           # localisation (contours + rapport, YOLO en option)
│   ├── preprocessing.py       # redressement, prétraitement, segmentation
│   ├── ocr.py                 # EasyOCR / Tesseract, lettre arabe
│   ├── format_plate.py        # format officiel + cohérence (stdlib uniquement)
│   ├── pipeline.py            # enchaînement complet + mode debug
│   └── evaluate.py            # métriques d'évaluation
├── tests/
│   ├── test_format_plate.py   # format et cohérence (sans dépendance lourde)
│   └── test_synthetic.py      # plaque synthétique générée par code
├── docs/
│   └── methode.md             # état de l'art, méthode, limites, extension
├── data/
│   ├── README.md              # protocole de collecte (accords, format CSV)
│   └── exemple_verite_terrain.csv  # valeurs fictives, pour le format
└── web/                       # site vitrine / démo (statique)
    ├── index.html
    ├── style.css
    └── app.js
```

## Données

Dataset public de plaques marocaines si disponible (licence à vérifier)
+ **au moins 50 photos de véhicules prises par l'étudiante, avec
l'accord des propriétaires**. Aucune vraie photo ni vraie plaque n'est
versionnée dans ce dépôt (voir `data/README.md` et `.gitignore`).

## Résultats et limites

Les résultats quantitatifs seront reportés ici et dans le rapport après
la campagne d'évaluation sur le jeu annoté (localisation, caractère,
plaque entière, par moteur OCR). Limites déjà identifiées : sensibilité
de la méthode classique aux plaques inclinées / sales / de nuit, lettre
arabe comme principale source d'erreur, lenteur d'EasyOCR sur CPU.
Un résultat inférieur à l'objectif, bien analysé, reste acceptable.

**Extension choisie :** comparaison de deux moteurs OCR (EasyOCR vs
Tesseract) à pipeline constant — voir `docs/methode.md`.

## Hébergement Netlify

Le site vitrine (`web/`) est prêt pour Netlify :

- via l'interface Netlify : « Import from Git », sélectionner ce dépôt —
  le fichier `netlify.toml` à la racine fixe déjà le dossier publié
  (`publish = "web"`), aucune commande de build n'est nécessaire ;
- ou par glisser-déposer du dossier `web/` dans Netlify Drop.

Le code Python n'est pas hébergé sur Netlify : la reconnaissance
s'exécute en local via la CLI ci-dessus.

## Échéances et livrables

- **Date limite de remise : jeudi 31 décembre 2026.**
- **Soutenance :** 10 minutes + questions, semaine du **4 au 8 janvier 2027**.
- Livrables : ce dépôt Git (code Python documenté + README), rapport de
  10 à 15 pages, vidéo de démonstration de 2 à 3 minutes.
- Barème (/20) : méthode 6, résultats et évaluation quantitative 5,
  code 3, rapport 3, soutenance 3.
