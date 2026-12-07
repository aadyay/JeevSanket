# JeevSanket â€” Real Data Source Register

**Last updated:** 3 December 2026.

**Project:** JeevSanket â€” Voice-first livestock health helper

---



## 1. Purpose



This document records the public and field data sources planned for JeevSanket's real-data integration.



Public datasets can help make the following more realistic:



- Village geography and livestock population estimates.

- Veterinary institution locations.

- Disease reference statistics.

- Farmer query samples and language testing.



However, public datasets alone cannot prove clinical triage accuracy, outbreak reporting delays, union willingness to pay or ease of use for families.



**Important:** Do not present synthetic or simulated cases as real field cases.



---



## 2. Data Source Register



| Source ID | Data source | Intended use | Owner | Current status |

|---|---|---|---|---|

| `census2019_karnataka_village` | 20th Livestock Census 2019 â€” Karnataka village dataset | Village-level cattle and buffalo population | Diya (R2) | Downloaded; 40-row provisional subset; population reconciliation recorded; coordinates and LGD codes missing |

| `veterinary_institutions_aikosh` | AIKosh district-wise veterinary institution lists | Institution names and locations | Diya (R3) / Aadya (R8) | Unavailable in current cleaned dataset; zero verified records |

| `veterinary_institutions_ahvs` | Karnataka AHVS MIS | Cross-check veterinary institution information | Diya (R3) / Aadya (R8) | To obtain and verify |

| `veterinary_institutions_indiastat` | IndiaStat veterinary institution data | Additional district-level cross-check | Diya (R3) / Aadya (R8) | Access to verify |

| `kcc_queries` | data.gov.in / ICAR KCC-Chakshu | Farmer query text and language samples | Kavya (R5) | To obtain and review |

| `nadres_sample` | NADRES sample through AIKosh | Disease and livestock reference data | Kavya (R6) | To obtain and verify |

| `nadres_full` | Full NADRES data request | Additional disease reference data | Aadya (R11) | Request pending |

| `bahs_2025` | Basic Animal Husbandry Statistics 2025 â€” DAHD | Official livestock and animal husbandry statistics | Kavya (R6) | To obtain and verify |

| `disease_incidence_2012` | 2012 species-wise disease incidence table | Historical disease reference | Kavya (R6) | To obtain and verify |

| `indicvoices` | IndicVoices â€” AI4Bharat | Hindi and Kannada speech testing samples | Diya (D8 extension) | To sample and verify |



---



## 3. Source Details and Limitations



### 3.1 20th Livestock Census 2019



**Source:** https://dataful.in/datasets/19136/



**Source ID:** `census2019_karnataka_village`



**Owner:** Diya (R2)



**Intended use:**

- Obtain Karnataka village-level livestock population data.

- Filter the selected pilot district.

- Use cattle and buffalo population figures to make village data more realistic.



**Known limitations:**

- It represents a 2019 baseline.

- Livestock population is not disease incidence.

- Coordinates are not supplied by this dataset.

- Download and reuse terms must be checked.



**Cleaning and validation record (R2):**

- Actual downloaded village CSV: ARTPARK public data repository, `ka-village-livestock-pop-2019.csv`.
- Pilot district: Mandya, Karnataka.
- Original Mandya records: 1,683.
- All six livestock totals reconcile exactly with the district-level census file.
- 89 village IDs occur in multiple records (369 records). Their aggregation meaning is undocumented, so these records are preserved separately for review.
- 21 records use `admin_0` instead of a village ID and are also preserved for review.
- 1,293 single-ID records remain; 24 fall below the combined cattle + buffalo threshold of 20.
- The output contains the top 40 eligible single-ID records. It is a provisional subset, NOT a confirmed district-wide top 40.
- Main output: `data/clean/villages_real.csv`.
- Review file: `data/clean/mandya_records_needing_review.csv`.
- Reconciliation report: `results/mandya_reconciliation.csv`.
- Five-row sample: `results/mandya_villages_sample.csv`.
- Rebuild command: `python scripts/build_villages.py`.
- Coordinates and LGD codes remain blank pending independent verification.

### 3.2 Veterinary Institution Sources



Sources to investigate:



- AIKosh district-wise veterinary institution lists.

- Karnataka Animal Husbandry and Veterinary Services (AHVS) MIS.

- IndiaStat.



**Owners:** Diya (R3) and Aadya (R8)



**Intended use:**

- Collect veterinary institution names.

- Identify available district and taluk information.

- Cross-check the institution information used in the pilot.



**Known limitations:**

- Coordinates may not be available.

- IndiaStat access and reuse conditions need verification.

- Do not invent missing institution locations.



### 3.3 Kisan Call Centre Queries



Sources to investigate:



- data.gov.in

- ICAR KCC-Chakshu



**Owner:** Kavya (R5)



**Intended use:**

- Collect suitable farmer query samples.

- Study language and query patterns.

- Support realistic examples for the system.



**Data handling:**

- Remove personal information before storing or using records.

- Check access and reuse conditions.



### 3.4 NADRES



**Sources:** NADRES sample through AIKosh and a full-data request.



**Owners:**

- Kavya (R6): sample data.

- Aadya (R11): full-data request.



**Intended use:**

- Obtain disease and livestock-related reference information.

- Explore whether the data can support disease reference parameters.



**Limitations:**

- Record the actual reference period after obtaining the data.

- Record access conditions and limitations.

- Do not treat reference data as proof of an individual animal's diagnosis.



