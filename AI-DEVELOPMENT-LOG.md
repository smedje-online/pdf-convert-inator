# AI Development Log – md2pdf

**Projekt:** md2pdf  
**Periode:** 31. oktober 2026 –  
**Formål:** Dokumentere erfaringer med AI-assisteret softwareudvikling med fokus på beslutninger, kodeforståelse, kvalitet, verifikation og læring.

## Arbejdsmetode

Projektet anvendes både til udvikling af et selvstændigt CLI-værktøj til Markdown-til-PDF-konvertering og som en læreproces med relevans for programmeringsundervisningen på professionsbacheloruddannelsen i cybersikkerhed.

Arbejdsdelingen er:

- **Udvikler:** Formulerer krav, træffer designbeslutninger og vurderer implementeringen.
- **GitHub Copilot i PyCharm Chat:** Foreslår design, implementerer kode, udvikler tests og foretager indledende code review.
- **ChatGPT:** Fungerer som uafhængig reviewer, kritisk sparringspartner og didaktisk vejleder.

Den aftalte proces er:

1. Krav og acceptkriterier formuleres.
2. AI foreslår design og teststrategi uden at implementere.
3. Designet gennemgås og justeres.
4. AI implementerer løsningen.
5. Implementeringen testes og evalueres.
6. Erfaringer dokumenteres, og ændringer versionsstyres.

---

## 2026-10-31 – Aktivitet 1: Projektetablering og arkitektur

### 1. Intention

At videreudvikle et eksisterende Python-script til et generelt, installerbart CLI-værktøj, der ikke er bundet til et bestemt undervisningsprojekt.

Værktøjet skal på sigt kunne anvendes fra både terminal og VSCodium.

### 2. AI-bidrag

ChatGPT foreslog en Python-package med `src`-layout og en opdeling i:

- `cli.py` – argumenthåndtering og brugerinteraktion.
- `converter.py` – konvertering gennem Pandoc.
- `discovery.py` – senere filopdagelse og glob-understøttelse.

Der blev desuden etableret `pyproject.toml` med et CLI-entry point og en udviklingsinstallation med `pip install -e .`.

### 3. Mine beslutninger

- PyCharm anvendes som udviklingsmiljø.
- Programmet skal i første omgang være et rent kommandolinjeværktøj.
- VSCodium-integration skal senere kunne etableres gennem Tasks.
- Implementeringsarbejdet flyttes til GitHub Copilot i PyCharm Chat.
- ChatGPT anvendes fremover primært til review, kvalitetskontrol og vejledning.

### 4. Verifikation

Enkeltfilkonvertering blev gennemført med den nye projektstruktur og fungerede.

Git-repository blev initialiseret i PyCharm.

### 5. Refleksion

Projektet illustrerer, hvordan AI kan understøtte etableringen af en softwarearkitektur, men også hvordan udvikleren må beslutte, hvilke abstraktioner der er nødvendige.

Arbejdsdelingen mellem to AI-systemer er et bevidst forsøg på at adskille kodeproduktion fra kritisk vurdering.

### 6. Opfølgning

Udvide programmet med bulk-konvertering og filnavnsmønstre.

---

## 2026-10-31 – Aktivitet 2: Glob og bulk-konvertering

### 1. Intention

At understøtte konvertering af flere Markdown-filer gennem filnavnsmønstre uden at ændre den eksisterende konverteringsmotor.

Eksempel:

`md2pdf "10-handout-blok-*.md"`

### 2. AI-bidrag

GitHub Copilot i PyCharm foreslog og implementerede et selvstændigt `discovery.py` med:

- Glob-matching, herunder rekursive mønstre med `**`.
- Udvidelse af `~` og understøttelse af relative stier.
- Filtrering af Markdown-filer.
- Deduplikering og deterministisk sortering.

`cli.py` blev ændret, så flere filer kan konverteres i én kørsel, og så fejl i én konvertering ikke afbryder de øvrige.

`converter.py` blev bevaret uændret.

Der blev udviklet 20 automatiserede tests.

### 3. Mine beslutninger

