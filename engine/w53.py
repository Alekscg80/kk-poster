"""W53 (28.12.2026-03.01.2027): 7 Kohle-Reels, Slot 17:00 Berlin. Schwerpunkt Altersvorsorgedepot (AVD, 4 von 7), 1 Aktien-Check (Firmenfakten), 2 Eigenrechnungen.
AVD-Regel (Bundesregierung, Seite vom 16.11.2026; Bundestag 27.03.2026): Zulage 50 % auf Eigenbeitrag bis 360 EUR/Jahr, 25 % von 360 bis 1.800 EUR, max. 540 EUR; Kinderzulage 300 EUR je Kind/Jahr ab 25 EUR Sparbeitrag/Monat; Start 01.01.2027.
Hook-Typ: A = Ergebnis, B = Frage. Hauptvariable W53: Thema (AVD vs. nicht-AVD); Hook-Typ gleich verteilt: AVD 2xA/2xB, nicht-AVD 1xA/2xB."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("REEL_FONTS", "fonts")
def de(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def r0(x): return int(x + 0.5)
def fv(m, r, yrs):
    i = (1+r)**(1/12)-1; k = yrs*12
    return m*((1+i)**k-1)/i*(1+i)
def zul(e): return 0.5*min(e, 360) + 0.25*max(0, min(e, 1800)-360)   # Grundzulage je Jahr bei Eigenbeitrag e
ETFS = "Szenarien vor Steuern und Kosten · Beispielrechnung: keine Anlageberatung"
QAVD = "Quelle: Bundesregierung (Seite vom 16.11.2026), Bundestag (Beschluss 27.03.2026)"
SRC_AVD = ("Quelle: Bundesregierung, Reform der privaten Altersvorsorge (Seite vom 16.11.2026); Deutscher Bundestag (Beschluss 27.03.2026, Bundesrat 08.05.2026). "
           "Grundzulage: 50 % auf den Eigenbeitrag bis 360 € im Jahr, 25 % auf den Teil von 360 bis 1.800 €, höchstens 540 €. Berechnung: Eigenrechnung. "
           "Gesetzliche Voraussetzungen (Förderberechtigung, Vertrag), Steuern und Produktkosten sind nicht berücksichtigt.")
TAG_A = "#altersvorsorgedepot #altersvorsorge #rente #finanzen #geldtipps"
TAG_E = "#etf #sparplan #geldtipps #finanzen #altersvorsorge"
TAG_S = "#aktien #dividende #geschäftsbericht #finanzen #geldtipps"
R = {}
# ---------- Mo28: AVD Zulage (Hook A) ----------
mm = [30, 50, 100, 150]
R["Mo28_1700_AVD_Zulage"] = dict(
  spec=[("h",[("30 € im Monat gespart.",76)]), ("h",[("Der Staat legt *"+de(r0(zul(360)/12))+" €* drauf.",72)]), ("gap",26),
        ("list",[("dot", f"{m} € im Monat: +{de(r0(zul(12*m)))} € im Jahr") for m in mm],38,92), ("gap",10),
        ("src","Grundzulage Altersvorsorgedepot, ab 2027 geplant\n"+QAVD+"\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Wie viel *sparst* du?",38)],
  voice="Mo28", tempo=1.19, ph=1.4, hook="A", thema="AVD", doppel="30 € im Monat gespart. Der Staat",
  voicetext="Dreißig Euro im Monat gespart. Der Staat legt im Altersvorsorgedepot fünfzehn Euro drauf. Bei hundertfünfzig Euro sind es fünfundvierzig Euro im Monat. Beispielrechnung, keine Beratung. Wie viel sparst du?",
  caption=f"30 € im Monat gespart: Der Staat legt {de(r0(zul(360)/12))} € drauf. ↓\n\nBeispielrechnung Grundzulage im Altersvorsorgedepot: Bei 30 € im Monat (360 € im Jahr) sind es {de(r0(zul(360)))} € Zulage im Jahr, bei 50 € im Monat {de(r0(zul(600)))} €, bei 100 € im Monat {de(r0(zul(1200)))} €, bei 150 € im Monat (1.800 € im Jahr) {de(r0(zul(1800)))} €, das sind {de(r0(zul(1800)/12))} € im Monat. Mehr Eigenbeitrag über 1.800 € erhöht die Zulage nicht.\n\nLaut Bundesregierung sollen die neuen Produkte ab dem 1. Januar 2027 angeboten werden. Förderberechtigung, Steuern und Produktkosten sind in der Rechnung nicht berücksichtigt. Keine Anlage- oder Steuerberatung.\n\n{SRC_AVD}\n\nSpeicher dir das. Schick es jemandem, der noch nichts für die Rente tut.\nWie viel im Monat wären für dich realistisch?\n\n{TAG_A}",
  comment=f"Bei 30 € im Monat sind es {de(r0(zul(360)))} € Zulage im Jahr, bei 150 € im Monat {de(r0(zul(1800)))} €. Wie viel könntest du dir im Monat leisten?")
# ---------- Di29: 5 EUR am Tag (Hook B, nicht AVD) ----------
dm = 5*365/12
def card5(y): return (f"NACH {y} J. · {de(5*365*y)} € EINGEZAHLT", [f"{p} %: {de(r0(fv(dm,p/100,y)))} €" for p in (3,5,7)])
R["Di29_1700_5_Euro_am_Tag"] = dict(
  spec=[("h",[("5 € am Tag.",58)]), ("h",[("Was wird *daraus*?",58)]), ("gap",12),
        ("kv",[card5(10),card5(20),card5(30)]), ("gap",6), ("src","5 € × 365 ÷ 12 = ca. 152 € im Monat · Szenarien vor Steuern und Kosten\nBeispielrechnung: keine Anlageberatung"), ("gap",12), ("sub","Was *kostet* dein Alltag?",38)],
  voice="Di29", ph=2.6, hook="B", thema="Sparen", doppel="5 € am Tag: Was wird daraus",
  voicetext="Fünf Euro am Tag. Was wird daraus? Nach dreißig Jahren bei fünf Prozent rund hundertvierundzwanzigtausend Euro. Beispielrechnung, keine Anlageberatung.",
  caption=f"5 € am Tag: Was wird daraus? ↓\n\nBeispielrechnung (5 € pro Tag = 1.825 € im Jahr, als monatliche Sparrate von ca. {de(dm,2)} €, Einzahlung zum Monatsbeginn, gleichmäßige Verzinsung, vor Steuern und Kosten): nach 10 Jahren {de(r0(fv(dm,.03,10)))} € bei 3 %, {de(r0(fv(dm,.05,10)))} € bei 5 %, {de(r0(fv(dm,.07,10)))} € bei 7 % ({de(5*365*10)} € eingezahlt). Nach 20 Jahren {de(r0(fv(dm,.03,20)))} / {de(r0(fv(dm,.05,20)))} / {de(r0(fv(dm,.07,20)))} €. Nach 30 Jahren {de(r0(fv(dm,.03,30)))} / {de(r0(fv(dm,.05,30)))} / {de(r0(fv(dm,.07,30)))} € ({de(5*365*30)} € eingezahlt).\n\nDie Renditen sind Szenarien, keine Prognose und keine Garantie. Reale Erträge schwanken, Verluste sind möglich. Keine Anlageberatung.\n\nQuelle: Eigenrechnung (Sparplan-Formel, monatliche Verzinsung).\n\nSpeicher dir das. Schick es jemandem, der jeden Tag Kleinbeträge ausgibt.\nWas gibst du am Tag aus, ohne darüber nachzudenken?\n\n{TAG_E}",
  comment=f"5 € am Tag sind nach 30 Jahren bei 5 % rund {de(r0(fv(dm,.05,30)))} €, bei {de(5*365*30)} € Einzahlung. Welchen Betrag gibst du täglich aus, ohne es zu merken?")
# ---------- Mi30: AVD Kinderzulage (Hook B) ----------
R["Mi30_1700_AVD_Kinderzulage"] = dict(
  spec=[("h",[("Was bringt dir ein *Kind*",70)]), ("h",[("im Altersvorsorgedepot?",70)]), ("gap",26),
        ("list",[("dot", f"{k} {'Kind' if k==1 else 'Kinder'}: {de(300*k)} € im Jahr") for k in (1,2,3)],40,92), ("gap",10),
        ("src","Kinderzulage: 300 € je Kind und Jahr, ab 25 € Sparbeitrag im Monat\n"+QAVD+"\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Hast du *Kinder*?",38)],
  voice="Mi30", ph=3.7, hook="B", thema="AVD", doppel="Was bringt dir ein Kind im Altersvorsorgedepot",
  voicetext="Was bringt ein Kind im Altersvorsorgedepot? Laut Bundesregierung dreihundert Euro Kinderzulage pro Kind und Jahr. Beispielrechnung, keine Beratung.",
  caption=f"Was bringt dir ein Kind im Altersvorsorgedepot? ↓\n\nLaut Bundesregierung gibt es 300 € Kinderzulage pro Kind und Jahr, schon ab einem Sparbeitrag von 25 € im Monat. Beispielrechnung: 1 Kind 300 €, 2 Kinder 600 €, 3 Kinder 900 € Kinderzulage im Jahr, jeweils zusätzlich zur Grundzulage.\n\nDie gesetzlichen Voraussetzungen (z. B. wer als Kind zählt und wer die Zulage beantragen kann) sind hier nicht abgebildet und müssen im Gesetz bzw. beim Anbieter geprüft werden. Laut Bundesregierung sollen die neuen Produkte ab dem 1. Januar 2027 angeboten werden. Keine Anlage- oder Steuerberatung.\n\nQuelle: Bundesregierung, Reform der privaten Altersvorsorge (Seite vom 16.11.2026); Deutscher Bundestag (Beschluss 27.03.2026). Rechnung: 300 € × Kinderzahl.\n\nSpeicher dir das. Schick es jemandem mit Kindern.\nHast du Kinder?\n\n{TAG_A}",
  comment="Laut Bundesregierung: 300 € Kinderzulage pro Kind und Jahr, ab 25 € Sparbeitrag im Monat. Hast du die Regel schon gekannt?")
# ---------- Do31: Inflation (Hook A, nicht AVD) ----------
def inf(r, y): return 1000/(1+r)**y
def cardI(y): return (f"NACH {y} JAHREN", [f"2 % Inflation: {de(r0(inf(.02,y)))} €", f"3 % Inflation: {de(r0(inf(.03,y)))} €"])
R["Do31_1700_Inflation_1000"] = dict(
  spec=[("h",[("1.000 € heute.",76)]), ("h",[("In 20 Jahren *"+de(r0(inf(.02,20)))+" €* wert.",72)]), ("gap",22),
        ("kv",[cardI(10),cardI(20),cardI(30)]), ("gap",6), ("src","Kaufkraft heutiger 1.000 € bei gleichbleibender Inflation\nSzenarien, keine Prognose · Eigenrechnung\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Was *machst* du daraus?",38)],
  voice="Do31", ph=4.8, hook="A", thema="Inflation", doppel="1.000 € heute: Was ist das in 20 Jahren wert",
  voicetext="Tausend Euro heute. Bei zwei Prozent Inflation haben sie in zwanzig Jahren die Kaufkraft von sechshundertdreiundsiebzig Euro. Beispielrechnung, keine Beratung.",
  caption=f"1.000 € heute: Was ist das in 20 Jahren wert? ↓\n\nBeispielrechnung (Kaufkraft von 1.000 € bei gleichbleibender Inflation, ohne Zinsen): nach 10 Jahren {de(r0(inf(.02,10)))} € bei 2 % und {de(r0(inf(.03,10)))} € bei 3 %. Nach 20 Jahren {de(r0(inf(.02,20)))} € / {de(r0(inf(.03,20)))} €. Nach 30 Jahren {de(r0(inf(.02,30)))} € / {de(r0(inf(.03,30)))} €.\n\nDie Inflationsraten sind Szenarien, keine Prognose. Reale Preisentwicklungen schwanken. Gemeint ist: Was man in 20 Jahren für den Betrag kaufen kann, verglichen mit heute. Keine Anlageberatung.\n\nQuelle: Eigenrechnung (1.000 € ÷ (1 + Inflation)^Jahre).\n\nSpeicher dir das. Schick es jemandem, der sein Geld auf dem Konto liegen lässt.\nWas machst du mit deinem Geld für 2027?\n\n{TAG_E}",
  comment=f"Bei 2 % Inflation haben 1.000 € nach 20 Jahren die Kaufkraft von {de(r0(inf(.02,20)))} € von heute, bei 3 % sind es {de(r0(inf(.03,20)))} €. Welche Inflation rechnest du für die nächsten Jahre ein?")
# ---------- Fr01: AVD 540 und 30 Jahre (Hook A) ----------
def cardZ(p):
    a = fv(150, p/100, 30); b = fv(150+zul(1800)/12, p/100, 30)
    return (f"{p} % · 150 € IM MONAT · 30 JAHRE", [f"ohne Zulage: {de(r0(a))} €", f"mit Zulage: {de(r0(b))} €"])
dz5 = fv(150+45, .05, 30) - fv(150, .05, 30)
R["Fr01_1700_AVD_540"] = dict(
  spec=[("h",[("Bis zu *540 €* Zulage im Jahr.",68)]), ("h",[("Bei 5 % nach 30 Jahren: *+"+de(r0(dz5))+" €*",72)]), ("gap",18),
        ("kv",[cardZ(3),cardZ(5),cardZ(7)]), ("gap",6), ("src","Zulage mit angelegt · Quelle: Bundesregierung, Bundestag\nSzenarien vor Steuern und Kosten\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Wann *startest* du?",38)],
  voice="Fr01", tempo=1.10, ph=5.9, hook="A", thema="AVD", doppel="Bis zu 540 € Zulage im Jahr",
  voicetext="Bis zu fünfhundertvierzig Euro Zulage im Jahr. Bei hundertfünfzig Euro im Monat nach dreißig Jahren rund siebenunddreißigtausend Euro mehr. Ein Szenario, keine Beratung.",
  caption=f"Bis zu 540 € Zulage im Jahr: Was macht das in 30 Jahren? ↓\n\nBeispielrechnung: 150 € im Monat Eigenbeitrag (1.800 € im Jahr) bringen laut Gesetz 540 € Grundzulage im Jahr, also 45 € im Monat. Werden Eigenbeitrag und Zulage zusammen (195 € im Monat) 30 Jahre angelegt, ergibt das bei 3 % {de(r0(fv(195,.03,30)))} € statt {de(r0(fv(150,.03,30)))} € ohne Zulage, bei 5 % {de(r0(fv(195,.05,30)))} € statt {de(r0(fv(150,.05,30)))} €, bei 7 % {de(r0(fv(195,.07,30)))} € statt {de(r0(fv(150,.07,30)))} €.\n\nSzenarien vor Steuern und Produktkosten, keine Prognose, keine Garantie, Verluste sind möglich. Laut Bundesregierung sollen die neuen Produkte ab dem 1. Januar 2027 angeboten werden. Keine Anlage- oder Steuerberatung.\n\n{SRC_AVD}\n\nSpeicher dir das. Schick es jemandem, der 2027 etwas ändern will.\nWann startest du?\n\n{TAG_A}",
  comment=f"150 € im Monat plus {de(r0(zul(1800)/12))} € Zulage: nach 30 Jahren bei 5 % rund {de(r0(fv(195,.05,30)))} € statt {de(r0(fv(150,.05,30)))} €. Wie viel im Monat wäre dein Startbetrag?")
# ---------- Sa02: Aktien-Check Allianz (Hook B, Explorations-Slot) ----------
R["Sa02_1700_Aktiencheck_Allianz"] = dict(
  spec=[("h",[("Wie viel *verdient*",74)]), ("h",[("die Allianz?",74)]), ("gap",24),
        ("list",[("dot","Umsatz 2025: 186,9 Mrd. €"),("dot","Operatives Ergebnis: 17,4 Mrd. €"),("dot","Bereinigter Überschuss: 11,1 Mrd. €"),("dot","Dividende je Aktie: 17,10 €")],38,92), ("gap",10),
        ("src","Allianz SE, Mitteilung vom 26.02.2026 · Geschäftsjahr 2025\nDividende: Vorschlag (2024: 15,40 €)\nKeine Empfehlung · Kontoinhaber kann selbst investiert sein"), ("gap",12), ("sub","Kennst du die *Zahlen*?",38)],
  voice="Sa02", ph=0.9, hook="B", thema="Aktien-Check", doppel="Wie viel verdient die Allianz",
  voicetext="Wie viel verdient die Allianz? Operatives Ergebnis siebzehn Komma vier Milliarden Euro, Dividendenvorschlag siebzehn Euro zehn je Aktie. Keine Empfehlung.",
  caption=f"Wie viel verdient die Allianz? ↓\n\nFakten aus der Mitteilung der Allianz SE vom 26.02.2026 zum Geschäftsjahr 2025: Umsatz (Gesamtumsatz) 186,9 Mrd. €, operatives Ergebnis 17,4 Mrd. €, bereinigter Jahresüberschuss der Anteilseigner 11,1 Mrd. €. Dividendenvorschlag 17,10 € je Aktie (Vorjahr: 15,40 €). Die Dividende ist ein Vorschlag, den die Hauptversammlung beschließt.\n\nKeine Empfehlung. Der Kontoinhaber kann selbst investiert sein. Das ist keine Anlageberatung und keine Aufforderung zum Kauf oder Verkauf. Zu Kursen und Bewertung sagt dieser Beitrag nichts.\n\nQuelle: Allianz SE, Quartalsmitteilung 4Q und 12M 2025, allianz.com, 26.02.2026.\n\nSpeicher dir das, wenn du Geschäftsberichte lesen willst.\nWelche Kennzahl liest du zuerst?\n\n{TAG_S}",
  comment="Zahlen laut Allianz-Mitteilung vom 26.02.2026: operatives Ergebnis 17,4 Mrd. €, Dividendenvorschlag 17,10 € je Aktie. Keine Empfehlung. Welche Kennzahl schaust du dir in einem Geschäftsbericht zuerst an?")
# ---------- So03: AVD Zulage 30 Jahre (Hook B) ----------
R["So03_1700_AVD_30_Jahre"] = dict(
  spec=[("h",[("Wie viel zahlt der Staat",70)]), ("h",[("in *30 Jahren* dazu?",74)]), ("gap",24),
        ("list",[("dot", f"{m} € im Monat: {de(r0(zul(12*m))*30)} €") for m in mm],40,92), ("gap",10),
        ("src","Summe Grundzulage über 30 Jahre, ohne Zinsen, Regel unverändert\n"+QAVD+"\nBeispielrechnung, keine Beratung"), ("gap",12), ("sub","Was *machst* du daraus?",38)],
  voice="So03", ph=2.0, hook="B", thema="AVD", doppel="Wie viel zahlt der Staat in 30 Jahren",
  voicetext="Wie viel zahlt der Staat in dreißig Jahren dazu? Bis zu sechzehntausendzweihundert Euro, ohne Zinsen. Beispielrechnung, keine Beratung.",
  caption=f"Wie viel zahlt der Staat in 30 Jahren dazu? ↓\n\nBeispielrechnung Grundzulage im Altersvorsorgedepot, Summe über 30 Jahre ohne Zinsen und bei unveränderter Regel: 30 € im Monat = {de(r0(zul(360))*30)} €, 50 € im Monat = {de(r0(zul(600))*30)} €, 100 € im Monat = {de(r0(zul(1200))*30)} €, 150 € im Monat = {de(r0(zul(1800))*30)} € (jeweils {de(r0(zul(360)))}, {de(r0(zul(600)))}, {de(r0(zul(1200)))} bzw. {de(r0(zul(1800)))} € im Jahr × 30).\n\nDie Regeln können sich ändern. Förderberechtigung, Steuern und Produktkosten sind nicht berücksichtigt. Laut Bundesregierung sollen die neuen Produkte ab dem 1. Januar 2027 angeboten werden. Keine Anlage- oder Steuerberatung.\n\n{SRC_AVD}\n\nSpeicher dir das. Schick es jemandem, der sagt, Rente lohne sich nicht.\nWas machst du daraus?\n\n{TAG_A}",
  comment=f"Bei 150 € im Monat sind es {de(r0(zul(1800))*30)} € Zulage in 30 Jahren, bei 30 € im Monat {de(r0(zul(360))*30)} €. Rechnest du mit der Förderung, wenn du über Altersvorsorge nachdenkst?")

if __name__ == "__main__":
    import reel_k as R_
    mode = sys.argv[1]; names = sys.argv[2:] or list(R)
    for nm in names:
        d = R[nm]; os.makedirs("out", exist_ok=True)
        if mode == "render":
            tp = d.get("tempo", 1.0)
            R_.build_voice(nm, d["spec"], f"voice/L_{d['voice']}.mp3", d["ph"], f"out/{nm}.mp4", tempo=tp)
        if mode == "stills":
            R_.build_voice(nm, d["spec"], "x", d["ph"], f"out/still_{nm}", stills=[0.0])
        if mode == "words":
            print(nm, len(d["voicetext"].split()), d["voicetext"])
