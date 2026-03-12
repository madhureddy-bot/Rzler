# Crotch Measurement Implementation Notes

## Overview

The `full_crotch_vertical` measurement computes the path distance from the front waistband,
through the pubic bone and crotch, to the back waistband. Unlike simple two-point
measurements, it follows a multi-segment path to accurately capture the full crotch length
used in garment construction.

## Definition

The measurement traverses four SMPL landmarks in order:

1. **FRONT_WAISTBAND** – belly-button level, front surface
2. **PUBIC_BONE** – lower front torso
3. **CROTCH** – lowest point between the legs
4. **BACK_WAISTBAND** – belly-button level, back surface

## Calculation

Because this measurement uses more than two landmarks, `measure_length` sums the
Euclidean distance of each consecutive segment:

```
total = dist(FRONT_WAISTBAND, PUBIC_BONE)
      + dist(PUBIC_BONE, CROTCH)
      + dist(CROTCH, BACK_WAISTBAND)
```

All distances are computed in 3D space on the SMPL mesh vertices and converted
to centimeters.

## Height normalization

Like all other measurements, the crotch length is scaled proportionally when
`height_normalize_measurements` is called:

```
normalized = (raw_value / raw_height) * target_height_cm
```

## Landmark indices

The vertex indices for these landmarks are defined in `landmark_definitions.py`
under `SMPL_LANDMARK_INDICES` (keys `FRONT_WAISTBAND`, `PUBIC_BONE`, `CROTCH`,
`BACK_WAISTBAND`). See that file for the exact SMPL vertex IDs.
