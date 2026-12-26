# Billig Protein — kontekst til Claude

Repoet bygger siden https://kielcode.github.io/billig-protein/, som sammenligner pris pr. 100 g protein i danske supermarkeder.

## Pipeline
- `opdater.py` kører hele opdateringen. GitHub Actions (`.github/workflows/opdater.yml`) kører den hver morgen kl. 05:15 / 06:15 dansk tid og committer `docs/`.
- `rema_scraper.py`: Remas produkt-API. Ingen nøgle.
- `tilbud_scraper.py`: eTilbudsavis. Ingen nøgle. Næringsværdierne er ESTIMATER ud fra produktnavn (`naering_kilde: "estimat"`).
- `pdcaas_lookup.py`: proteinkvalitet. `kurator.py`: filtrerer til varer med høj proteinandel. `build_web.py`: bygger siden fra `web/template.html`.
- Kør lokalt: `pip install -r requirements.txt` og `python opdater.py --out docs`.

## Regler
- Ingen hemmeligheder eller nøgler i kode, HTML eller commit-historik. `.env` er gitignored. Ingen API-nøgle bruges i dag. `REMA_ALGOLIA_KEY` er fjernet og må ikke genindføres.
- Commits skal bruge GitHub noreply-adressen. Den private e-mail må ikke committes.
- Push ikke direkte til `main`. Arbejd på en branch og lav en PR, som ejeren godkender.
- Vis tydeligt, når tal er estimater, især for tilbudsvarer fra eTilbudsavis.
- Undgå generaliserede påstande som "det perfekte produkt". Skriv forklaringer som betingelser: "hvis du vil have X, er A godt; hvis du vil have Y, er B bedre".

## Forsiden
- Forsiden kårer ikke én vare. Læseren vægter fire hensyn med skydere (0–3): pris pr. 100 g protein, protein pr. 100 kcal, proteinkvalitet (PDCAAS) og klima. Klima tæller ikke med fra start, fordi tallet er det groveste.
- Klima er et groft tal pr. kategori (CONCITO, Den Store Klimadatabase 1.2; `KLIMA_KILDE` i `build_web.py`). Pålæg, proteinprodukter og færdigretter har intet tal.
- Kostvalget (uden svinekød, vegetarisk, vegansk) bygger kun på navn og kategori (`kost()` i `kurator.py`). Tvivlsomme varer skjules.
- Ingen butik fremhæves. Genindfør ikke "billigst"-kort, placeringsnumre eller "Billigst"-mærker.
- Butiksikonerne (`web/butikker/`) er butikkernes varemærker, og butikkerne er ikke spurgt.
- Vand: Rema-tal inkluderer vand via vægten. eTilbudsavis-tal har ingen vandinfo.

## Sprog og stil
- Dansk, neutral og forklarende tone.