Efter eksternt review blev følgende designvalg fastholdt:

- Et mønster uden matches må ikke forhindre behandling af filer fra andre mønstre.
- Glob-matching følger almindelig case-sensitive semantik.
- Kontrollen af filendelsen `.md` er case-insensitive.
- `-o` kan kun anvendes, hvis præcis én fil skal konverteres.
- Fejl i en enkelt konvertering stopper ikke batchen.
- Der introduceres ikke en separat `convert_many()`-abstraktion endnu.

### 4. Verifikation

Alle 20 automatiserede tests bestod.

Testene anvendte mocks af `convert()` og verificerede derfor ikke en egentlig Pandoc-konvertering.

Den eksisterende enkeltfilkonvertering havde tidligere været afprøvet manuelt.

### 5. Refleksion

**Observation 1 – Teknisk korrekthed og produktadfærd**

AI'ens oprindelige design ville fejle, hvis ét af flere filnavnsmønstre ikke gav resultater.

Reviewet identificerede, at denne adfærd ikke var hensigtsmæssig ved bulk-konvertering.

Det illustrerer forskellen mellem at implementere en teknisk sammenhængende løsning og at træffe en hensigtsmæssig produktbeslutning.

**Observation 2 – Automatiserede tests er ikke systemverifikation**

De 20 beståede tests gav dokumentation for discovery- og CLI-logikken, men ikke for samspillet med Pandoc og LaTeX.

Der blev dermed identificeret behov for at skelne mellem unit tests, CLI-tests og integrationstests.

### 6. Opfølgning

- Tilføje tests af `converter.py`.
- Verificere integrationen med Pandoc.
- Undersøge korrekt installation uden for udviklingsprojektet.

---

## 2026-10-31 – Aktivitet 3: Packaging og testbarhed

### 1. Intention

At fjerne afhængigheden af projektets udviklingsstruktur og sikre, at md2pdf fungerer som en installeret Python-package.

Samtidig skal tests udvides, så selve konverteringsmotoren og dens integration med Pandoc bliver verificeret.

### 2. AI-bidrag

GitHub Copilot i PyCharm gennemførte først et code review og identificerede blandt andet:

- Skabelonstier bundet til projektstrukturen.
- Manglende tests af `converter.py`.
- Manglende Pandoc-integrationstest.
- Forbedringsmuligheder ved fejlhåndtering og bulk-konvertering.
- En række mulige udvidelser såsom parallelisering, timeout og mere avanceret fejlhåndtering.

Efter prioritering blev opgaven afgrænset til packaging og testbarhed.

AI implementerede derefter:

- Flytning af `pandoc.yaml` og `header.tex` til `src/md2pdf/templates/default/`.
- Skabelonopslag med `importlib.resources`.
- Package-data-konfiguration i `pyproject.toml`.
- 13 nye unit tests af `converter.py`.
- Én integrationstest med rigtig Pandoc-konvertering.

Eksisterende CLI- og discovery-funktionalitet blev bevaret.

### 3. Mine beslutninger

- Anvende `importlib.resources` frem for projekt-relative stier.
- Inkludere skabeloner som package-data.
- Anvende eksplicitte filtype-mønstre for `.yaml` og `.tex`.
- Undlade nye exception-hierarkier og generel refaktorering.
- Udskyde parallelisering, timeout, atomisk output og yderligere CLI-features.
- Kræve reel wheel-verifikation i et isoleret Python-miljø.
- Fastholde, at AI først fremlægger design og teststrategi, inden implementering.

### 4. Verifikation

**Automatiserede tests:**

- 34 bestået.
- 0 fejlet.
- 0 sprunget over.

**Wheel-verifikation:**

- Begge skabelonfiler blev fundet i den byggede wheel.
- Pakken blev installeret i et nyt virtuelt miljø uden editable installation.
- CLI'en blev kørt uden for projektmappen.
- En rigtig PDF blev genereret med Pandoc.
- Den genererede fil havde PDF-signatur og en størrelse på cirka 47 KB.
- En ukendt skabelon gav forventet fejl og exitkode 1.

**Afvigelse:**

