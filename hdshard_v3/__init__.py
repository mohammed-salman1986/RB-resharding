"""Revision v3 (expert report of 17 Dec 2026): extensions around the frozen v2 simulator.

The v2 package `hdshard/` is NOT modified (its code SHA-256 stays af42b119...), so every v2 record and table
still reproduces. Everything new lives here and in `revision/`:
  sim3.py     cycle loop identical to hdshard.sim.run, plus per-cycle phase/diagnostic logging and
              environment switches (on-off start phase, spam stopping in the quiet phase)
  bounds.py   exact over-limit condition and the repair floor V_min (item 04)
  variants.py RB ablations and weight functions (item 03), migration cap
"""
