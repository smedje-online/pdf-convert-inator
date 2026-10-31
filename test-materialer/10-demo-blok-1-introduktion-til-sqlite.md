# Session 10 – Blok 1: Introduktion til SQLite og første SELECT

> **Fag:** Programmering · 1. semester, Cybersikkerhed
> **Tid:** 08:30–09:30 (60 minutter)
> **Status:** Revideret udkast
> **Case:** Fra `security_events.json` til `soc_alerts.db`

## Formål

De studerende skal forstå, hvorfor en SOC-analytiker gemmer sine alerts, og allerede i første blok bruge Python til at hente registreringer fra en færdig SQLite-database. Teori introduceres kort og knyttes straks til et fungerende program.

## Læringsmål for blok 1

Efter blokken kan den studerende:

1. Forklare persistens og skelne mellem data i hukommelsen, en JSON-fil og en SQLite-databasefil.
2. Genkende **tabel**, **række**, **kolonne** og **id** i tabellen `alerts`.
3. Åbne den udleverede `soc_alerts.db` fra Python med `sqlite3`.
4. Læse og udskrive alerts med `SELECT`, herunder vælge kolonner og lave én enkel `WHERE`-filtrering.
5. Forklare forskellen på en loghændelse i JSON og et alert oprettet af en analytiker.

## Tidsplan

| Tid | Aktivitet | Undervisningsform |
|---|---|---|
| 08:30–08:40 | Hvorfor gemme alerts? Forbindelse til session 8 og 9 | Kort dialog og oplæg |
| 08:40–08:50 | Persistens, SQLite og tabellen `alerts` | Miniforelæsning med eksempel |
| 08:50–09:05 | Første Python-program: forbind og læs alle alerts | Live coding |
| 09:05–09:25 | De studerende afprøver og ændrer `SELECT` | Individuel øvelse / makkerhjælp |
| 09:25–09:30 | Opsamling og overgang til blok 2 | Fælles refleksion |

## Undervisningsforløb

### 1. Motivation: Fra analyse til gemte alerts (08:30–08:40)

Tag udgangspunkt i de foregående sessioner:

- **Session 8:** Analysér sikkerhedshændelser fra `security_events.json`.
- **Session 9:** Berig oplysninger med HTTP/API-kald.
- **Session 10:** Gem analytikerens alerts i `soc_alerts.db`, så andre kan fortsætte undersøgelsen.

**Åbningsspørgsmål:** *I finder mistænkelig aktivitet i logdata. Hvordan gør I fundet tilgængeligt for en kollega i næste vagt?*

Præcisér, at et *alert* er noget, der bør undersøges – ikke nødvendigvis et bekræftet angreb.

### 2. Kun den nødvendige teori (08:40–08:50)

| Begreb | Kort forklaring |
|---|---|
| **Persistens** | Data bevares, når programmet afsluttes. |
| **JSON-fil** | En fil med data, som også kan være persistent. |
| **SQLite** | En database, der i vores eksempel ligger i én lokal `.db`-fil. |
| **Tabel** | En samling af rækker med samme kolonner – her `alerts`. |
| **Række / kolonne** | Ét alert / én oplysning om alertet. |
| **id** | En entydig identifikation af et alert. |

**Vigtig pointe:** Forskellen på JSON og SQLite er *ikke*, at kun databasen bevarer data. Databasen gør det praktisk at finde, indsætte og ændre enkelte registreringer med SQL.

Vis kort felterne i den forberedte tabel: `id`, `created_at`, `source_ip`, `description`, `severity`, `status`.

Ingen `CREATE TABLE`, databasemodellering eller gennemgang af andre databasetyper.

### 3. Live coding: Første SELECT (08:50–09:05)

Lad de studerende gemme følgende som fx `read_alerts.py` ved siden af deres **arbejdskopi** af `soc_alerts.db`:

```python
import sqlite3
from pathlib import Path

db_path = Path("soc_alerts.db")

# Kontrollér at databasefilen eksisterer
if not db_path.is_file():
    print(f"Fejl: Databasefilen '{db_path}' findes ikke.")
    raise SystemExit(1)

# Opret forbindelse til databasen
conn = sqlite3.connect(db_path)

# Hent alle alerts
cursor = conn.execute("SELECT * FROM alerts")

for alert in cursor:
    print(alert)

conn.close()
```

Gennemgå kun det, de skal forstå for at komme i gang:

- `connect()` åbner forbindelsen til databasefilen.
- `SELECT * FROM alerts` henter alle kolonner fra tabellen.
- `for`-løkken gennemløber resultaterne (hver række vises som en tuple).
- `close()` lukker forbindelsen.

