# Session 10 – Blok 2: Søgning og filtrering

**Fag:** Programmering · 1. semester · Cybersikkerhed  
**Case:** Du er junioranalytiker i et SOC. Du skal kunne finde bestemte alerts hurtigt, så relevante hændelser kan prioriteres til videre undersøgelse.

## Læringsmål

Efter øvelserne kan du:

- kombinere betingelser i en SQL-forespørgsel med `AND` og `OR`;
- sortere resultater med `ORDER BY`, `ASC` og `DESC`;
- udføre forespørgslerne fra Python med `sqlite3`;
- som ekstra udfordring anvende en Python-variabel i en forespørgsel med `?`.

## Forberedelse

Brug din Python-fil fra blok 1 og en **arbejdskopi** af `soc_alerts.db`. Databasen indeholder tre alerts. Alle har `severity = 'high'`, men deres status er forskellig.

Du får brug for dit SQLite CRUD-cheatsheet. **Du skal ikke ændre eller slette data i denne blok.**

### Startkode

Du kan genbruge din kode fra blok 1 eller starte her. I opgaverne skal du først og fremmest ændre værdien af `sql`.

```python
import sqlite3
from pathlib import Path

db_path = Path("soc_alerts.db")

if not db_path.is_file():
    print(f"Fejl: Databasefilen '{db_path}' findes ikke.")
    raise SystemExit(1)

conn = sqlite3.connect(db_path)

sql = "SELECT id, source_ip, status FROM alerts"

for alert in conn.execute(sql):
    print(alert)

conn.close()
```

> **Tip:** Hvis du skriver en SQL-kommando over flere linjer, kan du bruge en Python-streng med tredobbelte anførselstegn: `sql = """ ... """`.

## Core – løs disse opgaver først

### Opgave 1 – Find nye alerts

Skriv en forespørgsel, som viser `id`, `source_ip` og `status` for alle alerts med status `new`.

**Kontrol:** Du skal finde to alerts. Hvilke ID'er har de?

### Opgave 2 – Brug `AND`

Udvid forespørgslen, så den kun viser alerts, der både:

- har status `new` **og**
- kommer fra IP-adressen `10.10.7.12`.

**Kontrol:** Du skal finde ét alert. Prøv dernæst at erstatte IP-adressen med `10.10.8.51`.

**Spørgsmål:** Hvorfor får du ingen rækker ved den sidste søgning? Betyder det, at Python-programmet er gået i stykker?

### Opgave 3 – Brug `OR`

Find alerts med status `new` **eller** `investigating`.

**Kontrol:** Du skal finde tre alerts.

Skift derefter `OR` til `AND` mellem de to statusbetingelser.

**Spørgsmål:** Hvorfor ændrer resultatet sig?

### Opgave 4 – Sortér med `ORDER BY`

Hent `id`, `created_at`, `source_ip` og `status` fra alle alerts.

1. Sortér efter `created_at`, så de **nyeste** står først (`DESC`).
2. Skift til `ASC`, så de **ældste** står først.
3. Kombinér til sidst `WHERE status = 'new'` med sortering efter `id` i faldende rækkefølge.

**Kontrol:** I den sidste søgning skal ID 3 komme før ID 1.

**Spørgsmål:** Ændrer `ORDER BY` rækkefølgen i selve databasen eller kun i resultatet?

## Analyst – lidt mere selvstændigt

### Opgave 5 – Lav et lille overblik til næste SOC-vagt

Skriv en forespørgsel, der viser `id`, `source_ip` og `description` for alerts, som endnu ikke er afsluttet. Sortér dem, så de senest oprettede kommer øverst.

*Hint:* De aktuelle statusværdier er `new` og `investigating`. Brug `OR` og `ORDER BY`.

Tilpas udskrivningen i Python, så resultatet er nemmere at læse end en almindelig tuple. Du kan fx udskrive ét felt ad gangen.

**Spørgsmål:** Hvilke informationer ville en SOC-analytiker have brug for at se først?

## Challenge – hvis du vil videre

### Opgave 6 – Lad Python vælge søgekriteriet

Brug en Python-variabel til at bestemme, hvilken status du vil søge efter:

```python
status = "investigating"

sql = "SELECT id, source_ip, status FROM alerts WHERE status = ?"

for alert in conn.execute(sql, (status,)):
    print(alert)
```

Indsæt eksemplet **før `conn.close()`** i dit program, og undgå at udskrive de samme resultater to gange ved et uheld.

1. Prøv med `status = "investigating"`.
2. Skift til `status = "new"`.
3. Lad eventuelt brugeren skrive status med `input()`.

**Overvej:** Hvad gør `?`, og hvorfor står der et komma i `(status,)`?

## Hjælp til fejlfinding

| Problem | Undersøg |
|---|---|
| Ingen rækker vises | Matcher din `WHERE`-betingelse faktisk nogle alerts? |
| `sqlite3.OperationalError` | Kontrollér SQL-stavning, feltnavne og anførselstegn. |
| Forkert rækkefølge | Bruger du `ORDER BY` med den ønskede kolonne og `ASC`/`DESC`? |
| Fejl ved `?` | Har du leveret værdien som andet argument til `execute()`, fx `(status,)`? |

## Opsamling

Tal kort med din sidemand:

1. Hvornår bruger du `AND`, og hvornår bruger du `OR`?
2. Hvad kan et tomt resultat fortælle dig?
3. Hvad er forskellen på at **filtrere** og **sortere**?
4. Hvordan hjælper Python og SQL hinanden i et SOC-værktøj?

**Næste blok:** Vi går fra at læse alerts til at **oprette** nye alerts med `INSERT`, baseret på observationer i `security_events.json`.
