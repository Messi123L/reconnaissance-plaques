"""Point d'entrée en ligne de commande du projet (Sujet 15).

Exemples d'utilisation :

    # Lire la plaque d'une photo de véhicule
    python main.py --image data/photos/voiture_01.jpg

    # Choisir le moteur OCR et enregistrer les images de débogage
    python main.py --image photo.jpg --ocr-engine easyocr --debug-dir debug/

    # Écrire le résultat formaté dans un fichier texte
    python main.py --image photo.jpg --output resultat.txt

Le résultat affiché suit le format officiel marocain, par exemple :
``12345 | أ | 6``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.pipeline import traiter_fichier


def construire_analyseur() -> argparse.ArgumentParser:
    """Construit l'analyseur d'arguments de la CLI."""
    analyseur = argparse.ArgumentParser(
        description="Localise et lit une plaque d'immatriculation marocaine sur une image."
    )
    analyseur.add_argument("--image", required=True, help="Chemin de l'image du véhicule")
    analyseur.add_argument(
        "--output",
        default=None,
        help="Fichier texte où écrire la plaque formatée (défaut : affichage seul)",
    )
    analyseur.add_argument(
        "--debug-dir",
        default=None,
        help="Dossier où enregistrer les images intermédiaires (localisation, plaque redressée, binaire)",
    )
    analyseur.add_argument(
        "--ocr-engine",
        choices=["auto", "easyocr", "tesseract"],
        default="auto",
        help="Moteur OCR à utiliser (défaut : auto)",
    )
    return analyseur


def main(argv: list[str] | None = None) -> int:
    """Exécute la pipeline sur l'image demandée ; retourne un code de sortie."""
    args = construire_analyseur().parse_args(argv)
    resultat = traiter_fichier(
        args.image, moteur_ocr=args.ocr_engine, dossier_debug=args.debug_dir
    )

    if not resultat.plaque_trouvee:
        print("Plaque : non localisée")
        for erreur in resultat.erreurs:
            print(f"  - {erreur}")
        return 1

    print(f"Plaque localisée (score : {resultat.score_localisation:.2f}, boîte : {resultat.boite})")
    print(f"Texte OCR brut ({resultat.moteur_ocr or 'aucun moteur'}) : {resultat.texte_ocr!r}")
    if resultat.confiance_ocr >= 0:
        print(f"Confiance OCR : {resultat.confiance_ocr:.1%}")
    plaque = resultat.plaque_formatee
    print(f"Plaque formatée : {plaque if plaque else '(lecture incohérente ou incomplète)'}")
    for erreur in resultat.erreurs:
        print(f"  ! {erreur}")

    if args.output:
        Path(args.output).write_text((plaque or "") + "\n", encoding="utf-8")
        print(f"Résultat écrit dans : {args.output}")
    return 0 if plaque and resultat.plaque and resultat.plaque.est_valide else 2


if __name__ == "__main__":
    sys.exit(main())
