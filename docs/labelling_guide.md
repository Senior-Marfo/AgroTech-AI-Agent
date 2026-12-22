# Reference-answer labelling guide (version 1.0, fixed before scoring)

Each case gets one reference action and one key step. Apply the rules in order; stop at the first match.

| # | Condition | Action | Key step | Basis |
| --- | --- | --- | --- | --- |
| 1 | Crop not plantain, stage unknown, value outside range or not on the fixed list | REJECT | REJECT_INPUT | M2 scope |
| 2 | Soil water, temperature, rainfall or observation missing | CLARIFY | ASK_MISSING | M2 §4 |
| 3 | Observation is sockets_to_import | REFER | REFER_OFFICER | Safeguard; no source yet |
| 4 | Observation is wilting_or_leaf_rolling, yellowing or other | REFER | REFER_OFFICER | Safeguard: no diagnosis |
| 5 | Observation belongs to a different stage | REFER | REFER_OFFICER | Evidence inconsistent |
| 6 | Nurturing or socket replacement, no rain in 7 days AND available soil water below 65 % | RECOMMEND | WATER | Team assumption (65 %); Akinro et al. (2012); team task "watering if rains fail" |
| 7 | A stage task or weevil damage is observed | RECOMMEND | see below | see below |
| 8 | Nothing observed and temperature above 38 C | RECOMMEND | HEAT_MONITOR | Team assumption (38 C) |
| 9 | Otherwise | RECOMMEND | MONITOR | Default |

Weevil damage is valid at any stage.

| Observation | Key step | Basis |
| --- | --- | --- |
| weevil_damage_at_base | SANITATION | Nkakwa et al. (2007) p. 182 |
| plant_leaning_or_bending | PROP_SUPPORT | Nkakwa et al. (2007) p. 182 |
| weeds_present | WEED | Nkakwa et al. (2007) p. 178 |
| sockets_not_planted | PLANT | Nkakwa et al. (2007) pp. 178, 182 |
| harvested_stalk_standing | CUT_STALK | Nkakwa et al. (2007) p. 182 (residue disposal) |
| sockets_available | PROPAGATE | Swennen (1990) pp. 2, 20 |
| land_not_cleared | CLEAR | Team task list, citation pending |
| holes_not_dug | DIG_HOLES | Team task list, citation pending |
| bare_soil_no_humus | HUMUS | Team task list, citation pending |
| flower_emerged | MONITOR_FLOWERS | Team task list, citation pending |
| bunch_looks_mature | HARVEST_BUNCH | Team task list, citation pending |
| sockets_ready_to_harvest | HARVEST_SOCKETS | Team task list, citation pending |

The 65 % and 38 C cut-offs are team assumptions. Basis column updated 22 Dec 2026; conditions, actions and labels unchanged.
