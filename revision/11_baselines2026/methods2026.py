"""Single list of the methods of item 11 (revision of 18 Dec 2026, expert's item-11 revision).
Imported by the runner, the analysis and the figure, so that the three cannot diverge."""
REF = "Trust-Safe-CST-RB+TH"                                   # proposed method
NEW2026 = ["HMMShard+TH", "HMMShard-high+TH", "GNN-OSS+TH"]    # adapted 2026 methods (two readings of HMMShard)
REFERENCE = ["NCSA-NP-a+TH", "SDE+TH", "Trust-based"]          # reference competitors
COMPETITORS = NEW2026 + REFERENCE                              # the 6 comparisons of each Holm family
NORMALISER = "Random"                                          # same setting and seed; outside the Holm family
ACTIVE = [NORMALISER, REF] + COMPETITORS                       # 8 methods (+ Random) in the active analysis
EXCLUDED = ["FT-DPP+TH", "FT-DPP-half+TH"]                     # excluded after freezing (kernel not PSD); archived only
MAIN_TEXT = ["HMMShard+TH", "GNN-OSS+TH"]                      # shown in the paper body; HMMShard-high+TH in the appendix
LABEL = {REF: "RB", "HMMShard+TH": "HMMShard", "HMMShard-high+TH": "HMMShard-high", "GNN-OSS+TH": "GNN-OSS",
         "NCSA-NP-a+TH": "NCSA-NP-a", "SDE+TH": "SDE", "Trust-based": "Trust-based", "Random": "Random",
         "FT-DPP+TH": "FT-DPP", "FT-DPP-half+TH": "FT-DPP-half"}
