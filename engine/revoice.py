"""W53 neu vertont (27.12.2026): laengere Sprechtexte, Bild unveraendert, Reel-Laenge folgt der Stimme.
Aufruf in engine/:  REEL_FONTS=fonts CRF=21 python3 revoice.py Name   (Stimmen in voice/L2_<Tag>.mp3, nicht im Repo)"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w53, reel_k

nm = sys.argv[1]; d = w53.R[nm]; mp3 = f"voice/L2_{d['voice']}.mp3"
v = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
tempo = min(max(v / 15.0, 1.0), 1.19)                    # Ziel rund 15 s Sprechzeit, hoechstens 1,19-fach
dur = max(12.0, math.ceil((v / tempo + 0.5) * 10) / 10)  # Stimme nie abschneiden
reel_k.DUR = dur; reel_k.N = int(round(reel_k.FPS * dur))
os.makedirs("out", exist_ok=True)
reel_k.build_voice(nm, d["spec"], mp3, d["ph"], f"../videos/KK_Kohle_{nm}_v2.mp4", tempo=tempo)
print(nm, f"stimme {v:.2f}s tempo {tempo:.3f} dauer {dur}s")
