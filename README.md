# report-Sync

Report-Sync is a Python-based data validation and synchronization engine designed to automate the quality assurance process for HIV program reporting datasets. It validates Excel reports against predefined business rules, performs cross-report consistency checks, identifies data quality anomalies, and generates structured outputs for downstream analysis and reporting.

The system supports multiple report types including RADET, PMTCT Maternal Cohort, HTS, Laboratory, Pharmacy, TB Longitudinal, PrEP, Clinic Data, Client Verification, AHD, EAC, Biometric, Patient List, Family Index Testing, and other program datasets.

## Features

- Automated Excel file validation
- File structure and column verification
- Facility and state normalization
- Cross-report validation using Patient ID matching
- Rule-based anomaly detection
- Missing and extra column detection
- Dynamic report type identification
- Duplicate and consistency checks
- Validation warning and error reporting
- Centralized validation registry
- Modular validator architecture
- Automatic facility detection from filenames
- Financial year–aware reporting logic (October–September)
- Linelist generation for flagged records
- Extensible plugin-style validation framework

## Technologies

- Dataclasses
- Regular Expressions
- Object-Oriented Design Patterns

## Purpose

The primary objective of Report-Sync is to improve data quality by detecting inconsistencies before data submission. It minimizes manual review, standardizes validation across multiple report types, and provides actionable feedback for data correction while supporting program monitoring and reporting workflows.

# App Developer
-Kenneth William
