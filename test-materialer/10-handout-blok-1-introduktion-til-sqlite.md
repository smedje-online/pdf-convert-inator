# Session 10 – Blok 1: Første SELECT i SQLite

**Fag:** Programmering · 1. semester · Cybersikkerhed  
**Tid:** 09:05–09:25 (20 minutter)  
**Case:** Du er junioranalytiker i et SOC. En kollega har gemt tre alerts i databasen `soc_alerts.db`. Din opgave er at hente og undersøge dem fra Python.

## Målet med øvelserne

Du skal kunne åbne en eksisterende SQLite-database fra Python, læse rækker med `SELECT`, vælge bestemte kolonner og filtrere med `WHERE`.

## Før du begynder

- Find den udleverede `soc_alerts.db`, og lav en **arbejdskopi**.
- Gem din Python-fil som `read_alerts.py` i den mappe, hvorfra du kører programmet, og læg databasekopien samme sted.
- Brug dit SQL-cheatsheet, hvis du får brug for at slå syntaks op.

## Startkode

Brug koden fra underviserens live coding, eller skriv den selv:

```python
import sqlite3
from pathlib import Path

db_path = Path("soc_alerts.db")

# Kontrollér, at filen findes, inden vi åbner den
if not db_path.is_file():
    print(f"Fejl: Databasefilen '{db_path}' findes ikke.")
    raise SystemExit(1)

conn = sqlite3.connect(db_path)

cursor = conn.execute("SELECT * FROM alerts")

for alert in cursor:
    print(alert)

conn.close()
```

> **Bemærk:** Stien `soc_alerts.db` er relativ til den mappe, du **kører programmet fra** (den aktuelle arbejdsmappe). Filkontrollen forhindrer, at SQLite utilsigtet opretter en ny, tom database.

## Core – alle skal løse disse

### Opgave 1 – Hent alle alerts

1. Kør programmet.
2. Kontrollér, at du får **tre rækker** ud.
3. Find ud af, hvad de seks felter i hver række beskriver: `id`, `created_at`, `source_ip`, `description`, `severity` og `status`.

**Spørgsmål:** Hvilket alert er allerede under undersøgelse?

### Opgave 2 – Vælg bestemte kolonner

Ændr SQL-strengen, så du kun henter `id`, `source_ip` og `status`:

```sql
SELECT id, source_ip, status FROM alerts
```

Kør programmet igen.

**Spørgsmål:** Hvad er forskellen på dette resultat og `SELECT * FROM alerts`?

### Opgave 3 – Filtrér med WHERE

Ændr SQL-strengen til:

```sql
SELECT * FROM alerts WHERE status = 'new'
```

1. Kør programmet, og se, hvilke alerts du får.
2. Skift derefter `'new'` til `'investigating'`, og kør igen.

**Spørgsmål:** Hvor mange alerts får du ved hver søgning, og hvorfor?

## Ekstra – hvis du bliver færdig før tid

1. Find alle alerts med `severity = 'high'`.
2. Hent kun `description` og `status` for disse alerts.
3. Åbn `security_events.json` fra session 8, og find loghændelser, der kan forklare ét af de tre alerts. Du må gerne bruge dine tidligere analyseprogrammer.

## Hjælp til fejlfinding

| Problem | Hvad skal du kontrollere? |
|---|---|
| `Databasefilen ... findes ikke` | Ligger `soc_alerts.db` i den aktuelle arbejdsmappe? |
| `no such table: alerts` | Bruger du den **udleverede** database og ikke en tom eller forkert `.db`-fil? |
| Der kommer ingen rækker | Er din `WHERE`-betingelse for snæver? Prøv `SELECT * FROM alerts`. |
| `SyntaxError` i Python | Står SQL-kommandoen inde i en Python-streng, fx `conn.execute("SELECT ...")`? |

## Opsamling

Vær klar til at forklare med dine egne ord:

- Hvad betyder `*` i `SELECT * FROM alerts`?
- Hvad gør `WHERE`?
- Hvorfor gemmer vi alerts i en database, selv om loghændelserne allerede ligger i en JSON-fil?

**I blok 2** arbejder vi videre med søgning og filtrering. Vi ændrer endnu ikke data i databasen.
