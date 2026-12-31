"""Reel mit festem Untertitelfeld bauen (Layout-Zone y 380-1215, Feld y 1240-1430, x 120-960).
Aufruf in engine/:  REEL_FONTS=fonts CRF=21 python3 make_reel_sub.py Do31 [Ausgabe.mp4]   (Stimme voice/L2_<Tag>.mp3, Text subs_texts.py)"""
import os, sys, math, subprocess
os.environ.setdefault("REEL_TOP", "380"); os.environ.setdefault("REEL_BOT", "1215")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w53, reel_k, subs
tag = sys.argv[1]; key = [k for k in w53.R if k.startswith(tag + "_")][0]; d = w53.R[key]
out = sys.argv[2] if len(sys.argv) > 2 else f"../videos/KK_Kohle_{key}_v3.mp4"
mp3 = f"voice/L2_{d['voice']}.mp3"
v = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
tempo = min(max(v / 15.0, 1.0), 1.19); dur = max(12.0, math.ceil((v / tempo + 0.5) * 10) / 10)
reel_k.DUR = dur; reel_k.N = int(round(reel_k.FPS * dur)); os.makedirs("out", exist_ok=True)
tmp = f"out/{tag}_u.mp4"
reel_k.build_voice(key, d["spec"], mp3, d["ph"], tmp, tempo=tempo)
subs.build(tmp, tag, out); print("fertig", out, f"{dur}s")
