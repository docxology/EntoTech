/-
Copyright (c) 2026 Daniel Ari Friedman. All rights reserved.
Released under MIT license as described in the file LICENSE.
Authors: Daniel Ari Friedman
-/

/-!
# EntoTech Formal Core

Small Lean formalization of structural contracts used by the EntoTech corpus.

The file deliberately formalizes shape and ordering invariants, not domain numeric
assumptions. Market values, confidence levels, thresholds, and model factors remain
configuration data in `data/*.yaml`; Lean records the generic rules those values must
satisfy once loaded.

## Main results

- `Metric.withValue_preserves_provenance`: changing a metric value keeps provenance.
- `MarketFunnel.som_le_tam`: TAM/SAM/SOM ordering is transitive.
- `FactorBand.low_le_high`: low/mid/high bands are ordered end to end.
- `ScenarioBand.bear_le_bull`: ordered bear/base/bull endpoints remain ordered.
- `OverlapDeduction.net_nonnegative`: a bounded overlap deduction cannot produce a
  negative net value.
- `PortfolioWeights.weight_conservation`: an allocation preserves its declared total.
- `SectorDepthRow.complete_iff_no_missing_lanes`: complete rows have no missing lanes.
-/

namespace EntoTechFormal

universe u v

/-- Provenance tags used throughout EntoTech. -/
inductive ProvenanceTag where
  | fact
  | estimate
  | model
  deriving DecidableEq, Repr

/-- Source metadata required before a metric can enter the corpus. -/
structure Provenance where
  source : String
  confidence : String
  tag : ProvenanceTag
  source_nonempty : source ≠ ""
  confidence_nonempty : confidence ≠ ""
  deriving Repr

/-- A value paired with provenance. The value type is generic by design. -/
structure Metric (α : Type u) where
  value : α
  provenance : Provenance
  deriving Repr

namespace Metric

/-- Replace a metric value while retaining the same provenance record. -/
def withValue (α : Type u) (metric : Metric α) (β : Type v) (value : β) : Metric β :=
  { value := value, provenance := metric.provenance }

/-- Replacing a metric value cannot silently drop or rewrite provenance. -/
theorem withValue_preserves_provenance (α : Type u) (metric : Metric α) (β : Type v) (value : β) :
    (metric.withValue α β value).provenance = metric.provenance := by
  rfl

/-- Replacing a metric value preserves the fail-closed source non-emptiness proof. -/
theorem withValue_source_nonempty (α : Type u) (metric : Metric α) (β : Type v) (value : β) :
    (metric.withValue α β value).provenance.source ≠ "" := by
  exact metric.provenance.source_nonempty

end Metric

/-- TAM/SAM/SOM funnel with ordering proofs carried as data. -/
structure MarketFunnel where
  tam : Nat
  sam : Nat
  som : Nat
  sam_le_tam : sam ≤ tam
  som_le_sam : som ≤ sam
  deriving Repr

namespace MarketFunnel

/-- SOM is bounded by TAM because SOM ≤ SAM and SAM ≤ TAM. -/
theorem som_le_tam (funnel : MarketFunnel) : funnel.som ≤ funnel.tam := by
  exact Nat.le_trans funnel.som_le_sam funnel.sam_le_tam

end MarketFunnel

/-- Ordered low/mid/high uncertainty band for one Fermi factor. -/
structure FactorBand where
  low : Nat
  mid : Nat
  high : Nat
  low_le_mid : low ≤ mid
  mid_le_high : mid ≤ high
  deriving Repr

namespace FactorBand

/-- Low is bounded by high because low ≤ mid and mid ≤ high. -/
theorem low_le_high (band : FactorBand) : band.low ≤ band.high := by
  exact Nat.le_trans band.low_le_mid band.mid_le_high

end FactorBand

/-- Ordered bear/base/bull scenario endpoints. -/
structure ScenarioBand where
  bear : Nat
  base : Nat
  bull : Nat
  bear_le_base : bear ≤ base
  base_le_bull : base ≤ bull
  deriving Repr

namespace ScenarioBand

/-- The bear endpoint is bounded by the bull endpoint. -/
theorem bear_le_bull (band : ScenarioBand) : band.bear ≤ band.bull := by
  exact Nat.le_trans band.bear_le_base band.base_le_bull

end ScenarioBand

/-- A non-negative overlap deduction bounded by the gross value. -/
structure OverlapDeduction where
  gross : Nat
  deduction : Nat
  deduction_le_gross : deduction ≤ gross
  deriving Repr

namespace OverlapDeduction

/-- Net value after a bounded deduction is non-negative. -/
def net (row : OverlapDeduction) : Nat := row.gross - row.deduction

theorem net_nonnegative (row : OverlapDeduction) : 0 ≤ row.net := by
  exact Nat.zero_le row.net

/-- A bounded deduction cannot increase the net above gross. -/
theorem net_le_gross (row : OverlapDeduction) : row.net ≤ row.gross := by
  unfold net
  exact Nat.sub_le row.gross row.deduction

end OverlapDeduction

/-- Portfolio weights with an explicit conservation equation. -/
structure PortfolioWeights where
  weights : List Nat
  total : Nat
  weights_sum_eq_total : weights.sum = total
  deriving Repr

namespace PortfolioWeights

/-- The declared allocation total equals the sum of all component weights. -/
theorem weight_conservation (portfolio : PortfolioWeights) :
    portfolio.weights.sum = portfolio.total := by
  exact portfolio.weights_sum_eq_total

end PortfolioWeights

/-- Local sector-depth audit row as a count of lanes passed out of lanes total. -/
structure SectorDepthRow where
  lanesPassed : Nat
  lanesTotal : Nat
  lanes_passed_le_total : lanesPassed ≤ lanesTotal
  deriving Repr

namespace SectorDepthRow

/-- Missing lane count, intentionally generic and independent of domain thresholds. -/
def missingLanes (row : SectorDepthRow) : Nat :=
  row.lanesTotal - row.lanesPassed

/-- A row is complete exactly when no lanes are missing. -/
def Complete (row : SectorDepthRow) : Prop :=
  row.lanesPassed = row.lanesTotal

/-- Complete sector-depth rows have no missing lanes. -/
theorem missing_lanes_eq_zero_of_complete (row : SectorDepthRow) (h : row.Complete) :
    row.missingLanes = 0 := by
  unfold missingLanes Complete at *
  rw [h]
  exact Nat.sub_self row.lanesTotal

/-- A row with no missing lanes is complete. -/
theorem complete_of_missing_lanes_eq_zero (row : SectorDepthRow) (h : row.missingLanes = 0) :
    row.Complete := by
  unfold missingLanes Complete at *
  have h1 : row.lanesTotal ≤ row.lanesPassed := Nat.sub_eq_zero_iff_le.mp h
  exact Nat.le_antisymm row.lanes_passed_le_total h1

/-- Completeness is equivalent to having no missing lanes. -/
theorem complete_iff_no_missing_lanes (row : SectorDepthRow) :
    row.Complete ↔ row.missingLanes = 0 := by
  constructor
  · exact row.missing_lanes_eq_zero_of_complete
  · exact row.complete_of_missing_lanes_eq_zero

end SectorDepthRow

end EntoTechFormal
