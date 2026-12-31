"""Untertitel-Skripte: Anzeige mit Ziffern, Wortlaut wie gesprochen. Gewichts-Override mit ("Token", Silben)."""
TEXTS = {
 "Do31": "1.000 € heute. Bei 2 % Inflation haben sie in 10 Jahren noch die Kaufkraft von 820 €, in 20 Jahren von 673 € und in 30 Jahren von 552 €. Beispielrechnung, keine Beratung. Speicher dir das.",
 "Fr01": "Bis zu 540 € Zulage im Jahr. Sparst du 150 € im Monat und legst die Zulage mit an, sind es bei 5 % nach 30 Jahren rund 37.000 € mehr. Ein Szenario, keine Beratung. Speicher dir das.",
 "Sa02": "Wie viel verdient die Allianz? Im Geschäftsjahr 2025 waren es 17,4 Mrd. € operatives Ergebnis bei 186,9 Mrd. € Umsatz. Der Dividendenvorschlag lag bei 17,10 € je Aktie. Keine Empfehlung.",
 "So03": "Wie viel zahlt der Staat in 30 Jahren dazu? Bei 30 € im Monat sind es 5.400 €, bei 150 € sogar 16.200 €, ohne Zinsen und bei gleicher Regel. Beispielrechnung, keine Beratung. Speicher dir das.",
}
WEIGHTS = {"17,10": 4, "186,9": 9, "17,4": 6}   # gesprochen als Zahl-Wortfolge, Silben grob
