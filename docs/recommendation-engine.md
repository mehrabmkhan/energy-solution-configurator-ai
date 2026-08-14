# Recommendation Engine

The recommendation engine is deterministic. It does not allow the AI explanation layer to choose or replace products.

## Hard Filters

Products are blocked when they fail:

- phase compatibility
- wiring compatibility
- nominal voltage range
- service current limit
- CT secondary input compatibility
- required communication protocol support
- historical logging requirement
- power quality requirement
- local display requirement
- revenue-grade requirement

## Scoring

Compatible products are ranked using:

- product base score
- monitoring feature match
- Ethernet and remote dashboard fit
- API/protocol fit
- historical retention fit
- mounting fit
- application type fit
- branch monitoring fit for multi-circuit projects

The score is capped at 100.

## CT Sizing

CT selection chooses the next standard primary rating at or above 115% of the greater of service current and requested CT primary. Quantity is based on phase count and branch-circuit count where applicable.