Systemets `python3 -m venv` kunne ikke anvendes direkte, fordi `python3.12-venv` manglede.

AI benyttede derfor projektets eksisterende Python-miljø til at oprette et isoleret miljø og gennemførte wheel-verifikationen derfra.

Der blev ikke ændret programkode som følge af miljøproblemet.

### 5. Refleksion

**Observation 1 – AI som både implementør og kontrollant**

AI foreslog designet, implementerede det og gennemførte en væsentlig del af verifikationen.

Dette er effektivt, men indebærer risiko for, at fejl i AI'ens forståelse videreføres fra design til tests.

Uafhængigt review og eksplicitte acceptkriterier er derfor vigtige.

**Observation 2 – Afgrænsning begrænser unødvendig kompleksitet**

Det oprindelige code review identificerede mange mulige forbedringer. Ikke alle var relevante for den aktuelle iteration.

Ved at prioritere packaging og testbarhed blev implementeringen afgrænset til et konkret problem.

Det demonstrerer betydningen af problemformulering, prioritering og arkitektonisk dømmekraft i AI-assisteret udvikling.

**Observation 3 – Forskellige former for verifikation**

Unit tests dokumenterer isoleret adfærd, mens integrationstests dokumenterer samspillet med eksterne værktøjer.

Wheel-verifikationen tilføjede en tredje dimension: at den distribuerede software faktisk fungerer uden for udviklingsmiljøet.

Disse testformer supplerer hinanden og kan ikke uden videre erstatte hinanden.

**Observation 4 – Håndtering af uforudsete problemer**

AI fandt en alternativ løsning på et problem med det lokale Python-miljø uden at udvide opgavens scope.

Dette er et eksempel på hensigtsmæssig problemløsning inden for fastlagte rammer.

### 6. Opfølgning

- Gennemgå ændringerne og afslutte iterationen med et Git-commit.
- Gennemføre næste iteration med `--output-dir`.

---

## Planlagt – Aktivitet 4: Outputmapper

**Status:** Ikke påbegyndt.

### Foreløbige krav

- Understøttelse af `--output-dir` ved enkeltfil- og bulk-konvertering.
- Relative outputmapper fortolkes i forhold til hver enkelt kildefils mappe.
- Absolutte outputmapper anvendes direkte.
- Manglende outputmapper oprettes automatisk.
- `-o` og `--output-dir` kan ikke kombineres.
- Eksisterende standardadfærd bevares.
- Navnekollisioner må ikke medføre utilsigtet overskrivning.

Design og tests skal godkendes før implementering.

---

## Foreløbige didaktiske observationer

På baggrund af de første tre aktiviteter tegner der sig fem relevante kompetenceområder i AI-assisteret programmering:

| Kompetence | Observeret betydning |
|---|---|
| Problemformulering | At afgrænse opgaver og definere acceptkriterier |
| Arkitektonisk dømmekraft | At vurdere nødvendige og unødvendige abstraktioner |
| Code review | At undersøge AI-forslag kritisk |
| Verifikation | At skelne mellem beståede tests og faktisk systemadfærd |
| Processtyring | At fastholde scope og en iterativ udviklingsproces |

### Foreløbig hypotese

AI-assisteret softwareudvikling kan forskyde en del af udviklerens arbejde fra direkte kodeproduktion mod specifikation, arkitektoniske beslutninger, evaluering og verifikation.

Projektet giver anledning til at undersøge denne mulige forskydning, men dokumenterer endnu ikke, at den faktisk finder sted.

### Metodiske begrænsninger

Loggen er en retrospektiv rekonstruktion af udviklingsforløbet baseret på samtaler, implementeringsrapporter og reviewbeslutninger.

Den er ikke en fuldstændig registrering af udviklerens handlinger eller GitHub Copilot i PyCharm's dialoger.

De didaktiske observationer skal derfor betragtes som analytiske refleksioner og foreløbige hypoteser, ikke som dokumenterede læringseffekter.

Git-historik, konkrete kodeændringer, testresultater og eventuelt udvalgte AI-dialoger kan senere anvendes som supplerende dokumentation.