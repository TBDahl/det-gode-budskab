# Manifest for Nytestamentlig Oversættelse til Dansk

## 1. Formål og grundlag

Dette projekt har som mål at oversætte samtlige 27 skrifter i Det Nye Testamente til dansk ud fra **nutidens videnskabelige forståelse** — baseret på historisk-kritisk bibelforskning, moderne tekstkritik, koine-græsk filologi og antikhistorie — **ikke** ud fra religiøs dogmatik, kirkelig tradition eller konfessionel teologi.

Oversættelsen arbejder i to sammenhængende trin for hvert skrift, begyndende med det korteste skrift i Det Nye Testamente og arbejdende sig op til det længste:

1. **Konservativ ord-for-ord-oversættelse** direkte fra den videnskabelige græske grundtekst.
2. **Hverdagsdansk udgave** udarbejdet direkte på grundlag af ord-for-ord-oversættelsen, skrevet på naturligt nutidigt dansk og tro mod tekstens faktiske historiske og sproglige mening.

---

## 2. Videnskabelige principper

### 2.1 Historisk-kritisk, ikke-konfessionel metode
- Hvert skrift behandles som et selvstændigt antikt dokument fra 1.–2. århundrede e.v.t., forankret i sin egen sociale, sproglige og historiske kontekst i den græsk-romerske og tidlig-jødiske verden.
- Tekster fra forskellige forfattere harmoniseres ikke med hinanden. Spændinger, uoverensstemmelser, uafklarede formuleringer og tvetydigheder bevares, når de findes i grundteksten.
- Traditionelle forfatternavne (fx "Johannes", "Matthæus", "Paulus") bruges som konventionelle bogtitler, mens spørgsmål om historisk forfatterskab og datering beskrives neutralt i indledninger og noter ud fra aktuel forskningskonsensus.
- Tidsangivelser i indledninger og noter følger videnskabelig standard (`f.v.t.` / `e.v.t.`).

### 2.2 Tekstkritisk grundlag
- **Primær grundtekst:** Den moderne kritiske konsensustekst repræsenteret ved **Nestle-Aland 28. udgave (NA28)** / **Editio Critica Maior (ECM)** og **SBL Greek New Testament (SBLGNT)**.
- Senere middelalderlige/byzantinske tilføjelser (som kendes fra *Textus Receptus* og ældre kirkelige bibeloversættelser) medtages ikke i hovedteksten.
- Væsentlige tekstvarianter mellem tidlige håndskrifter og kritiske udgaver dokumenteres åbent i hvert skrifts notefil (`03-noter.md`).
- Versnummerering følger NA28/SBLGNT (fx 15 vers i 3. Johannesbrev, hvor visse ældre traditioner samler v. 14–15).

---

## 3. To-trins oversættelsesproces

Hvert skrift får sin egen mappe (`NN-skriftnavn/`) med tre faste filer:

| Fil | Indhold | Formål |
| --- | --- | --- |
| `01-ord-for-ord.md` | Græsk grundtekst (NA28/SBLGNT) + konservativ ord-for-ord-oversættelse på dansk | Fuld sproglig gennemsigtighed; viser syntaks, ordvalg og grammatisk struktur så tæt på græsk som muligt |
| `02-hverdagsdansk.md` | Historisk kortintroduktion + ren, sammenhængende hverdagsdansk udgave | Læsevenlig, nutidig dansk tekst udledt af `01-ord-for-ord.md` og tro mod originalens mening og tone |
| `03-noter.md` | Filologiske, historisk-kritiske og tekstkritiske noter | Forklarer oversættelsesvalg fra Trin 1 til Trin 2, antikke begreber og relevante håndskriftsvarianter |

### Regler for Trin 1: Konservativ ord-for-ord-oversættelse
- **Formel ækvivalens:** Hvert græsk ord og hver grammatisk konstruktion gengives så nøjagtigt og konsekvent som dansk tillader uden at blive ulæseligt.
- **Ordstilling og syntaks:** Græsk ordstilling, participialkonstruktioner, konjunktioner (`γάρ`, `οὖν`, `δέ`, `ἵνα`) og billedsprog bevares så vidt muligt.
- **Underforståede ord:** Ord, som dansk kræver for grammatisk forståelighed, men som ikke står eksplicit på græsk, sættes i `[kantede parenteser]`.
- **Ingen glatning:** Gentagelser, kantede overgange og udtryk, der lyder fremmede på moderne dansk (fx `ἐν ἀληθείᾳ περιπατεῖς` = "i sandhed vandrer du"), bevares råt i Trin 1.

