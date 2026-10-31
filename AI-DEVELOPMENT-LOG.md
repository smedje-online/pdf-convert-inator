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

## 2026-10-31 – Aktivitet 4: Outputmapper og kollisionskontrol

### 1. Intention

At udvide md2pdf med fleksibel placering af genererede PDF-filer ved både enkeltfil- og bulk-konvertering.

Det centrale krav var, at relative outputmapper skulle fortolkes i forhold til den enkelte Markdown-fils placering og ikke processens aktuelle arbejdsmappe.

Derudover skulle programmet forhindre, at flere kildefiler utilsigtet overskrev den samme PDF under en bulk-konvertering.

### 2. AI-bidrag

GitHub Copilot, integreret i PyCharm AI Chat, foreslog et design, som bevarede den eksisterende modulstruktur.

Implementeringen omfattede:

- En ny funktion `output_path()` i `converter.py` til beregning af outputstier.
- Et nyt CLI-argument `--output-dir`.
- Gensidig udelukkelse mellem `-o` og `--output-dir` gennem `argparse`.
- Kollisionskontrol af samtlige planlagte outputstier inden første konvertering.
- Udvidet fejlhåndtering med `OSError`.
- Fejlmeddelelser, som identificerer den kildefil, der fejlede.

Copilot identificerede selv, at den eksisterende fejlhåndtering ikke dækkede alle de filsystemfejl, som den nye funktionalitet kunne introducere.

Der blev implementeret 15 nye tests fordelt på `test_converter.py` og `test_cli.py`.

### 3. Mine beslutninger

Følgende designvalg blev godkendt efter review:

- Relative outputmapper beregnes i forhold til hver enkelt kildefils mappe.
- Absolutte outputmapper anvendes direkte.
- `convert()` beholder sin eksisterende signatur.
- CLI'en sender kun en beregnet outputsti til `convert()`, når `--output-dir` er anvendt.
- Hvis to kildefiler ville generere samme outputfil, afvises hele kørslen inden første konvertering.
- Eksisterende PDF-filer må fortsat overskrives ved gentagen konvertering.
- En filsystemfejl ved én kilde må ikke afbryde behandlingen af øvrige filer.
- Der introduceres ingen nye klasser, moduler eller generelle abstraktioner.

Der blev også stillet krav om, at tests skulle verificere faktisk systemadfærd, eksempelvis at ingen filer konverteres, når en kollision opdages.

### 4. Verifikation

**Automatiserede tests:**

- 49 bestået.
- 0 fejlet.
- 15 nye tests i denne iteration.

Testene omfattede blandt andet:

- Relative og absolutte outputmapper.
- Outputmapper ved enkeltfil- og bulk-konvertering.
- Gensidig udelukkelse mellem outputargumenter.
- Kollisioner mellem forskellige kildefiler.
- Fortsat bulk-konvertering efter `OSError`.
- Fejl, hvor en outputmappe allerede eksisterer som almindelig fil.

**Reelle Pandoc-konverteringer:**

Copilot rapporterede vellykket konvertering med både relative og absolutte outputmapper.

Det blev desuden verificeret, at:

- Manglende outputmapper oprettes.
- Relative outputmapper placeres ved kildefilerne, selvom kommandoen køres fra en anden mappe.
- Kollisioner medfører exitkode 1 uden genererede PDF-filer.
- Konflikt mellem `-o` og `--output-dir` medfører exitkode 2.
- Fejl ved én outputmappe ikke forhindrer konvertering af øvrige filer.

**Uafhængigt code review:**

ChatGPT gennemgik de fire ændrede kildefiler og testfiler.

Implementeringen blev vurderet til at opfylde de aftalte acceptkriterier uden behov for yderligere refaktorering før commit.

Reviewet identificerede enkelte mindre forbedringsmuligheder, men ingen forhold, som blev vurderet til at blokere afslutning af iterationen.

### 5. Refleksion

**Observation 1 – AI kan identificere afledte konsekvenser**

Copilot identificerede selv, at introduktionen af `--output-dir` kunne medføre nye typer filsystemfejl, som den eksisterende exception-håndtering ikke dækkede.

Det illustrerer, at AI kan bidrage med konsekvensanalyse og ikke alene kodegenerering.

Den menneskelige kontrol består fortsat i at vurdere konsekvensernes relevans og formulere de nødvendige acceptkriterier.

**Observation 2 – Verifikation af adfærd frem for implementering**

Kollisionskontrollen skulle ikke blot identificere en konflikt, men forhindre enhver konvertering i den pågældende kørsel.

Derfor blev det et eksplicit testkrav, at `convert()` ikke måtte blive kaldt, når en kollision blev opdaget.

Dette illustrerer betydningen af at formulere tests på baggrund af ønsket systemadfærd frem for den konkrete implementering.

**Observation 3 – Bevarelse af eksisterende arkitektur**

Den nye funktionalitet blev implementeret uden at ændre `convert()`-funktionens signatur eller introducere yderligere moduler.

Det viser, hvordan en eksisterende arkitektur kan udvides gennem små, afgrænsede ændringer.

Samtidig demonstrerer det betydningen af at holde AI-assisteret udvikling inden for et aftalt scope.

**Observation 4 – Uafhængigt review af AI-genereret kode**

Det efterfølgende review identificerede blandt andet, at nogle outputstier beregnes mere end én gang, og at undtagelser under planlægningen ikke håndteres på samme måde som fejl under konverteringen.

Begge observationer blev vurderet som mindre væsentlige i den aktuelle kontekst.

Det illustrerer, at code review ikke nødvendigvis skal føre til yderligere ændringer. En væsentlig del af reviewarbejdet består i at vurdere, hvilke forbedringer der faktisk er nødvendige.

### 6. Opfølgning

- Afslutte iterationen med et Git-commit, hvis dette ikke allerede er gennemført.
- Afprøve det eksisterende CLI gennem VSCodium Tasks.
- Observere eventuelle nye behov gennem anvendelse i almindeligt arbejde.
- Overveje bedre fejlhåndtering ved planlægning af outputstier i en senere iteration.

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

### Fra kodeproduktion til kontrol med systemadfærd

Iteration 3 bidrager med endnu et eksempel på, hvordan AI-assisteret programmering kan ændre udviklerens arbejdsopgaver.

Copilot har varetaget en betydelig del af den konkrete implementering og testudvikling, mens reviewprocessen især har koncentreret sig om:

- Præcisering af forventet systemadfærd.
- Vurdering af arkitektoniske konsekvenser.
- Identifikation af potentielle fejlsituationer.
- Formulering af verificerbare acceptkriterier.
- Prioritering af nødvendige forbedringer frem for mulige forbedringer.

Det understøtter den foreløbige hypotese om en mulig forskydning fra kodeproduktion mod specifikation, vurdering og verifikation.

Det er dog fortsat en analytisk observation fra udviklingsprocessen og ikke dokumentation for en generel ændring i programmeringskompetencer eller læringseffekt.