### 3.5 BAHS and Disease Incidence Data



Sources:



- Basic Animal Husbandry Statistics (BAHS) 2025 â€” Department of Animal Husbandry and Dairying.

- 2012 species-wise disease incidence table.



**Owner:** Kavya (R6)



**Intended use:**

- Use official statistics as background reference.

- Investigate disease incidence information by species.



**Limitation:** Historical or aggregate statistics do not establish that a particular animal has a disease.



### 3.6 IndicVoices â€” AI4Bharat



**Source:** AI4Bharat IndicVoices



**Owner:** Diya (D8 extension)



**Intended use:**

- Extend speech testing with Hindi and Kannada samples.

- Explore speech recognition performance using a small sample.



**Known details and limitations:**

- The project plan reports coverage of 22 languages.

- The project plan notes CC BY 4.0; verify the specific dataset files and license conditions before reuse.

- Start with small Hindi and Kannada samples.

- General speech data is not livestock-specific vocabulary.

- Avoid downloading large collections unnecessarily.



---



## 4. Data Provenance Rules



Every derived dataset must document the following information:



| Field | Meaning |

|---|---|

| `source_id` | Identifier of the original source |

| `reference_period` | Period represented by the data |

| `geography_level` | Village, taluk, district or state |

| `unit` | Unit used for the recorded value |

| `collection_method` | How the data was obtained |

| `permission_status` | Download and reuse permission status |

| `data_origin` | Whether data is official, field-collected, synthetic or simulated |



### Allowed `data_origin` values



- `real_official`

- `real_field`

- `synthetic`

- `simulated`



### Rules



1. Never invent missing values. Leave them blank or mark them `unknown`.

2. Keep original downloaded files unchanged in `data/raw/`.

3. Store cleaned and derived datasets in `data/clean/`.

4. Keep generated test data in `data/synthetic/`.

5. Keep genuine field-collected data in `data/field/`.

6. Do not include Aadhaar/Pashu Aadhaar numbers, ear-tag numbers, phone numbers, names or exact addresses in research datasets.

7. Do not scrape websites when a download is unavailable. Respect access terms and rate limits.

8. Clearly distinguish real official data from synthetic and simulated data in the interface.



---



## 5. Project Data Folder Structure



```text

JeevSanket/

â”‚

â”œâ”€â”€ data/

â”‚   â”œâ”€â”€ raw/          Original downloaded source files

â”‚   â”œâ”€â”€ clean/        Cleaned and derived datasets

â”‚   â”œâ”€â”€ synthetic/    Generated test data

â”‚   â””â”€â”€ field/        Genuine field-collected data

â”‚

â”œâ”€â”€ scripts/          Data cleaning and processing scripts

â”‚

â”œâ”€â”€ results/          Test results and evaluation outputs

â”‚

â””â”€â”€ DATA_SOURCES.md   Data source register and documentation

```



---



## 6. CSV File Schemas



The following CSV templates have been created in `data/clean/`.



### 6.1 villages_real.csv



```csv

village_id,village_name,taluk,district,state,lgd_code,cattle,buffalo,lat,lon,coord_quality,census_year,source_id,data_origin

```



### 6.2 vet_institutions_real.csv



```csv

inst_id,name,type,taluk,district,lat,lon,coord_quality,source_id,data_origin

```



### 6.3 kcc_queries_real.csv



```csv

query_id,date,state,district,language,query_text,source_id,data_origin

```



### 6.4 disease_params.csv



```csv

disease,state_or_district,attack_rate,mortality,season_months,source_id,reference_period,notes

```



**Note:** These files currently contain headers only. Actual records will be added after the relevant sources have been obtained and checked.



---



## 7. Current Progress



### Phase 0 â€” Shared Data Setup



- [x] Created `data/raw/`.

- [x] Created `data/clean/`.

- [x] Created `data/synthetic/`.

- [x] Created `data/field/`.

- [x] Created `scripts/`.

- [x] Created `villages_real.csv` template.

- [x] Created `vet_institutions_real.csv` template.

- [x] Created `kcc_queries_real.csv` template.

- [x] Created `disease_params.csv` template.

- [x] Drafted the data source register.



### Remaining Work




- [x] Verify and download the Karnataka village livestock census source.
- [x] Filter Mandya and generate the provisional cleaned village dataset.
- [x] Reconcile all six livestock totals against the district-level census file.
- [x] Preserve repeated-ID and `admin_0` records for review.
- [x] Generate and verify the five-row sample.
- [ ] Resolve repeated village IDs and `admin_0` records with the team.
- [ ] Confirm whether the provisional 40-village subset is acceptable for the pilot.
- [ ] Generate the veterinary institution dataset.
- [ ] Check coordinates and flag uncertain matches.
- [ ] Share the five-row sample with Aadya and Kavya.


**Final rule:** Never mark a dataset as downloaded, validated or permission-cleared until the team has actually completed that check.

## 4. Integration status — 7 December 2026

- `data/clean/villages_real.csv` contains 40 provisional Mandya village records
  from the 2019 livestock census.
- These records carry source and data-origin metadata. Coordinates are missing.
- `data/clean/vet_institutions_real.csv` currently contains zero institution rows.
- Real-data mode must not create or substitute simulated clinics.
- Real-data mode uses official village population records alongside synthetic
  demo users, animals and cases. It is not a fully real operational deployment.
- The 25% service-demand assumption remains unvalidated.
