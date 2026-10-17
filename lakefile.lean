import Lake
open Lake DSL

package entotech_formal where
  leanOptions := #[
    ⟨`autoImplicit, false⟩
  ]

@[default_target]
lean_lib EntoTechFormal where
  roots := #[`EntoTechFormal]
