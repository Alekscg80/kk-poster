"""Netto-Naeherung 2026: Steuerklasse I, kinderlos, ohne Kirchensteuer, Zusatzbeitrag 2,9 % (AN 1,45 %).
Quelle Tarif: Par. 32a EStG 2026. Naeherung ueber Jahrestarif, nicht der amtliche BMF-Programmablaufplan."""
import math

BBG_KV = 5812.50
BBG_RV = 8450.00
RV = 0.093
AV = 0.013
KV = 0.073 + 0.0145          # allgemeiner Satz hälftig + halber Zusatzbeitrag
KV_BASIS = 0.070 + 0.0145    # Lohnsteuer-Vorsorgepauschale: ermäßigter Satz (ohne Krankengeld-Anteil)
PV = 0.024                   # kinderlos: 1,8 % + 0,6 % Zuschlag
WK = 1230.0                  # Arbeitnehmer-Pauschbetrag (Annahme, siehe Hinweis)
SA = 36.0                    # Sonderausgaben-Pauschbetrag
SOLI_FREI = 20350.0          # Annahme, wird geprüft


def est(zve):
    zve = math.floor(zve)
    if zve <= 12348:
        return 0.0
    if zve <= 17799:
        y = (zve - 12348) / 10000
        return math.floor((914.51 * y + 1400) * y)
    if zve <= 69878:
        z = (zve - 17799) / 10000
        return math.floor((173.10 * z + 2397) * z + 1034.87)
    if zve <= 277825:
        return math.floor(0.42 * zve - 11135.63)
    return math.floor(0.45 * zve - 19470.38)


def soli(e):
    if e <= SOLI_FREI:
        return 0.0
    return min(0.055 * e, 0.119 * (e - SOLI_FREI))


def netto(brutto):
    rv_base = min(brutto, BBG_RV)
    kv_base = min(brutto, BBG_KV)
    rv = rv_base * RV
    av = rv_base * AV
    kv = kv_base * KV
    pv = kv_base * PV
    sv = rv + av + kv + pv
    vorsorge = 12 * (rv + kv_base * KV_BASIS + pv)
    zve = 12 * brutto - WK - SA - vorsorge
    e = est(zve)
    s = soli(e)
    lst_m = e / 12
    soli_m = s / 12
    return {
        "brutto": brutto, "lohnsteuer": lst_m, "soli": soli_m,
        "rv": rv, "av": av, "kv": kv, "pv": pv,
        "netto": brutto - lst_m - soli_m - sv,
    }


if __name__ == "__main__":
    for b in [2956, 6913, 4999, 4994, 3365, 6008, 4563, 3988]:
        r = netto(b)
        print(b, {k: round(v, 2) for k, v in r.items()})
