# Phase 0.5: MITNEA Calibration — Stream A1

**Date:** 2026-04-30
**Source:** Mark type extraction across 10 reference apps

## Principle

MITNEA (Minimum Information-Theoretically Necessary Annotation) defines the boundary
between what can be inferred from code structure alone and what requires external knowledge.

For each mark type, we document:
- **Inferred from structure:** The visual form was determined from the Hoon type definition alone
- **Requires domain knowledge:** The visual form required knowing what the type *means* (e.g., chess = board game)
- **Requires annotation:** The visual form cannot be determined without programmer input

## Type Classifications with MITNEA Notes

| Mark | Structure | Form | Conf | Inference Source |
|------|-----------|------|------|------------------|
| Board/action | tagged_union | buttons | 0.80 | structure |
| Board/board/action | tagged_union | buttons | 0.80 | structure |
| Board/board/update | tagged_union | card | 0.50 | name_pattern |
| Board/docket-0 | cell | form | 0.70 | structure |
| albums/albums/action | tagged_union | buttons | 0.80 | structure |
| albums/albums/update | tagged_union | card | 0.50 | name_pattern |
| albums/docket-0 | cell | form | 0.70 | structure |
| astrolabe/astrolabe/point | cell | form | 0.70 | structure |
| blog/blog/action | tagged_union | buttons | 0.80 | structure |
| blog/docket-0 | cell | form | 0.70 | structure |
| chess/chess/agent-action | tagged_union | buttons | 0.80 | structure |
| chess/chess/moves | cell | form | 0.70 | structure |
| chess/chess/rng | tagged_union | card | 0.50 | name_pattern |
| chess/chess/update | tagged_union | card | 0.50 | name_pattern |
| chess/chess/user-action | tagged_union | buttons | 0.80 | structure |
| hits/docket-0 | cell | form | 0.70 | structure |
| hits/ui-update | unknown | card | 0.20 | default |
| hits/update-docket | name_fallback | card | 0.40 | name_pattern |
| radio/greg/event | tagged_union | buttons | 0.80 | structure |
| radio/radio/action | tagged_union | buttons | 0.80 | structure |
| radio/radio/admin | tagged_union | card | 0.50 | name_pattern |
| suite/million/action | tagged_union | buttons | 0.80 | structure |
| suite/million/tile | unknown | card | 0.20 | default |
| suite/million/update | tagged_union | card | 0.50 | name_pattern |

## MITNEA Boundary Analysis

### Inferred from structure alone (no annotation needed):
- Tagged unions with action verbs → buttons (chess-user-action, blog-action, albums-action)
- Cells with named fields → form (chess-game with 13 fields)
- Maps with spatial keys → board (chess-board: map of [square, piece])
- Inline cells → form (rumor: [when=@da what=@t])

### Requires domain knowledge (would need annotation for generalization):
- Knowing that 'chess-board' maps to a spatial grid requires knowing what chess is
- The (map chess-square chess-piece) type → board inference depends on recognizing 'square' as spatial
- Action verb detection depends on English naming conventions

### Still requires annotation (structure alone insufficient):
- How to render specific field types (what does a game-id look like?)
- Placeholder text ("i heard the strangest thing..." for rumor input)
- Domain-specific visual elements (chess pieces, card layouts)

## Calibration Summary

Of the types analyzed:
- **15 types** inferred from structure alone (conf >= 0.7)
- **7 types** inferred from name patterns (0.4 <= conf < 0.7)
- **2 types** defaulted to card (conf < 0.4)

The structural inference covers the WHAT (form type) but not the HOW (specific rendering).
MITNEA annotation would be needed for: field-specific rendering, placeholder text, domain-specific elements.