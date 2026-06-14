import Lake
open Lake DSL

package entotech_formal where
  leanOptions := #[
    ⟨`autoImplicit, false⟩
  ]

lean_lib EntoTechFormal where
  roots := #[`EntoTechFormal]
