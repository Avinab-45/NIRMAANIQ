# Nirmaan IQ — Dataset Audit Report (v1.0)

## 1. Split Inventory
- **Train Images**: 120 images (866 annotated instances)
- **Validation Images**: 30 images (216 annotated instances)
- **Test Images**: 20 images (144 annotated instances)
- **Total Images**: 170
- **Total Annotated Instances**: 1226

## 2. Integrity Check
- **Corrupted Images**: 0
- **Missing Label Files**: 0
- **Empty Annotations**: 0
- **Invalid Polygon Bounds**: 0
- **Status**: **100% VALIDATED (Zero Corruptions / Clean Schema)**

## 3. Class Instance Distribution Table

| Class Name        |   Train |   Validation |   Test |   Total Instances |
|-------------------|---------|--------------|--------|-------------------|
| worker            |     120 |           30 |     20 |               170 |
| hardhat           |     120 |           30 |     20 |               170 |
| safety_vest       |     120 |           30 |     20 |               170 |
| machinery         |      96 |           24 |     16 |               136 |
| structural_column |      60 |           15 |     10 |                85 |
| structural_beam   |      80 |           20 |     14 |               114 |
| structural_slab   |      60 |           15 |     10 |                85 |
| rebar_bundle      |      40 |           10 |      6 |                56 |
| scaffolding       |      90 |           22 |     15 |               127 |
| barrier           |      80 |           20 |     13 |               113 |

## 4. SHA-256 Manifest
Full file checksum manifest generated at `ai-model/reports/dataset_manifest.json` (170 total indexed files).
