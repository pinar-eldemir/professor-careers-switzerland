# Paths to the Professorship in Switzerland: Interactive Career Map

Interactive companion webpage to **Chapter 4** of the PhD dissertation:

> Eldemir, P. (2026). *A Quantitative Approach to Professorial Recruitment and Academic Careers in Switzerland*. Faculty of Communication, Culture and Society, Università della Svizzera italiana (USI).

## What This Map Shows
The application visualizes the complete pre-appointment academic and non-academic careers of all **485 professors** recruited to their first professorship (2017–2025) at four Swiss universities: **ETH Zurich (ETHZ)**, **University of Zurich (UZH)**, **University of Lausanne (UNIL)**, and **Università della Svizzera italiana (USI)**.

### Key Features
* **Guided Chapter 4 Views:** One-click presets aligned with the chapter's core analytical debates (*Arrival at appointment*, *Five years before appointment*, *Mobility vs. Language areas*, *Tenure track vs. Chair system*, and *Fragmentation & concurrent roles*).
* **Three Spatial Levels:** Switch dynamically between *Countries*, *Language areas*, and *Institutions* with a fisheye lens enlarging Switzerland.
* **Four Interactive Views:** Animated *Map*, *Individual timeline* (with side-by-side comparison), *Group overview* (all 485 trajectories aligned on appointment), and *Dimensions* (group comparison tables with box plots and Excel export).
* **Publication Export & Accessibility:** One-click PNG download/copy, dark/light mode toggle, and keyboard shortcuts (`Space` to play/pause, `←`/`→` to step by year).

## Publishing on GitHub Pages
1. Push the contents of this folder (`index.html`, `build_career_map.py`, `README.md`) to your GitHub repository `https://github.com/pinar-eldemir/professor-careers-switzerland`.
2. In GitHub, go to **Settings → Pages**.
3. Under **Build and deployment**, select **Deploy from a branch**, choose **`main`** and **`/ (root)`**, and click **Save**.
4. Your live interactive map will be available at:
   `https://pinar-eldemir.github.io/professor-careers-switzerland/`

## Privacy & Data Management
In accordance with Swiss data protection regulations and the SNSF Data Management Plan (Appendix E of the dissertation), this public webpage contains **anonymized trajectories only**:
* Professors are identified by randomized codes (`P001`–`P485`).
* Faculties, position titles, and institution names outside the four hiring universities are removed and replaced by sector/degree types and city or country locations.
* The underlying coded CV dataset is not published openly.

## License
Code, codebook, and anonymized visualization are shared under **CC BY 4.0**.
