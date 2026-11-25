# Professor careers in Switzerland: Interactive career map and analysis scripts

This repository contains an interactive map of the careers of 485 professors who took up their first professorship at one of four Swiss universities (ETH Zurich, the University of Zurich, the University of Lausanne, and Università della Svizzera italiana) between 2017 and 2025. It also contains the Python scripts that produce the tables in Chapter 4 of my PhD thesis, *A Quantitative Approach to Professorial Recruitment and Academic Careers in Switzerland* (Università della Svizzera italiana, 2026), and the script that builds the map.

**Open the map:** https://YOUR-USERNAME.github.io/professor-careers-switzerland/

The map is a single HTML file (`index.html`). It also works offline: download the file and open it in a web browser.

## What the map shows

Each career starts with the earliest degree reported in the CV and ends with the first professorship (assistant, associate, or full professor) at the hiring university. Each professor is a mark that moves to a new place when a degree or a main position begins.

- **Places** at three levels: countries; language areas (in Switzerland, the language region of the institution; abroad, the official languages of the country); and institutions (the four hiring universities separately, other Swiss institutions grouped by city, institutions abroad grouped by country).
- **Time** on three scales: calendar years, years since the highest degree, and years to the first professorship.
- **Views:** the map, with the moves and the positions held at the same time; the timeline of one career, or of two on the same time axis; an overview of all careers, aligned on the first professorship; the stages the professors held in each year before the first professorship; and tables that compare groups (Dimensions).
- **Color** by field, university, career path, language area, or the order of the main positions.
- **Filters:** university, field, gender, year of the first professorship, rank at entry, phase (before, during, or after the PhD), the four career paths used in Chapter 5 of the thesis, and the order of the main positions.

The tables marked "as in the thesis" give the figures reported in Chapter 4. The other figures on the page are approximate and meant for exploration; the figures reported in the thesis come from the analysis scripts.

![Where the professors were five years before their first professorship](figures/map_years_to_appointment.png)

## Data

The careers were coded by hand from the professors' CVs, with one coding scheme for all universities and fields (thesis, Chapter 2 and Appendix A). The coded data are not published in this repository.

This is the public version of the map:

- the identifiers of the professors are replaced by codes (P001 to P485) in random order;
- institutions other than the four hiring universities appear only by type (higher education institution, or organization outside higher education) and by city or country;
- position titles and faculties are removed.

## Scripts

The scripts in `scripts/` read the coded data, which are not included here. They are published so that the rules behind every table and the map can be read.

| Script | What it does |
|---|---|
| `ch4_common.py` | Reads the data; defines the professors, degrees, positions, and career path used by the analysis scripts |
| `ch4_0_summary.py` | Summary statistics of the population |
| `ch4_rq1_space.py` | RQ1: countries of the degrees before the PhD; moves between institutions, language areas, and countries |
| `ch4_rq2_sequence.py` | RQ2: positions by type and sector, their order, and the rank at entry |
| `ch4_rq3_timing.py` | RQ3: years to the first professorship, length of positions, positions held at the same time |
| `ch4_rq4_space_time.py` | RQ4: years and rank at entry by moves between countries; earlier professorships abroad |
| `build_career_map.py` | Builds the map page, in a full version or in the public version (`--public`), and a check sheet that compares the map's figures with those reported in Chapter 4 |

Each script explains its logic at the top. The lists of Swiss institutions with their city and language region name small employers, so they are empty in this repository; the published map was built with the full lists. A rebuild with the published script therefore places more Swiss institutions under "Switzerland (other)".

To rebuild the public map (this needs the coded data):

```
python scripts/build_career_map.py --data MASTER_DATA.xlsx --world index.html --out new_map.html --public
```

`--world` takes an earlier map page (or a `world.json` file) for the country outlines. `--d3 d3.min.js` puts the d3 library inside the page, so that it opens without internet. `--version` and `--doi` fill in the footer of the page.

Requirements: Python 3, pandas, openpyxl.

## Citation

Eldemir, P. (2026). *Professor careers in Switzerland: Interactive career map and analysis scripts* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.XXXXXXX

## License

- The scripts in `scripts/` are released under the MIT License (see `LICENSE`).
- The map (`index.html`) and the documentation (this README and the files in `figures/`) are released under the Creative Commons Attribution 4.0 International License, CC BY 4.0 (see `LICENSE-CC-BY-4.0.md`).
- The map page contains [d3](https://d3js.org) (ISC License; its license notice is inside `index.html`) and country boundaries from [Natural Earth](https://www.naturalearthdata.com) (public domain) via [world-atlas](https://github.com/topojson/world-atlas).

## Contact

Pınar Eldemir, Università della Svizzera italiana (USI), Faculty of Communication, Culture and Society.