### Regler for Trin 2: Hverdagsdansk udgave
- **Bygger på Trin 1:** Udarbejdes direkte ved at omsætte den konservative ord-for-ord-oversættelse til naturligt nutidigt dansk, med løbende kontrol mod grundteksten.
- **Tro mod meningen:** Oversætter *betydning*, *retorisk funktion* og *social tone* — hverken udvandet til parafrase eller stivnet i gammeldags "bibeldansk".
- **Ingen kirkelig patinering:** Arkaismer ("thi", "sandelig", "overmåde", "vandre i", "velsignet være") undgås, medmindre en passage i grundteksten bevidst efterligner højtidelig liturgisk eller Septuaginta-præget stil.
- **Gennemsigtighed:** Hvor et enkelt ord i hverdagsdansk vælger én fortolkning ud af flere fagligt mulige, redegøres der for det i `03-noter.md`.

---

## 4. Terminologisk politik (Filologisk præcision frem for kirkelig vanetænkning)

Flere hyppige koine-græske ord har gennem århundreder fået en snæver eller anakronistisk kirkelig betydning på dansk. I dette projekt oversættes de efter deres faktiske antikke sprogbrug:

| Græsk begreb | Traditionel kirkelig gengivelse | Videnskabelig/filologisk linje i dette projekt |
| --- | --- | --- |
| `ἐκκλησία` (*ekklēsia*) | kirke / menighed | **forsamling** (Trin 1), **forsamling** / **menighed** / **gruppe** efter kontekst (Trin 2). Ordet betød en forsamling af borgere eller medlemmer, ikke en kirkebygning eller senere institution. |
| `πρεσβύτερος` (*presbyteros*) | præst / ældste | **den ældre** / **ældste** (aldrig det anakronistiske "præst"). |
| `δοῦλος` (*doulos*) | tjener | **slave** (bevarer den historiske realitet af antikt slaveri). |
| `διάκονος` (*diakonos*) | diakon | **tjener** / **medhjælper** / **udsending** efter kontekst. |
| `πίστις` / `πιστός` (*pistis* / *pistos*) | tro / troende | **tillid**, **trofasthed**, **loyalitet**, **pålidelighed**, **overbevisning** efter kontekst — ikke refleksivt reduceret til dogmatisk "tro". |
| `ἀδελφοί` (*adelphoi*) | brødre | **brødre** i Trin 1; i Trin 2 vurderes konteksten: **brødre** (når det konkret gælder mænd) eller **søskende** / **trosfæller** / **fæller**, når pluralis efter antik sprogbrug omfatter både mænd og kvinder. |
| `ἔθνη` / `ἐθνικοί` (*ethnē* / *ethnikoi*) | hedninger | **folkeslagene** / **ikke-jøder** / **udenforstående** efter kontekst (undgår senere polemisk/nedsættende klang, medmindre teksten selv markerer skarp out-group-afgrænsning). |
| `Χριστός` (*Christos*) | Kristus | **den salvede** / **Messias** (som titel) eller **Kristus** (hvor det bruges som tilnavn/navn). |
| `κύριος` (*kyrios*) | Herren | **herre** (uden kunstig ærbødighedskapitalisering). |
| `ψυχή` (*psychē*) | sjæl | **liv**, **person**, **indre**, **sind** efter kontekst (i Trin 1 ofte **sjæl**/**liv**). Antikkens *psychē* er ikke automatisk en senere dualistisk "udødelig sjæl". |
| **Store bogstaver** | Han / Ham / Hans | Følger normal dansk retskrivning: pronominer skrives med lille (`han`, `ham`, `hans`). Antikke græske majuskelhåndskrifter havde ikke skelnen mellem store og små bogstaver. `Gud` skrives med stort, når det fungerer som egennavn (`ὁ θεός`), ellers med lille (`gud`/`guder`). |

---

## 5. Kvalitetstjek pr. skrift

Før et skrift markeres som færdigt, gennemføres fem kontroller:

1. **Grundteksttjek:** Alle vers er kontrolleret mod NA28/SBLGNT.
2. **Trin 1-tjek:** Ingen umarkerede tilføjelser; underforståede danske ord står i `[...]`.
3. **Trin 2-tjek:** Sproget lyder som naturligt, nutidigt dansk uden at tabe, tilføje eller dreje grundtekstens mening.
4. **Fagligt tjek:** Historisk kontekst, nøglebegreber og tekstvarianter er dokumenteret neutralt i `03-noter.md`.
5. **Indekstjek:** Status er opdateret i både `MANIFEST.md` og `manifest.json`.

---

## 6. Oversættelsesrækkefølge (Mindste til største skrift)

Rækkefølgen er sorteret stigende efter græsk ordantal i NA28/SBLGNT (ca. 138.000 ord i alt).  
*Bemærk:* Målt på **græsk ordantal** er **3. Johannesbrev** (~219 ord) det korteste skrift i Det Nye Testamente (mens 2. Johannesbrev har færre vers: 13 mod 15, men flere ord: ~245).

| Nr. | Mappe | Skrift | Græske ord (ca.) | Vers (NA28) | Status |
| --- | --- | --- | ---: | ---: | --- |
| 01 | `01-3-johannesbrev` | 3. Johannesbrev | 219 | 15 | Færdig |
| 02 | `02-2-johannesbrev` | 2. Johannesbrev | 245 | 13 | Færdig |
| 03 | `03-filemonbrevet` | Filemonbrevet | 335 | 25 | Færdig |
| 04 | `04-judasbrevet` | Judasbrevet | 461 | 25 | Færdig |
| 05 | `05-titusbrevet` | Titusbrevet | 659 | 46 | Færdig |
| 06 | `06-2-thessalonikerbrev` | 2. Thessalonikerbrev | 823 | 47 | Færdig |
| 07 | `07-2-petersbrev` | 2. Petersbrev | 1.099 | 61 | Færdig |
| 08 | `08-2-timotheusbrev` | 2. Timotheusbrev | 1.238 | 83 | Færdig |
| 09 | `09-1-thessalonikerbrev` | 1. Thessalonikerbrev | 1.481 | 89 | Færdig |
| 10 | `10-kolossenserbrevet` | Kolossenserbrevet | 1.582 | 95 | Færdig |
| 11 | `11-1-timotheusbrev` | 1. Timotheusbrev | 1.591 | 113 | Færdig |
| 12 | `12-filipperbrevet` | Filipperbrevet | 1.629 | 104 | Færdig |
| 13 | `13-1-petersbrev` | 1. Petersbrev | 1.684 | 105 | Færdig |
| 14 | `14-jakobsbrevet` | Jakobsbrevet | 1.742 | 108 | Færdig |
| 15 | `15-1-johannesbrev` | 1. Johannesbrev | 2.141 | 105 | Færdig |
| 16 | `16-galaterbrevet` | Galaterbrevet | 2.230 | 149 | Færdig |
| 17 | `17-efeserbrevet` | Efeserbrevet | 2.442 | 155 | Færdig |
| 18 | `18-2-korintherbrev` | 2. Korintherbrev | 4.477 | 257 | Færdig |
| 19 | `19-hebraeerbrevet` | Hebræerbrevet | 4.953 | 303 | Færdig |
| 20 | `20-1-korintherbrev` | 1. Korintherbrev | 6.830 | 437 | Færdig |
| 21 | `21-romerbrevet` | Romerbrevet | 7.111 | 433 | Færdig |
| 22 | `22-johannes-aabenbaring` | Johannes' Åbenbaring | 9.851 | 404 | Færdig |
| 23 | `23-markusevangeliet` | Markusevangeliet | 11.304 | 678 | Færdig |
| 24 | `24-johannesevangeliet` | Johannesevangeliet | 15.635 | 879 | Færdig |
| 25 | `25-matthaeusevangeliet` | Matthæusevangeliet | 18.346 | 1.071 | Færdig |
| 26 | `26-apostlenes-gerninger` | Apostlenes Gerninger | 18.450 | 1.007 | Færdig |
| 27 | `27-lukasevangeliet` | Lukasevangeliet | 19.482 | 1.151 | Færdig |
