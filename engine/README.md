Engine Köpfchen & Kohle (Stand 21.12.2026, W52)
Aufruf im Ordner engine/: pip install num2words pillow numpy; ffmpeg nötig.
  REEL_FONTS=fonts CRF=21 python3 -I w52.py stills|render [Name ...]
w52.py = Wochenskript (Specs, Captions, Kommentare), reel_k.py = Renderer (1080x1920, 30 fps, 12 s, Stimme als MP3 in voice/L_<Tag>.mp3), netto.py = Netto-Näherung 2026 Stkl. I.
Die Sprecherspuren werden NICHT im Repo gehalten (je Text genau eine ElevenLabs-Generierung).
Neue Woche: w52.py kopieren zu w53.py, Specs/Texte ersetzen.
