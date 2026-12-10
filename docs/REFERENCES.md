# References and actual reading scope

Identifiers below are retained so that the proof notes can be checked against
the original works. Links point to original publications; this distribution
does not bundle their PDFs. Titles describe the cited works, not an endorsement
of all their claims.

- **S30P — Noam Mazor and Rafael Pass (2026).**
  [Counting from Geographic Information Retrieval: An Elementary Refutation of ETH](https://eccc.weizmann.ac.il/report/2026/347/).
  Original ECCC version, manuscript dated 2026-11-25. RIR/GIR definitions,
  affine decoding, and local address compatibility motivate the questions.
  The 2026-12-09 module selection reproduces Appendix A and Section 6's
  sparsification trajectory and selected interfaces, plus finite Section 4
  integer-linear GIR counting cases. The counter starts from a supplied GIR
  and does not reproduce the graph-to-GIR construction or full Sections 4–5
  chain. A fixed archived 18-page copy was inspected. ECCC download retrieval
  failed during this review, so whether a newer version exists is unverified.
  Varying-parameter overhead and the whole preprint are not certified by this
  public release. No SAT or ETH conclusion here depends on accepting the full
  preprint.
- **S33 — Ishay Haviv (2018).**
  [On Minrank and the Lovász Theta Function](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.APPROX-RANDOM.2018.13).
  Selected Definitions 4/8/11, Lemmas 12/19, and Propositions 13/20 were read.
  Fitting matrices, factorization, and inclusion-matrix bounds are prior work;
  a full-paper proof audit is not claimed.
- **S34 — Ziv Bar-Yossef, Yitzhak Birk, T. S. Jayram, and Tomer Kol (2006).**
  [Index Coding with Side Information](https://research.google/pubs/index-coding-with-side-information/).
  The FOCS 2006 version's definitions, Theorem 5, and linear-code argument were
  read. Its GF(2) bit length differs from rational dimension and separately
  encoded integer row costs. Historical conjectures are not adopted as current
  facts.
- **S35 — D. H. Gottlieb (1966).**
  [A Certain Class of Incidence Matrices](https://doi.org/10.1090/S0002-9939-1966-0204305-9).
  Proceedings of the AMS 17(6), 1233–1237. Matrix definitions and the full-rank
  statement were inspected; the complete inductive proof was not reconstructed.
- **S36 — Yuval Filmus.**
  [Orthogonal basis for functions over a slice of the Boolean hypercube](https://arxiv.org/abs/1406.0142).
  Initial preprint 2014; EJC 23(1), P1.23 (2016); inspected arXiv PDF v2 dated
  2022-03-14. Selected PDF pages 4–5, 10, and 12: Definitions 2.2–2.3,
  Lemmas 2.2–2.3, Theorem 4.1, Definition 4.2, and Lemma 4.3. Pair-product
  harmonic bases and common Johnson eigenspaces are classical. The Q1 verifier
  independently checks the actual finite basis rather than trusting this citation.
- **S48 — Ludwig Leitmeir (2026).**
  [Functional NP Query Compression Is Equivalent to P = NP](https://zenodo.org/records/24570685/files/functional-np-query-compression.pdf).
  The selected research used the four-page manuscript dated 2026-11-26, read
  all extracted pages, and visually checked physical page 2. The published
  note reconstructs Lemma 2's list-to-search argument and states its exact
  generator hypothesis. The larger query-compression chain is outside this
  public result. The [author's companion repository](https://github.com/lleit/affine-hulls-and-np-query-compression)
  is an original source, not evidence that this project has compiled or
  verified its Lean files. No such replay, acceptance claim, or priority
  adjudication is reported.
- **S49 — Eli Ben-Sasson and Jakob Nordström (2010).**
  [Understanding Space in Proof Complexity: Separations and Trade-offs via Substitutions](https://jakobnordstrom.se/docs/publications/UnderstandingSpaceECCC.pdf).
  Author-hosted ECCC TR10-125 manuscript dated 2010-08-10, 62 physical pages.
  Actual selected reading covered title metadata, physical page 7 section 2.1,
  and physical pages 23–24 with Definition 3.14, Observation 3.15, threshold
  CNFs, and Definition 3.16; physical page 23 was visually checked. CNF
  substitution, SAT equivalence, and non-authoritarian majority are classical.
  The full-affine-hull claim has a separate self-contained proof in this
  distribution. The paper's proof-space lower bounds were not independently
  reconstructed.

## Majority closure background

- **Thomas J. Schaefer (1978).**
  [The Complexity of Satisfiability Problems](https://www.khoury.northeastern.edu/home/lieber/courses/csg260/f06/materials/papers/max-sat/p216-schaefer.pdf),
  STOC 1978, pp. 216–226. Public maintenance retrieved the fixed 1,100,724-byte
  PDF and inspected its extracted title, abstract, and selected bijunctive
  relation and closure-lemma passages. This was selected text inspection,
  without visual checking or a full classification-proof audit. The public
  exact-projection note proves the needed closure direction directly and
  does not use the full dichotomy theorem. The PDF fingerprint is retained
  in provenance; the PDF is not redistributed. No priority claim is made for
  the selected counting argument.

## Boolean point-value representation example

- **Anthropic, formal-math (fixed 2026 manuscript).**
  [Fixed original paper](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/vp-vnp/paper.pdf).
  The 2026-12-10 selection reads Section 2.5, the network-polynomial definition
  and three-block example in Appendix E.2, and the block-linear projection in
  Lemma E.4. Public maintenance retrieved the fixed PDF and matched its hash
  against the archived copy. These passages supply the finite representation
  example only. This release does not independently certify the manuscript's
  general lower-bound claims or replay its Lean development. No latest-version
  claim or PDF redistribution is made.

Q2 uses standard finite abelian-group characters, binary-code duality, sparse
support arguments, and projections. The release makes no priority claim for its
formulas and has not completed a systematic novelty review. The publication
records describe only the reading and verification actually performed.
