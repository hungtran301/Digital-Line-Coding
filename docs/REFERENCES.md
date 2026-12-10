# References and verification sources

The topic screenshot establishes project scope. The technical conventions in ALGORITHMS are explicit design choices; some textbooks reverse NRZ/Manchester polarity or use other 2B1Q mappings. Cite chosen convention in README, not as universal. Verify course-specific expectations if supplied.

## 8B6T (mandatory external data gate)
- IEEE Std 802.3-2012, clause 23 / annex 23A, 100BASE-T4 8B6T code tables 23A–1a/1b. Publicly indexed copy: https://www.my-wire.de/schnittstellenbeschreibung/ethernet.pdf (look for exact table title, not arbitrary PDF page numbers). Prefer authoritative IEEE access, if available. Older IEEE 802.3-2005 Section Two: https://d2cpnw0u24fjm4.cloudfront.net/wp-content/uploads/802.3-2005_section2.pdf
- Secondary check: *Local Area High Speed Networks*, Appendix, Table B.2, 100BASE-T4 8B/6T Data Byte Translation: https://www.oreilly.com/library/view/local-area-high/1578701139/1578701139_app02lev1sec2.html (preview only; do not assume full access). Another secondary source for polarity handling: https://flylib.com/books/en/2.92.1.53/1/ .
- Before implementing, retrieve actual full table and disparity rule from an accessible reliable source. Inspect table pages visually, especially signs and byte order. Use only necessary factual numeric mapping, respect source licensing; do not bundle full standard pages. Store CSV with header `byte_hex,s0,s1,s2,s3,s4,s5`, byte keys 00–FF, values -1/0/+1; source edition, clause/table, location/date, transcription method and independent check in provenance.md. Independently compare all entries to source (another checked transcription or second complete trusted source); hash the verified CSV for change detection (hash alone does not prove accuracy). Tests also use hand-derived vectors and structure/disparity checks. No access -> BLOCKED, not invented.

## Scientific computation
- NumPy FFT docs: https://numpy.org/doc/stable/reference/routines.fft.html ; rfft: https://numpy.org/doc/stable/reference/generated/numpy.fft.rfft.html ; rfftfreq: https://numpy.org/doc/stable/reference/generated/numpy.fft.rfftfreq.html .
- SciPy periodogram reference: https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html — use as an independent definition and optional test oracle; core implementation remains NumPy. Note default detrend differs from our explicit DC-preserving implementation.
- SciPy signal tutorial: https://docs.scipy.org/doc/scipy/tutorial/signal.html — spectral units and Parseval context.
- Baseline and clock models: explicitly defined educational discrete-time RC model and open-loop sampling experiment in ALGORITHMS; not claiming to simulate all receiver circuitry or a PLL. Derive verification analytically.

## UI and testing
- Matplotlib: https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.stairs.html
- Streamlit AppTest: https://docs.streamlit.io/develop/concepts/app-testing and https://docs.streamlit.io/develop/api-reference/app-testing
- pytest: https://docs.pytest.org/en/stable/ ; Ruff: https://docs.astral.sh/ruff/ .

Source review in planning stage: located indexed IEEE table references, checked secondary sample entries (00, 40) and periodogram / AppTest documentation. Full IEEE codebook and complete independent verification remain P2 work. Do not claim the table has already been acquired. Pin actual package versions only after environment resolution/testing.
