"""W52 (21.-27.12.2026): 7 Kohle-Reels, Slot 17:00 Berlin. Rechnung: netto.py (Stkl. I, kinderlos, ohne KiSt, 2026), ETF-Formel (Einzahlung Monatsbeginn, monatl. Verzinsung)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("REEL_FONTS", "fonts")
import netto as N
Bs = [2500, 3500, 4500, 5500]
def n(b): return N.netto(b)["netto"]
def de(x, d=0):
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s
def r0(x): return int(x + 0.5)
def jahres(b, bonus):
    A = 12*b + bonus
    rvb = min(A, 12*N.BBG_RV); kvb = min(A, 12*N.BBG_KV)
    rv = rvb*N.RV; av = rvb*N.AV; kv = kvb*N.KV; pv = kvb*N.PV
    zve = A - N.WK - N.SA - (rv + kvb*N.KV_BASIS + pv)
    e = N.est(zve); s = N.soli(e)
    return A - e - s - (rv + av + kv + pv)
def fv(m, r, yrs):
    i = (1+r)**(1/12)-1; k = yrs*12
    return m*((1+i)**k-1)/i*(1+i)
def lump(r, y): return 10000*(1+r)**y

CALC = "Netto: Eigenrechnung ca. · Stkl. I, kinderlos, ohne KiSt · Tarif und Abgaben 2026"
ETFS = "Szenarien vor Steuern und Kosten · Beispielrechnung: keine Anlageberatung"
SRC_NETTO = ("Quelle: Eigenrechnung nach § 32a EStG (Tarif 2026) und Sozialversicherungssätzen 2026 (DRV, GKV-Spitzenverband). "
  "Näherung: Online-Rechner weichen je nach Annahme um einige Dutzend Euro ab. Vergleich: Stiftung Warentest nennt für 4.000 € brutto 2.608,25 € netto, unsere Rechnung 2.606 €.")
TAG_N = "#netto #brutto #gehalt #finanzen #geldtipps"
TAG_E = "#etf #sparplan #geldtipps #finanzen #altersvorsorge"
R = {}

def row(b, txt): return ("dot", f"{de(b)} € brutto: {txt}")
# ---------- Mo21 ----------
m = [n(b+100)-n(b) for b in Bs]
R["Mo21_1700_Mehr_Brutto"] = dict(
  spec=[("h",[("100 € mehr Brutto.",84)]), ("h",[("Davon kommen *ca. "+str(r0(m[1]))+" €* an.",64)]), ("gap",26),
        ("list",[row(b, f"+{r0(x)} €") for b,x in zip(Bs,m)],40,92), ("gap",10), ("src","Mehr Netto pro 100 € mehr Brutto\n"+CALC+"\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Wie viel *bleibt* bei dir?",38)],
  voice="Mo21", ph=1.0,
  doppel="100 € mehr Brutto: Wie viel kommt netto an",
  caption=f"100 € mehr Brutto: Wie viel kommt netto an? ↓\n\nBeispielrechnung (Gehaltserhöhung um 100 € brutto im Monat): bei {de(Bs[0])} € brutto ca. +{r0(m[0])} € netto, bei {de(Bs[1])} € ca. +{r0(m[1])} €, bei {de(Bs[2])} € ca. +{r0(m[2])} €, bei {de(Bs[3])} € ca. +{r0(m[3])} €. Je höher das Brutto, desto kleiner der Anteil, der ankommt.\n\nSteuerklasse I, kinderlos, ohne Kirchensteuer, gesetzlich versichert, Tarif und Abgaben 2026. Keine Steuer- oder Anlageberatung.\n\n{SRC_NETTO}\n\nSpeicher dir das. Schick es jemandem, der über eine Gehaltserhöhung verhandelt.\nWie viel bleibt bei dir?\n\n{TAG_N}",
  comment=f"Bei {de(Bs[1])} € brutto bleiben von 100 € mehr ca. {r0(m[1])} € netto. Wie hoch war deine letzte Gehaltserhöhung, und wie viel davon ist angekommen?")
# ---------- Di22 ----------
h = [n(b)/(40*52/12) for b in Bs]
R["Di22_1700_Netto_pro_Stunde"] = dict(
  spec=[("h",[("Was verdienst du",80)]), ("h",[("netto pro *Stunde*?",80)]), ("gap",26),
        ("list",[row(b, f"ca. {de(x,2)} €") for b,x in zip(Bs,h)],40,92), ("gap",10), ("src","Netto geteilt durch 173 Std./Monat (40-Std.-Woche)\n"+CALC+"\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Wo *liegst* du?",38)],
  voice="Di22", ph=2.2, doppel="Was verdienst du netto pro Stunde",
  caption=f"Was verdienst du netto pro Stunde? ↓\n\nBeispielrechnung bei einer 40-Stunden-Woche (ca. 173 Arbeitsstunden im Monat): {de(Bs[0])} € brutto = ca. {de(h[0],2)} € netto pro Stunde, {de(Bs[1])} € = ca. {de(h[1],2)} €, {de(Bs[2])} € = ca. {de(h[2],2)} €, {de(Bs[3])} € = ca. {de(h[3],2)} €. Brutto pro Stunde wären es {de(Bs[0]/(40*52/12),2)} €, {de(Bs[1]/(40*52/12),2)} €, {de(Bs[2]/(40*52/12),2)} € und {de(Bs[3]/(40*52/12),2)} €.\n\nSteuerklasse I, kinderlos, ohne Kirchensteuer, 2026. Keine Beratung.\n\n{SRC_NETTO}\n\nSpeicher dir das. Schick es jemandem, der seinen Stundenlohn nie ausgerechnet hat.\nWo liegst du?\n\n{TAG_N}",
  comment=f"Bei {de(Bs[1])} € brutto sind es ca. {de(h[1],2)} € netto pro Stunde. Hast du deinen Stundenlohn schon mal ausgerechnet?")
# ---------- Mi23 ----------
def card(y): return ("NACH "+str(y)+" JAHREN", [f"{p} %: {de(r0(lump(p/100,y)))} €" for p in (3,5,7)])
R["Mi23_1700_Einmalig_10000"] = dict(
  spec=[("h",[("10.000 € einmal angelegt.",70)]), ("h",[("Was wird *daraus*?",76)]), ("gap",22),
        ("kv",[card(10),card(20),card(30)]), ("gap",6), ("src",ETFS), ("gap",12), ("sub","Wie lange *wartest* du?",38)],
  voice="Mi23", ph=3.3, doppel="10.000 € einmal angelegt",
  caption=f"10.000 € einmal angelegt: Was wird daraus? ↓\n\nBeispielrechnung (einmalige Anlage, keine weiteren Einzahlungen, jährliche Verzinsung, vor Steuern und Kosten): nach 10 Jahren {de(r0(lump(.03,10)))} € bei 3 %, {de(r0(lump(.05,10)))} € bei 5 %, {de(r0(lump(.07,10)))} € bei 7 %. Nach 20 Jahren {de(r0(lump(.03,20)))} / {de(r0(lump(.05,20)))} / {de(r0(lump(.07,20)))} €. Nach 30 Jahren {de(r0(lump(.03,30)))} / {de(r0(lump(.05,30)))} / {de(r0(lump(.07,30)))} €.\n\nDie Renditen sind Szenarien, keine Prognose und keine Garantie. Reale Erträge schwanken, Verluste sind möglich. Keine Anlageberatung.\n\nQuelle: Eigenrechnung (Zinseszinsformel 10.000 € × (1 + Rendite)^Jahre).\n\nSpeicher dir das. Schick es jemandem, der sein Geld nur liegen lässt.\nWie lange würdest du warten?\n\n{TAG_E}",
  comment=f"Aus 10.000 € werden nach 30 Jahren bei 5 % rund {de(r0(lump(.05,30)))} €. Bei 3 % sind es {de(r0(lump(.03,30)))} €, bei 7 % {de(r0(lump(.07,30)))} €. Welche Rendite hältst du für realistisch?")
# ---------- Do24 ----------
wg = [jahres(b,1000)-jahres(b,0) for b in Bs]
R["Do24_1700_Weihnachtsgeld"] = dict(
  spec=[("h",[("1.000 € *Weihnachtsgeld*",72)]), ("h",[("brutto. Was bleibt?",72)]), ("gap",26),
        ("list",[("dot", f"{de(b)} € Monatsbrutto: ca. {r0(x)} €") for b,x in zip(Bs,wg)],38,92), ("gap",10), ("src","Netto von 1.000 € Sonderzahlung, Jahresrechnung\n"+CALC+"\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Wie viel *bleibt* bei dir?",38)],
  voice="Do24", ph=4.4, doppel="1.000 € Weihnachtsgeld brutto",
  caption=f"1.000 € Weihnachtsgeld brutto: Was bleibt netto? ↓\n\nBeispielrechnung (Sonderzahlung zusätzlich zum Monatsgehalt, Differenz der Jahresrechnung mit und ohne 1.000 €): bei {de(Bs[0])} € Monatsbrutto ca. {r0(wg[0])} € netto, bei {de(Bs[1])} € ca. {r0(wg[1])} €, bei {de(Bs[2])} € ca. {r0(wg[2])} €, bei {de(Bs[3])} € ca. {r0(wg[3])} €. Der Abzug liegt bei etwa 42 bis 50 Prozent.\n\nSteuerklasse I, kinderlos, ohne Kirchensteuer, 2026. Der echte Lohnsteuerabzug im Dezember kann abweichen; im Jahr nach der Steuererklärung kann es sich ausgleichen. Keine Steuerberatung.\n\n{SRC_NETTO}\n\nSpeicher dir das. Schick es jemandem, der sich auf sein Weihnachtsgeld freut.\nWie viel bleibt bei dir?\n\n{TAG_N}",
  comment=f"Bei {de(Bs[1])} € Monatsbrutto bleiben von 1.000 € Weihnachtsgeld ca. {r0(wg[1])} €. Was machst du mit deinem Weihnachtsgeld?")
# ---------- Fr25 ----------
AGF = N.RV + N.AV + 0.073 + 0.0145 + 0.018
ag = [b*(1+AGF) for b in Bs]
R["Fr25_1700_Arbeitgeberkosten"] = dict(
  spec=[("h",[(de(Bs[1])+" € brutto.",84)]), ("h",[("Dein Chef zahlt *ca. "+de(r0(ag[1]))+" €.*",60)]), ("gap",26),
        ("list",[row(b, f"ca. {de(r0(x))} €") for b,x in zip(Bs,ag)],40,92), ("gap",10), ("src","Arbeitgeberanteil Sozialversicherung ca. 21 %, ohne Umlagen\nKosten für den Arbeitgeber pro Monat · Eigenrechnung 2026\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Hättest du das *gewusst*?",38)],
  voice="Fr25", ph=5.5, doppel="3.500 € brutto: Dein Chef zahlt",
  caption=f"3.500 € brutto: Dein Chef zahlt ca. {de(r0(ag[1]))} €. ↓\n\nBeispielrechnung: Zum Bruttogehalt kommt der Arbeitgeberanteil zur Sozialversicherung (Rente 9,3 %, Arbeitslosenversicherung 1,3 %, Krankenversicherung 8,75 % inkl. halbem durchschnittlichem Zusatzbeitrag, Pflege 1,8 %, zusammen 21,15 %). Das sind bei {de(Bs[0])} € brutto ca. {de(r0(ag[0]))} €, bei {de(Bs[1])} € ca. {de(r0(ag[1]))} €, bei {de(Bs[2])} € ca. {de(r0(ag[2]))} €, bei {de(Bs[3])} € ca. {de(r0(ag[3]))} €.\n\nNicht enthalten: Umlagen (U1, U2, Insolvenzgeld), Unfallversicherung und sonstige Personalkosten. In Sachsen gilt in der Pflegeversicherung ein anderer Arbeitgeberanteil (1,3 %). Keine Beratung.\n\nQuelle: Deutsche Rentenversicherung (Beitragstragung 2026), Eigenrechnung.\n\nSpeicher dir das. Schick es jemandem, der über sein Gehalt verhandelt.\nHättest du das gewusst?\n\n{TAG_N}",
  comment=f"Bei {de(Bs[1])} € brutto kostet dich dem Arbeitgeber ca. {de(r0(ag[1]))} € im Monat, ohne Umlagen. Dir bleiben davon netto ca. {de(r0(n(3500)))} €. Hattest du die Zahl schon mal gesehen?".replace("kostet dich dem Arbeitgeber","kostest du den Arbeitgeber"))
# ---------- Sa26 ----------
def card50(y): return (f"NACH {y} J. · {de(50*12*y)} € EINGEZAHLT", [f"{p} %: {de(r0(fv(50,p/100,y)))} €" for p in (3,5,7)])
R["Sa26_1700_50_Euro_im_Monat"] = dict(
  spec=[("h",[("50 € im Monat.",70)]), ("h",[("Was wird *daraus*?",70)]), ("gap",18),
        ("kv",[card50(20),card50(30),card50(40)]), ("gap",6), ("src",ETFS), ("gap",12), ("sub","Wann *fängst* du an?",38)],
  voice="Sa26", ph=0.6, doppel="50 € im Monat: Was wird daraus",
  caption=f"50 € im Monat: Was wird daraus? ↓\n\nBeispielrechnung (monatliche Sparrate, Einzahlung zum Monatsbeginn, gleichmäßige Verzinsung, vor Steuern und Kosten): nach 20 Jahren {de(r0(fv(50,.03,20)))} € bei 3 %, {de(r0(fv(50,.05,20)))} € bei 5 %, {de(r0(fv(50,.07,20)))} € bei 7 % (12.000 € eingezahlt). Nach 30 Jahren {de(r0(fv(50,.03,30)))} / {de(r0(fv(50,.05,30)))} / {de(r0(fv(50,.07,30)))} € (18.000 € eingezahlt). Nach 40 Jahren {de(r0(fv(50,.03,40)))} / {de(r0(fv(50,.05,40)))} / {de(r0(fv(50,.07,40)))} € (24.000 € eingezahlt).\n\nDie Renditen sind Szenarien, keine Prognose und keine Garantie. Reale Erträge schwanken, Verluste sind möglich. Keine Anlageberatung.\n\nQuelle: Eigenrechnung (Sparplan-Formel, monatliche Verzinsung).\n\nSpeicher dir das. Schick es jemandem, der 50 € für zu wenig hält.\nWann fängst du an?\n\n{TAG_E}",
  comment=f"50 € im Monat sind nach 30 Jahren bei 5 % rund {de(r0(fv(50,.05,30)))} €, bei 18.000 € Einzahlung. Wie viel legst du aktuell im Monat zur Seite?")
# ---------- So27 ----------
J = [(12*b, 12*n(b)) for b in Bs]
def rk(x): return int(round(x/100.0))*100
R["So27_1700_Jahresnetto"] = dict(
  spec=[("h",[(de(J[1][0])+" € brutto im Jahr.",68)]), ("h",[("Netto: *ca. "+de(rk(J[1][1]))+" €.*",72)]), ("gap",26),
        ("list",[("dot", f"{de(a)} € brutto: ca. {de(rk(b))} €") for a,b in J],38,92), ("gap",10), ("src","Jahresnetto = 12 × Monatsnetto, ohne Sonderzahlungen\n"+CALC+"\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Hättest du das *gedacht*?",38)],
  voice="So27", ph=1.7, doppel="42.000 € brutto im Jahr",
  caption=f"42.000 € brutto im Jahr: Was bleibt netto? ↓\n\nBeispielrechnung (12 Monatsgehälter, ohne Sonderzahlungen): {de(J[0][0])} € brutto = ca. {de(rk(J[0][1]))} € netto im Jahr, {de(J[1][0])} € = ca. {de(rk(J[1][1]))} €, {de(J[2][0])} € = ca. {de(rk(J[2][1]))} €, {de(J[3][0])} € = ca. {de(rk(J[3][1]))} €.\n\nSteuerklasse I, kinderlos, ohne Kirchensteuer, gesetzlich versichert, 2026. Keine Steuer- oder Anlageberatung.\n\n{SRC_NETTO}\n\nSpeicher dir das. Schick es jemandem, der sein Jahresgehalt nur in Brutto kennt.\nHättest du das gedacht?\n\n{TAG_N}",
  comment=f"Bei {de(J[1][0])} € brutto im Jahr bleiben ca. {de(rk(J[1][1]))} € netto, also {de(r0(J[1][1]/12))} € im Monat. Kennst du dein Jahresnetto?")

if __name__ == "__main__":
    import reel_k as R_
    mode = sys.argv[1]; names = sys.argv[2:] or list(R)
    for nm in names:
        d = R[nm]; os.makedirs("out", exist_ok=True)
        if mode == "render":
            tp = {"Mo21":1.13}.get(d["voice"],1.0)
            R_.build_voice(nm, d["spec"], f"voice/L_{d['voice']}.mp3", d["ph"], f"out/{nm}.mp4", tempo=tp)
        if mode == "stills":
            R_.build_voice(nm, d["spec"], "x", d["ph"], f"out/still_{nm}", stills=[0.0])
