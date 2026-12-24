# biosamples-mcp: einfach erklärt

## Was macht das Projekt?

Forschende beschreiben Proben oft mit einem Satz. Eine Datenbank braucht aber feste Felder. Das Programm macht aus dem Satz einen sauberen Datensatz. Fehlt etwas, fragt es nach.

## Schritt für Schritt

1. Der Mensch schreibt einen Satz, zum Beispiel „Human liver biopsy from London“.
2. Das Programm sucht bekannte Wörter: Organismus, Gewebe, Krankheit, Land, Jahr.
3. Eine Prüfliste zeigt, welche Pflichtangaben fehlen.
4. Das Programm fragt danach. Es erfindet keine Werte.
5. Am Ende steht ein Datensatz oder eine Suche im öffentlichen Archiv BioSamples.

## Warum diese Werkzeuge?

- **MCP:** Eine Schnittstelle, über die ein KI-Assistent Werkzeuge benutzen kann.
- **FastAPI:** Damit kann man die gleichen Funktionen auch über das Web benutzen.
- **Wortlisten statt KI:** Das Ergebnis ist immer gleich und leicht zu prüfen.
- **Pydantic:** Es prüft, ob die Eingaben die richtige Form haben.

## 10 Fragen im Vorstellungsgespräch

**1. Was ist MCP?**

Model Context Protocol. Ein Standard, mit dem ein KI-Assistent Programme aufrufen kann, zum Beispiel eine Suche.

**2. Was ist BioSamples?**

Ein öffentliches Archiv am EMBL-EBI. Dort stehen Beschreibungen von biologischen Proben.

**3. Benutzt die Erkennung KI?**

Nein. Sie benutzt Wortlisten. Die KI ist der Assistent, der das Werkzeug aufruft.

**4. Was passiert, wenn eine Angabe fehlt?**

Das Programm fragt nach. Es rät nicht.

**5. Warum ist das Senden ausgeschaltet?**

Das Archiv ist öffentlich. Während der Entwicklung sind Testdaten dort gelandet. Das war ein Fehler. Jetzt braucht es einen Schalter und eine Bestätigung.

**6. Welche Fehler macht die Erkennung?**

Sie versteht keine Verneinung. „No diabetes“ wird als Diabetes gelesen. Darum prüft ein Mensch die Vorschau.

**7. Wie haben Sie getestet?**

Mit 28 automatischen Tests. Einige lesen aus dem echten Archiv, keiner sendet etwas.

**8. Was hat das mit Ihrer Ausbildung zu tun?**

Als BTA kennt man Proben und ihre Beschriftung. Man weiß, welche Angaben später wichtig sind.

**9. Was würden Sie als Nächstes verbessern?**

Mehr Organismen und die Prüflisten direkt vom Archiv laden.

**10. Welchen Teil hat KI geschrieben?**

Ein großer Teil des Codes entstand mit KI-Werkzeugen. Die Tests sichern das Verhalten ab.

## Vorführung in 2 Minuten

1. Seite öffnen. Problem nennen: Freitext passt nicht in eine Datenbank.
2. Den Beispielsatz zeigen. Die erkannten Wörter werden markiert.
3. Das Röhrchen wartet: Das Jahr fehlt. Jahr eintragen, das Röhrchen kommt in die Box.
4. Eine aufgezeichnete Suche zeigen.
5. Ehrlich sagen: Wortlisten, keine KI, und Senden ist ausgeschaltet.
