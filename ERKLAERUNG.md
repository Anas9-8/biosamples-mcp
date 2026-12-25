# biosamples-mcp: einfach erklärt

## Was macht das Projekt?

Forschende beschreiben Proben oft mit einem Satz. Später fehlen Angaben, und die Probe ist wertlos. Das Programm macht aus dem Satz einen vollständigen Datensatz. Fehlt etwas, fragt es sofort nach.

## Schritt für Schritt

1. Die Forscherin schreibt einen Satz, zum Beispiel „Leber einer Maus aus München, 14.03.2024“.
2. Das Programm sucht bekannte Wörter: Lebewesen, Material, Datum, Land, Krankheit.
3. Zu jeder Angabe merkt es sich das Wort, aus dem sie stammt.
4. Eine Prüfliste zeigt, was fehlt oder nicht stimmen kann, zum Beispiel der 31. Februar.
5. Das Programm fragt nach. Bei „Mensch oder Maus“ entscheidet es nicht selbst.
6. Am Ende steht ein Datensatz im Format des Archivs. Einreichen muss ihn ein Mensch.

## Warum diese Werkzeuge?

- **MCP:** eine offene Schnittstelle. Damit kann ein KI-Assistent das Werkzeug benutzen.
- **Wortlisten statt KI:** Das Ergebnis ist immer gleich und leicht zu prüfen.
- **Feste Prüflisten:** Der Assistent darf reden, aber die Regeln prüfen.
- **Archiv nur lesen:** So können keine Testdaten mehr öffentlich werden.

## 10 Fragen im Vorstellungsgespräch

**1. Was ist MCP?**

Model Context Protocol. Ein Standard, mit dem ein KI-Assistent Programme aufrufen kann, zum Beispiel eine Suche.

**2. Was ist BioSamples?**

Ein öffentliches Archiv am EMBL-EBI. Dort stehen Beschreibungen von biologischen Proben.

**3. Gibt es das Problem wirklich?**

Ja. Ich habe mit dem Werkzeug nach Blutproben zu Diabetes gesucht. 50 von 50 nennen weder Land noch Datum.

**4. Benutzt die Erkennung KI?**

Nein. Sie benutzt Wortlisten. Die KI ist der Assistent, der das Werkzeug aufruft.

**5. Warum darf die KI nicht selbst antworten?**

Sie könnte etwas erfinden. Eine falsche Angabe ist schlimmer als eine fehlende.

**6. Was passiert bei „kein Diabetes“?**

Das Programm erkennt einfache Verneinungen und trägt keine Krankheit ein.

**7. Warum kann das Programm nichts senden?**

Das Archiv ist öffentlich. Während der Entwicklung sind Testdaten dort gelandet. Das war ein Fehler. Darum habe ich das Senden entfernt.

**8. Was hat das mit Ihrer Ausbildung zu tun?**

Als BTA kennt man Proben und ihre Beschriftung. Man weiß, welche Angaben später wichtig sind.

**9. Was würden Sie als Nächstes verbessern?**

Die offiziellen Prüflisten des Archivs laden und mehr Lebewesen kennen.

**10. Welchen Teil hat KI geschrieben?**

Ein großer Teil des Codes entstand mit KI-Werkzeugen. Ich habe die Aufgabe festgelegt, und Tests prüfen das Ergebnis. Die Teile und ihre Grenzen kann ich erklären.

## Vorführung in 2 Minuten

1. Die Seite öffnen und den Rundgang starten: Satz, verstehen, nachfragen, Etikett, Gefrierbox.
2. „Ort und Datum fehlen“ wählen. Es gibt kein Etikett.
3. Unten die zwei Fragen beantworten. Jetzt ist der Datensatz fertig.
4. Die Zahl zeigen: So viele öffentliche Proben haben weder Land noch Datum.
5. Ehrlich sagen: kurze Wortlisten, eigene Prüfliste, nichts wird gesendet.
