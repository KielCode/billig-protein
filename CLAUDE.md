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

## Forsiden (under arbejde)
- Hero-kortet med én "billigst"-vare skal væk. Erstat det med flere linser (pris pr. protein, protein pr. kalorie, proteinkvalitet, evt. klima på kategoriniveau), og lad læseren vælge vægtene.
- Vand: Rema-tal inkluderer vand via vægten. eTilbudsavis-tal har ingen vandinfo.

## Sprog og stil
- Dansk, neutral og forklarende tone.
