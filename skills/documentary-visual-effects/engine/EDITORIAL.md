# Editorial motion: narrative purpose, not an effect quota

The 67 executable presets include 15 editorial additions; 17 dated transition presets were removed. Select by purpose, not by random variety. These are original proposed techniques inspired by editorial documentary principles, not a claim that Vox uses every preset. Source: [Vox video art director Joey Sendaydiego interview](https://www.storybench.org/how-vox-uses-animation-to-make-complicated-topics-digestible-for-everyone/) (April 2024): design the visual motif around the topic; a paper clock transformed into a pie chart for an education story. No borrowed footage or templates.

## Decision table
| Beat | Mechanic / recipe | Why | Guardrail |
|---|---|---|---|
| Dry contradiction | deadpan-punch, smash-cut-irony, awkward-hold | the audience notices the discrepancy without being told | use contextualized material, never edit a reaction deceptively |
| Uneasy discovery | delayed-reveal, freeze-detail, evidence-loupe | first narrow attention, then unveil verified context | no faked details, no misleading zoom crop |
| Defeat / discomfort | negative-space-expand or isolation-push | isolation grows without a loud animation | on reconstruction/illustration; use authentic footage respectfully |
| Quiet confidence | slow-push, focus transfer via rack-focus | shift attention rather than over-animate | follow the narration, preserve readability |
| Historical comparison | registered-overlay, split-compare | same location or scale exposes change | align features first and date both versions; overlay is analysis, NOT a scene transition |
| Investigation | ink-highlight, evidence-card-stack, evidence-loupe | reveal relevant evidence and organize it | factual document text preserved; no fake stamps or fake headlines |
| Tactile metaphor | stepped-paper / parallax-track | handcrafted character and texture | animate separate designed layers; smooth camera, stepped subject, not choppy whole image |
| Turning point | impact-settle or clean hard-cut | punctuate the turning point once | avoid repetitive jolts and needless moving shadows |

## Semantic editorial recipes (not one-click filters)
These techniques depend on shot selection or authored, factual assets. Do not claim they are automatic effects. Use the included mechanics and real material; never stage a fake interview reaction.

1. **Visual callback**: bookmark a memorable earlier shot, with its framing and narrative meaning. Return to exactly that image or a genuinely corresponding later shot at the payoff. Use hard-cut or match-geometry. Earlier and later context must be established.
2. **Object-to-diagram**: align a real object with an accurately designed diagram of the same thing at identical focal position. Hard match-cut on shape. Then animate the explanatory parts separately, preserving scale and labels.
3. **Physical metaphor**: build original paper objects/scenes representing a metaphor, such as a trophy sliding away. Animate cutouts with stepped-paper or parallax-track. Explicitly illustrative, never passed off as real events.
4. **Graph reversal**: build an accurate chart with known units, baseline, dates. Animate actual values in sequence and pause at the reversal. Do not invent a data trend for drama; chart animation requires authored data, not a generic image filter.
5. **Photo-to-world**: place a genuinely sourced photo inside a map or timeline composition. Zoom from card detail to context via context-reveal or layered parallax-pullback. Never imply the wrong location or physical continuity.
6. **Causal domino**: construct separate diagram nodes representing verified steps; reveal one by one using evidence-card-stack, then link them with authored arrows. Sequence must not imply unproven causation.
7. **Clutter-to-clarity**: progressively add genuinely relevant evidence cards; hard cut to a clean context-preserving summary. Avoid burying data behind decoration.
8. **Cutout double take**: use only original illustrated characters. Prepare two authored poses (actual alpha cutouts or full scene frames), hold the first, cut to second and then deadpan-punch. No AI-generated real-person reaction.
9. **Time suspension**: freeze-detail followed by a slow-push on the frozen asset and restore the cut at the actual source position. Label replay if needed.
10. **Subtle recoil**: impact-settle already handles this; use one decaying motion at a marked story beat. Do not duplicate presets with new names.
11. **Focus handoff / newspaper assembly**: rack-focus or evidence-card-stack respectively; use genuinely selected depth planes or individually supplied source clippings.

## Use on actual footage
- Keep full source, source date, license and time range. Source footage remains untouched; the renderer exports silent segments.
- Paired effects need both `--from` and `--to`. For an intentional hard cut, set the outgoing/incoming windows in your editing timeline; this engine cuts at the midpoint, and doesn't understand satire or match alignment.
- Negative-space-expand, background-fallaway, stepped-paper and evidence-card-stack need aligned full-frame layers (opaque backing, separate transparent foregrounds). The effect does not generate missing background or detect a person.
- Ink-highlight and redaction-peel accept `--region X Y W H` (normalized 0..1 rectangle), e.g. `--region .23 .48 .49 .06`. Only apply editorial redaction on clearly labeled illustration. If real evidence is redacted, keep it redacted.
- Evidence-loupe and selective-color accept `--anchor X Y` normalized coordinates. Inspect the crop; source zoom cannot recover unseen detail.
- Freeze/awkward holds pause sampling and resume at normal speed; deliberately shorten the remaining source coverage rather than rushing to catch up.
- Exclusion is retained solely because requested as a specific stylistic blend; not a default transition. Light-leak-cut is a hard cut with one brief optical flare; ordinary wipes, iris, generic dissolves, film strip and generic cross-zoom are removed.
- Do not run emotional effects on every shot. Give unembellished genuine footage room to breathe; avoid whimsical humor in stories about serious harm.
