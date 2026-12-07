# Data issues log

Logged, not fixed (per handoff guardrails).

- **Cliopatria SeshatIDs not in Seshat Polaris-2026 or the API:** 139 of 581 IDs used in Cliopatria are not Polaris polities. Some look like naming drift, e.g. Cliopatria `sv_kalmar_union` vs API `dk_kalmar_union`. Full list: `tier == id_not_in_polaris` in `data/interim/cliopatria_seshat_join.csv`.
- **Cliopatria composite rows typed POLITY:** names in parentheses (e.g. "(Kingdom of France)", "(Holy Roman Empire)") are `Type = POLITY` but overlap their `Components`. Excluded from counts.
- **Cliopatria multi-ID rows:** some rows carry two SeshatIDs (`ir_elam_6;iq_babylonia_2`), mostly RELATIONs or transition periods. The join takes the first ID that is in Polaris and whose dates contain the frame year.
- **Equinox licence conflict:** README CC BY-NC-SA, LICENSE file CC0, Zenodo CC BY. Treated as CC BY-NC-SA.
- **HYDE licence wording:** Yoda landing page CC BY 4.0, readme inside the release CC BY 3.0.
- **Equinox uses 8 CCs, Turchin 2018 uses 9** (writing and texts merged into `Info`). See coverage.md.
