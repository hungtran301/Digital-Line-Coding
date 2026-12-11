# 8B6T Codebook Provenance and Verification Record

## Packaged Data File
- **Relative path:** `src/linecoding/data/codebook_8b6t.csv`
- **Format:** UTF-8 CSV (LF line endings), header `byte_hex,s0,s1,s2,s3,s4,s5`, 256 rows (`00` through `FF`), ternary values in `{-1, 0, +1}`.
- **SHA-256 digest:** `1b757bb618cc345e167286cde3b07a10977b96ce1afeb6ed44c9ce32089992b7`
- **Verification date:** `2026-12-10`

## Authoritative and Independent Sources Consulted
1. **Primary Standard (Edition 2012):**
   - *IEEE Std 802.3-2012 (Revision of IEEE Std 802.3-2008), IEEE Standard for Ethernet, Section Two*, Clause 23 (*Physical Coding Sublayer (PCS), Physical Medium Attachment (PMA) sublayer and baseband medium, type 100BASE-T4*) and **Annex 23A (normative), "6T codewords" — Table 23A-1a and Table 23A-1b ("100BASE-T4 8B6T code table")**.
   - Publicly indexed copy inspected: `https://www.my-wire.de/schnittstellenbeschreibung/ethernet.pdf` (Annex 23A PDF page content objects `14880` and `14884`).
2. **Primary Standard Cross-Edition Check (Edition 2005):**
   - *IEEE Std 802.3-2005, Section Two*, Clause 23.2.1.2.1 (*DC balance encoding rules*, page 65) and **Annex 23A (normative), "6T codewords" — Table 23A-1a (page 587) and Table 23A-1b (page 588)**.
   - Publicly indexed copy inspected: `https://d2cpnw0u24fjm4.cloudfront.net/wp-content/uploads/802.3-2005_section2.pdf` (PDF content streams `73`, `595`, and `596`).
3. **Independent Secondary Literature Check:**
   - Gilbert Held, *Ethernet Networks: Design, Implementation, Operation, Management* (4th ed.), Chapter 6, **Table 6.3 ("8B6T Encoding")** and DC balance description, accessed via `https://flylib.com/books/en/2.92.1.53/1/`.

## Transcription and 3-Way Independent Verification Method
1. Extracted all 256 `(Data octet, 6T code group)` cells from `IEEE Std 802.3-2005` Annex 23A (pages 587–588) using a coordinate-exact PDF text-matrix interpreter (`Tm`/`Td`/`TD`/`Tj`/`TJ`) and visually audited all 64 four-column rows (`00`–`7F` in Table 23A-1a; `80`–`FF` in Table 23A-1b).
2. Independently extracted all 256 `(Data octet, 6T code group)` cells from `IEEE Std 802.3-2012` Annex 23A (`obj 14880` and `obj 14884`) and compared every octet `00`–`FF` symbol-by-symbol (`0` differences across all 256 entries / 1,536 ternary digits).
3. Independently parsed all 256 pairs from secondary textbook `Table 6.3. 8B6T Encoding` (`flylib.com`) and compared every octet `00`–`FF` against the IEEE table (`0` differences across all 256 entries).
4. Verified structural and algebraic invariants across all 256 canonical entries:
   - Exact weight distribution: `134` zero-weight (`sum == 0`) codewords and `122` unit-positive-weight (`sum == +1`) codewords (`0` negative-weight or `|sum| > 1` canonical entries).
   - `256` unique canonical 6-tuples and `0` cross-byte collisions across all `256 + 122 = 378` permitted transmitted codewords (canonical zero-weight, canonical `+1`-weight, and negated `-1`-weight forms).
   - Disjoint from non-data Clause 23.2.4.1 control codewords `zero_code` (`000000`), `eop1` (`++++++`), `eop4` (`------`), and `bad_code` (`---+++`).
5. No full copyrighted IEEE standard PDF pages are bundled in this repository; only the factual numeric lookup table required for encoding is stored in `codebook_8b6t.csv`.

## Normative Bit Order, Symbol Order, and Running Disparity Convention
- **Bit grouping (Annex 23A):** Input bitstream is partitioned into 8-bit octets MSB-first (*"The leftmost nibble of each data octet is the most significant"*); partial trailing octets in standalone line-code visualization are right-padded with `0` bits to an 8-bit boundary and disclosed via `pad_count`.
- **Symbol order (Annex 23A):** `s0, s1, s2, s3, s4, s5` are emitted in left-to-right order (*"The leftmost ternary symbol of each 6T Code group shown in Table 23A-1 ... shall be transmitted first"*), scaled by nominal voltage `A` (`-A, 0, +A`).
- **Running disparity / DC balance (Clause 23.2.1.2.1):** Cumulative weight `D` starts at `0` on each independent `encode` call:
  - If canonical group weight is `0`: emit `[s0..s5] * A`; `D` is unchanged.
  - If canonical group weight is `+1` and `D == 0`: emit `[s0..s5] * A`; update `D = 1`.
  - If canonical group weight is `+1` and `D == 1`: emit `[-s0..-s5] * A` (algebraically negated); update `D = 0`.
  - Consequently, group-boundary cumulative disparity `D` remains strictly within `{0, 1}`.
- **Scope note:** This implementation models single-stream 8B6T data-octet line coding and DC-balance polarity control; multi-pair round-robin lane distribution (`TX_D1`, `BI_D3`, `BI_D4`), `sosa`/`sosb` preamble framing, and `eop1`–`eop5` packet delimiters of a full 100BASE-T4 Ethernet PHY are outside project scope.
