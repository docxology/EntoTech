## 5.6 Bio-Inspired Capabilities: Morphology, Geometry, and Physical Bounds

**Bottom line:** the bio-inspired block is a **capability-transfer layer** — morphology
and biophysics inform engineering — and every transfer is carried with the bound that
constrains it and the cheap test that would falsify it. The register does not claim a
market.

Six capabilities joined the tree in this block: 3D morphology & specimen
characterization (the measurement substrate everything else depends on), bio-inspired
cellular structures, passive-ventilation architecture, structural-color/photonic
surfaces, silk/chitin nanomechanics, and developmental morphogenesis modeling. They
are grouped as **Bio-inspired** in the layer table because they share an epistemic
status rather than a product line: each converts an observed biological geometry or
biophysical mechanism into an engineering capability, and each is research-stage.

The register holds six morphology-to-capability principles: **wasp comb geometry**
(cellular architecture), **termite-mound ventilation** (porous architecture),
**butterfly wing pigment patterning** (developmental patterning), **silk beta-sheet
nanoconfinement** (nanomechanics), **Drosophila tissue morphogenesis** (tissue
mechanics), and **tracheal oxygen scaling** (respiratory scaling). Each principle
names the organisms, the linked Tech-Tree capabilities and sectors, the formal bounds
that constrain the transfer, the evidence keys behind it, and the minimum linked TRL
of the capabilities it feeds. No revenue, TAM, adoption share, or price is attached:
the layer's job is to make a transfer hypothesis testable on the same axes as the
rest of the corpus, not to size it as a business. Structural-color surfaces appear in
the layer table but not as a separate principle row: the cited *Papilio* work is
pigment patterning, not a photonic mechanism, so the structural-color capability
stays a frontier node with its own correction in [§10.7](10_frontier_technologies_01_synthetic_morphology.md).

The table rows are principles, the capabilities and sectors they link, the formal
bounds that apply, the evidence keys, and the minimum linked TRL — so a reader can
see both what would support the transfer and how immature the receiving capability
still is.

{{table:biomimetics}}

{{figure:biomimetic_transfer}}

### 5.7 What the Formal Bounds Prove — and What They Do Not

`PhysicalBounds.lean` proves **dimensionless scaling identities**: area scales as
L², volume as L³, load capacity at constant stress as L², and bending stiffness
(second moment of area) as L^4. These are algebraic geometry and beam theory. They
state how a quantity must scale under geometric similarity; they do not state that an
organism, a comb, or a printed panel was ever measured, and they carry no empirical
coefficient.

The same care applies to the rest of the formal layer:

- **Thompson's 3.5 vs 3.** The flight-power heuristic posits demand scaling as
  L^3.5 against muscle supply as L³. The Lean theorem proves only the **1/2 residual**
  over the mass exponent, and a companion theorem that the residual is positive — not
  the empirical 3.5 itself.
- **The 120° arithmetic.** A regular hexagon's interior angle is exactly 120°, and
  three equal-tension films meet at exactly 120° (Plateau's equilibrium condition).
  The shared number explains why ideal comb cells and soap-film junctions look alike;
  it does not prove that a real comb is ideal.
- **Rhombic closure — the half-angle, not the interior angle.** The rhombic-cell
  theorem proves cos(theta) = 1/sqrt(3) for the **half-angle** theta (theta ~ 54.7°), hence
  cos^2(theta) = 1/3. The rhombus **obtuse interior angle** is 2theta, with
  cos(2theta) = 2cos^2(theta) − 1 = −1/3 (~ 109.47°); the **acute interior angle** is pi − 2theta,
  with cos = +1/3 (~ 70.53°). The half-angle cosine is not the interior-angle cosine,
  and the register keeps them distinct.

Everything empirical stays in provenance-tagged YAML, not in Lean: the flight
exponent 3.5, the insect Q10 mode ~2.5, the tracheal exponents 1.29 / 1.02 / 0.77,
and the metabolic exponents 0.66 / 0.86 are `ESTIMATE` fits or heuristics. Their
attached theorems prove only a geometric law, a monotonicity, or a positive residual
— never the measured magnitude.

{{figure:physical_scaling_bounds}}

### 5.8 Diligence Gates and Cheap Tests

- **Wasp comb geometry.** Gate: do not attribute 5–7 disclinations to Smith 2021, and
  do not equate the half-angle cosine with the rhombus interior angle. Cheap test:
  3D-scan a comb sample, 3D-print a flat hex-core comparator, and compare wall
  material per cell at equal stiffness.
- **Termite-mound ventilation.** Gate: the measured mechanism is reversing convection,
  not a steady thermosiphon; passive-HVAC transfer is inspiration from mound physics,
  not measured building performance. Cheap test: bench-test a fluted chimney against
  a sealed control over a diurnal cycle, measuring CO₂ flush and fan energy.
- **Butterfly wing pigment patterning.** Gate: the model is isotropic, and
  *P. dardanus* patterns are pigment-based, not structural color. Cheap test: rerun
  the published model on a scanned wing domain and compare predicted pattern
  landmarks against museum phenotype landmarks.
- **Silk beta-sheet nanoconfinement.** Gate: at most 3–4 hydrogen bonds break
  concurrently; flaw tolerance and blunting come from related protein-network work;
  this corpus supports no chitin nanomechanics claim. Cheap test: compare measured
  silk strength and toughness against a confined beta-sheet model at 2–5 nm crystal
  thickness.
- **Drosophila tissue morphogenesis.** Gate: He 2014 covers ventral-furrow
  lengthening, not completed invagination; "bi-vertex-glass-jamming" is a model
  identifier, not a paper or theorem. Cheap test: perturb myosin anisotropy in a
  vertex/active-gel model and compare the predicted flow field against explant
  tracking.
- **Tracheal oxygen scaling.** Gate: the fit covers four beetle species — do not state
  a universal oxygen limit or turn it into a market claim. Cheap test: measure oxygen
  delivery against rearing density and find where growth or survival departs from
  the baseline.

### 5.9 Citation Corrections Carried Into the Corpus

The morphology pass corrected several attribution errors that had propagated into
draft prose; the corpus carries the corrected forms:

- **Karsai & Pénzes 1993** — DOI is `10.1006/jtbi.1993.1070`, not `…1072`.
- **Ocko et al. 2017** — *J. Exp. Biol.* 220:3260–3269, not PNAS.
- **King et al. 2015** — studied *Odontotermes obesus*, not *Macrotermes
  michaelseni*.
- **Smith et al. 2021** — reports 5–7-sided non-hexagonal cells, not
  "disclinations"; the 5–7 disclination source is **Krishna et al. 2022**.
- **Theraulaz & Bonabeau 1995** — a generic distributed-building model, not a
  wasp-specific measurement.
- **MorphoLib/Delphi verdicts** — "faithful" / "verified" are LLM-rubric bands, not
  independent validation of a source or a mechanism.