Kør programmet og verificér, at de tre eksisterende alerts vises. Vis derefter, at SQL-teksten kan ændres til:

```sql
SELECT source_ip, description FROM alerts
```

### Kontrol af databasefil

Når vi anvender `sqlite3.connect()`, vil SQLite som udgangspunkt oprette en ny, tom databasefil, hvis den angivne fil ikke eksisterer.

Det kan give problemer, fordi programmet tilsyneladende opretter forbindelse til databasen, men efterfølgende fejler, når det forsøger at læse tabellen `alerts`.½

Derfor kontrollerer vi først, at filen eksisterer:

```python
from pathlib import Path

db_path = Path("soc_alerts.db")

if not db_path.is_file():
    print("Databasefilen findes ikke.")
    raise SystemExit(1)
```

**Bemærk:** Filstien er relativ til programmets aktuelle arbejdsmappe. Databasefilen skal derfor ligge i den mappe, hvorfra programmet køres, medmindre vi angiver en anden sti.

Kontrollen sikrer, at vi ikke utilsigtet opretter en tom database. Den garanterer dog ikke, at filen indeholder en gyldig SQLite-database eller den forventede tabel.

### 4. Praktiske øvelser: Undersøg databasen (09:05–09:25)

De studerende arbejder med opgaverne i 10-del-1-handout.md. Opgaverne gennemføres individuelt med mulighed for makkerhjælp. Core-opgaverne prioriteres, mens ekstraopgaverne er frivillige.

**Core – alle skal nå disse:**

1. Kør programmet og kontrollér, at der kommer tre alerts frem.
2. Udskriv kun kolonnerne `id`, `source_ip` og `status` ved at ændre SQL-strengen.
3. Find kun alerts med status `new`:

   ```sql
   SELECT * FROM alerts WHERE status = 'new'
   ```

4. Ændr filteret til `investigating`. Hvad får du tilbage?

**Ekstra for hurtige studerende:**

- Find alle alerts med `severity = 'high'`.
- Vis kun `description` og `status` for disse alerts.
- Find de oprindelige observationer bag ét alert i `security_events.json`. Ingen ny JSON-kode er nødvendig, hvis de tidligere analyser kan genbruges.

**Stilladsering:** Introducér `WHERE` gennem ét fuldt eksempel. Lad de studerende ændre én ting ad gangen. `AND`, `ORDER BY` og brugerinput gemmes som udgangspunkt til blok 2.

### 5. Kort opsamling (09:25–09:30)

Spørg fx:

1. Hvorfor er både en JSON-fil og en SQLite-database persistent?
2. Hvad betyder `*` i `SELECT * FROM alerts`?
3. Hvad ændrer `WHERE status = 'new'` på resultatet?
4. Hvorfor gemmer vi et alert særskilt fra de oprindelige loghændelser?

**Overgang til blok 2:** *Vi kan nu åbne databasen og læse alerts. Efter pausen gør vi søgningerne mere målrettede og arbejder videre med filtrering.*

## Materialer og forberedelse

- `soc_alerts.db` med tabellen `alerts` og tre forudoprettede alerts.
- `security_events.json` fra session 8 til perspektivering.
- Python 3 med standardmodulet `sqlite3`.
- `10-sqlite-crud-cheatsheet.md` som opslagsark.
- De studerende arbejder på en kopi af databasen, mens originalen bevares.

## Didaktiske noter

- Første fungerende databasekald ligger **inden for de første 35 minutter**, og de studerende arbejder selv med SQL inden første pause.
- Fokus er på **at bruge en eksisterende database fra Python**, ikke at oprette eller designe den.
- Ingen `INSERT`, `UPDATE`, `DELETE` eller `commit()` endnu; det kommer i efterfølgende blokke.
- Begrebet SQL injection introduceres ikke.
- Det er tilstrækkeligt, at de studerende kan aflæse resultaterne som tuples; formattering af output kan komme senere.

## Forslag til slides i den samlede `10-slides.md`

1. **Session 10 – Databaser og persistens**: case og læringsmål.
2. **Fra JSON-analyse til alerts**: hvorfor gemme resultater til næste SOC-vagt?
3. **Persistens og SQLite**: data i hukommelsen, JSON-fil, databasefil.
4. **Tabellen `alerts`**: seks felter og tre rækker.
5. **Live coding: SQLite fra Python**: det første `SELECT`-program.
6. **Blok 1 – Prøv selv**: ændr kolonner og filtrér med `WHERE`.
7. **Opsamling · Blok 1**: forståelses- og anvendelsesspørgsmål.

Præsentationen skal senere samles med resten af session 10 i én Marp-fil.
