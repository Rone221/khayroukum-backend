# Notes pour Claude

## Studio vidéo (publicités ALIF ACADEMIE, La Main du Bien, livres…)

Le dossier `video-studio/` contient les sources de toutes les vidéos déjà produites (une page HTML animée
par vidéo, rendue image par image) et les outils dans `video-studio/tools/`. Voir `video-studio/README.md`.
Les vidéos finies sont dans `videos-test/`.

Outils installés par le script d'installation de l'environnement cloud « khayroukum-backend » :
- Python : `/opt/videostudio/venv/bin/python` (piper-tts, faster-whisper, onnxruntime, opencv, pyworld, scipy, Pillow)
- Voix françaises Piper : `/opt/videostudio/models/piper/` (`fr_FR-tom-medium` homme, `fr_FR-siwis-medium` femme,
  `fr_FR-upmc-medium` : speaker 0 femme, 1 homme)
- Agrandissement ×4 : `/opt/videostudio/models/sr/RealESRGAN_x4.onnx` (`tools/upscale.py`)
- Profondeur (relief 2,5D) : `/opt/videostudio/models/depth/da2s.onnx` (Depth Anything V2 small)
- Whisper « small » déjà téléchargé (cache Hugging Face)
- Rendu : Playwright + Chromium (préinstallés) et ffmpeg ; `tools/render.js` (2D), `tools/gl.js` (WebGL, page servie en http)
- Anciens chemins conservés : `/home/user/MoneyPrinterTurbo/.venv` et `/home/user/MoneyPrinterTurbo/models` sont des liens vers `/opt/videostudio`.

Habitudes de travail :
- Toujours vérifier une voix de synthèse en la retranscrivant avec Whisper (`tools/words.py`) et refaire les prises douteuses.
- Caler les animations sur l'horodatage des mots de la voix (`tools/timeline.py`).
- Vérifier des images extraites du rendu final avant de livrer ; garder les textes dans les marges (~110 px de chaque côté).
- ALIF : pas de musique avec instruments par défaut (fond sonore ALIF fourni par l'utilisateur si demandé),
  ne jamais afficher, flouter ou animer de verset du Coran ; contact WhatsApp +221 78 145 09 09.
- Écrire les vidéos finies dans `videos-test/` et les sources dans `video-studio/<nom>/`, puis committer et pousser.
