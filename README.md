# 🚀 Azure Data Quality Engineering Pipeline

![Azure](https://img.shields.io/badge/Microsoft%20Azure-0078D4?style=for-the-badge&logo=microsoftazure&logoColor=white)
![Azure Data Factory](https://img.shields.io/badge/Azure%20Data%20Factory-0078D4?style=for-the-badge)
![Databricks](https://img.shields.io/badge/Databricks-EF3E42?style=for-the-badge&logo=databricks&logoColor=white)
![PySpark](https://img.shields.io/badge/PySpark-E25A1C?style=for-the-badge&logo=apachespark&logoColor=white)
![Delta Lake](https://img.shields.io/badge/Delta%20Lake-00ADD4?style=for-the-badge)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=for-the-badge&logo=microsoftsqlserver&logoColor=white)
![Azure DevOps](https://img.shields.io/badge/Azure%20DevOps-0078D7?style=for-the-badge&logo=azuredevops&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)

An end-to-end Azure data engineering and metadata-driven data quality solution built using Azure Data Factory, Azure Data Lake Storage Gen2, Azure Databricks, PySpark, SQL Server, Azure Logic Apps, Azure DevOps, and Power BI.

The project processes enterprise purchasing data through a Medallion Architecture and provides an automated Data Quality Framework for validating transformed datasets, tracking failures, and raising Azure DevOps bugs automatically.

---

## 📖 Project Overview

This project demonstrates an end-to-end cloud data engineering workflow where operational purchasing data is processed through a Medallion Architecture and subsequently validated through an automated Data Quality Framework.

The data transformation flow follows:

**Raw → Bronze → Silver → Gold → Power BI**

The Data Quality Framework operates separately from the transformation process. Once the required datasets are available, metadata-defined data quality rules are migrated, executed, evaluated, and monitored automatically.

The implemented Data Quality Framework currently includes:

- Primary Key validation
- Null validation
- Metadata-driven rule execution
- Incremental rule migration
- Watermark-based processing
- Pass/Fail result tracking
- Failed-record capture
- Automated failure detection
- Azure DevOps bug creation through Logic Apps

The metadata model (`dqr.dqchecks`) already defines additional rule types — `RecordCount` and `SumCheck` — for future comparison-style checks. Only `PrimaryKeyCheck` and `NullCheck` have execution logic wired up so far; the framework is designed so the remaining types can be added as pure metadata plus a new function, without touching the orchestration.

---

## 💼 Business Problem

Enterprise data pipelines can produce datasets containing missing values, invalid key values, duplicates, or other quality issues.

Manual validation becomes difficult when multiple tables are processed continuously.

This project addresses these challenges by providing:

- Centralized data quality rule metadata
- Automated rule migration
- Reusable Databricks check functions
- Incremental processing using watermarks
- Standardized DQ results
- Automated failure detection
- Automated issue creation in Azure DevOps
- Analytical reporting through Power BI

---

# 🏗 Solution Architecture

![Project Architecture](images/architecture/project-architecture.png)

The solution consists of two major parts:

### 1. Data Engineering Layer

```text
Source Data
    │
    ▼
  Raw
    │
    ▼
 Bronze
    │
    ▼
 Silver
    │
    ▼
  Gold
    │
    ▼
 Power BI
```

### 2. Data Quality Layer

```text
DQ Database
     │
     │ Rule Authoring
     ▼
PL-DqRuleMigrationToDev
     │
     │ Metadata Migration
     ▼
Development Database
     │
     ▼
DQRuleExecution
     │
     ▼
Databricks DQ Execution
     │
     ├── Primary Key Check
     ├── Null Check
     │
     ▼
DQ Results
     │
     ▼
Failed Results
     │
     ▼
Azure Logic App
     │
     ▼
Azure DevOps Bug
```

Both pipelines are chained together under a **Master Pipeline**, so a single trigger runs metadata migration followed by rule execution in the correct order (see [Master Pipeline](#-master-pipeline) below).

---

# 🛠 Technology Stack

| Technology | Purpose |
|---|---|
| Azure Data Factory | Pipeline orchestration and metadata migration |
| Azure Data Lake Storage Gen2 | Cloud storage for raw and processed data |
| Azure Databricks | Distributed data processing and DQ execution |
| PySpark | Data transformation and DQ rule implementation |
| Delta Lake | Lakehouse storage and table management |
| SQL Server | DQ metadata, rules, watermarks, and result management |
| Azure Logic Apps | Automated failure processing |
| Azure DevOps | Automated bug/ticket creation |
| Power BI | Gold-layer analytics and reporting |
| Git & GitHub | Source control and portfolio management |

---

# 🔄 End-to-End Workflow

## Data Transformation Workflow

```text
Source Files
     │
     ▼
Azure Data Lake Storage
     │
     ▼
Raw Layer
     │
     ▼
Bronze Layer
     │
     ▼
Silver Layer
     │
     ▼
Gold Layer
     │
     ▼
Power BI
```

### Azure Data Lake Storage Gen2

The Azure Data Lake Storage Gen2 environment acts as the central storage layer for the data engineering pipeline, organized into folders corresponding to the different processing stages of the pipeline.

![ADLS Container](images/datafactory/adls-container.png)
![ADLS Folder Structure](images/datafactory/adls-folderstructure.png)

---

# 🥉 Raw Layer

The original source data was provided in **CDM (Common Data Model) format** — data files accompanied by a separate manifest describing table schemas and column headers.

The original implementation was intended to use Databricks' native CDM connector. However, the Databricks runtime available for this project no longer supported that legacy connector — it had been deprecated. Rather than being blocked by this, the source headers were extracted manually from the CDM manifest and applied to the raw data files to produce clean CSVs, which then became the Raw layer's ingestion source.

The Raw and Bronze datasets are intentionally similar in this implementation, since the CDM data had already been manually structured before it reached Bronze.

![Databricks Raw Layer](images/databricks/databricks-workspace3.png)

---

# 🥉 Bronze Layer

The Bronze layer provides the initial structured representation of the source datasets — schema applied, but no business transformation logic yet. It establishes the starting point for all downstream Silver transformations.

![Databricks Bronze Layer](images/databricks/databricks-workspace1.png)

---

# 🥈 Silver Layer

The Silver layer contains the core transformation logic, built from a dimensional model (star schema) defined ahead of implementation in a transformation specification, then implemented as PySpark notebooks per dimension/fact table.

Each dimension/fact table was planned with an explicit column mapping (source table → target column, rename, and any transformation logic) before being built. A few examples of the actual logic implemented:

- **Business rule logic** — `dimvendor` applies a country-based vendor discount: 1% for US-based vendors, 0.6% for UK-based vendors, and 0% for all others.
- **Derived fact measures** — `factpurchaseorder` computes `TotalAmount = TotalOrder + (TotalOrder * Vat)`, rounded to 4 decimal places, after joining in VAT from the cost center dimension.
- **Chained calculations** — `factsalesorderline` builds up its final order value in stages: `TotalAmount (Qty × Price) → TotalAmountWithDiscount (promotion-based discount applied) → VatAmount → TotalOrderAmount`.
- **Manually generated surrogate keys** — `dimpaymentTypes` and `dimvertical` don't have natural keys in the source, so sequential surrogate IDs are generated starting at 1 for each row.
- **Hand-built date dimension** — `dimdate` doesn't exist in the source system at all. It's generated in Databricks for the range 2018-01-01 to 2025-12-31, with an integer-encoded `DateId` (e.g. `2018-01-01` → `20180101`) as its key, plus Year/Month/MonthName/Day/DayName/Quarter — then joined with fiscal period data (fiscal start/end dates, fiscal quarter, and a `"FY" + FiscalYear` label) sourced from `FiscalPeriod`.
- **Timezone normalization** — most source datetime columns (`DataLakeModified_DateTime`, `ValidFrom`/`ValidTo`, order/ship/delivery dates, etc.) are converted to CST as a standard transformation step across nearly every table.

Silver datasets include dimension and fact tables such as:

- `dimdate`, `dimvendor`, `dimparty`, `dimpurchcategory`, `dimpurchitem`, `dimcurrency`, `dimcusttable`, `dimpromotable`, `dimvertical`, `dimworkertable`, `dircostcenter`
- `factpurchaseorder`, `factsalesorderline`

![Databricks Silver Layer](images/databricks/databricks-workspace4.png)

### Databricks Project Structure

The Databricks workspace is organized into separate folders for the Raw, Bronze, Silver, and supporting notebooks.

![Databricks Project Structure](images/databricks/databricks-workspace2.png)

---

# 🥇 Gold Layer

The Gold layer represents the business-ready analytical output of the transformation process, consumed directly by Power BI for reporting.

---

# 🔍 Data Quality Framework

The Data Quality Framework is independent of the Medallion transformation logic. Its purpose is to validate tables after the required transformation work has been completed.

The framework follows a metadata-driven design. Instead of creating a separate pipeline for every table and every rule, rule metadata defines:

- Object/table name
- Source layer
- Rule name
- Rule attributes
- SQL validation query
- Incremental processing information (watermark column/value)

Reusable Databricks functions then execute the appropriate validation based on that metadata.

---

# 🗄️ SQL Data Quality Architecture

Two SQL databases are used for the Data Quality workflow.

### DQ Database
The rule-authoring environment. New rules and their metadata (e.g. `PrimaryKeyCheck`, `NullCheck`) are introduced here before being migrated into the development environment.

### Development Database
The execution environment for the migrated rules. Key objects:

| Object | Type | Purpose |
|---|---|---|
| `dqr.dqchecks` | Table | Catalog of DQ rule types (`dqrulename`, `dqruletype`) |
| `dqr.dqobjects` | Table | Catalog of governed tables |
| `dqr.dqrules` | Table | Rule definitions — links a check to an object, with the validation SQL and target attribute(s) |
| `dqr.dqresults` | Table | Every rule execution outcome, plus two computed columns (see [Rule Status Processing](#-rule-status-processing)) |
| `dqr.incremental_load_mappings` | Table | Per-table watermark tracking, used by every incremental step in the framework |
| `dqr.Vw_Rules` | View | The set of active, newly-migrated rules — read directly by the Databricks execution notebook |
| `dqr.dqfailedresults` | View | Failed results newer than the watermark — feeds the Logic App |
| `dqr.sp_UpdateWatermark` | Stored Procedure | Reusable watermark refresh logic, parameterized by schema/table/watermark column |

### `dqr.Vw_Rules` — how it actually works

```sql
CREATE VIEW dqr.Vw_Rules
AS
SELECT R.*, C.dqrulename, C.dqruletype, O.dqobjectname
FROM dqr.dqrules R
JOIN dqr.dqchecks  C ON R.dqcheckid  = C.dqcheckid
JOIN dqr.dqobjects O ON R.dqobjectid = O.dqobjectid
WHERE R.Active = 1
  AND R.lastmodifieddate > (
      SELECT watermarkvalue FROM dqr.incremental_load_mappings
      WHERE tablename = 'dqr.dqrules'
  )
```

This view is what the `DQRuleExecution` notebook queries to know exactly *which* rules to run and *how* to run them. It does two things:

1. **Enriches the rule definition.** `dqrules` on its own only stores IDs (`dqcheckid`, `dqobjectid`). The view joins in `dqchecks` (to resolve the human-readable rule name and rule type, e.g. `"PrimaryKeyCheck"` / `"Single"`) and `dqobjects` (to resolve the actual table name, e.g. `"costcenter"`), so the notebook gets everything it needs — object name, layer, attributes, and query — in a single row per rule.
2. **Scopes the rules to what's actually new.** It filters to `Active = 1` rules, **and** to rules whose `lastmodifieddate` is more recent than the current watermark stored against `dqr.dqrules` in `incremental_load_mappings`.

That second filter is a deliberate design choice worth calling out explicitly: because `sp_UpdateWatermark` sets the `dqrules` watermark to the newest `lastmodifieddate` in that table every time `PL-DqRuleMigrationToDev` runs, `Vw_Rules` effectively returns **only the rules that arrived in the most recent migration** — not "every active rule that has ever existed." This is why the Master Pipeline runs `PL-DqRuleMigrationToDev` immediately before `DQRuleExecution` on every cycle: the view is designed around that sequencing, not around being queried independently on its own schedule.

---

# ⚙️ Rule Authoring

A new data quality rule is first added to the DQ database. The rule metadata identifies:

```text
Table
  │
  ├── Layer
  ├── Rule Type
  ├── Attribute
  └── SQL Validation Query
```

The reusable Databricks functions already contain the execution logic, so adding a rule for another table primarily requires a metadata insert rather than a new orchestration pipeline.

---

# 🔄 Master Pipeline

A Master pipeline chains the rule migration and rule execution pipelines together so a single trigger runs the full DQ cycle in the correct order:

```text
PL-DqRuleMigrationToDev
     ↓
DQRuleExecution
```

This ordering matters beyond simple sequencing — as explained above, `dqr.Vw_Rules` only surfaces rules migrated in the immediately preceding run, so `DQRuleExecution` running right after `PL-DqRuleMigrationToDev` is what makes the whole incremental design work correctly.

---

# 🔁 Pipeline 1 — Rule Migration

### `PL-DqRuleMigrationToDev`

Responsible for migrating newly introduced or changed rule metadata from the DQ database into the development database.

```text
DQ Database
     │
     ▼
Lookup incremental metadata
     │
     ▼
ForEach
     │
     ▼
Copy Data
     │
     ▼
Development Database
     │
     ▼
sp_UpdateWatermark
```

The pipeline uses `incremental_load_mappings` to identify data that hasn't yet been migrated. For each eligible entry, it retrieves the table name, watermark column/value, and query metadata, copies the corresponding records into the development database, then updates the watermark via `sp_UpdateWatermark` so the next run only processes genuinely new metadata.

![Azure Data Factory Pipeline](images/datafactory/adf-pipeline.png)

---

# ▶️ Pipeline 2 — Data Quality Rule Execution

### `DQRuleExecution`

After rule migration is complete, this pipeline runs in a controlled sequence:

```text
Databricks Notebook
        │
        ▼
Logic App
        │
        ▼
sp_UpdateWatermark
```

The ordering is deliberate: failure processing (Logic App) must occur **before** the results watermark is advanced, otherwise newly generated failures could fall outside the watermark window and never reach the alerting step.

---

# ⚡ Databricks DQ Execution

The `DQRuleExecution` Databricks notebook is the execution engine. It reads active, newly-migrated rules from `dqr.Vw_Rules`, loops through each rule, and dispatches by rule name to the matching reusable function:

```text
PrimaryKeyCheck → executePrimaryKeyCheck()
NullCheck       → executeNullCheck()
```

Each check function:
1. Builds the validation query for the target object.
2. Executes it against the Delta table.
3. Determines pass/fail.
4. Writes a standardized result row.
5. Stores offending records separately if the check fails.
6. Writes DQ results to the configured results volume.

---

# 📋 Data Quality Results

Execution produces raw result information: object name, source layer, rule name, source result, target result (where applicable), and run timestamp — loaded into `dqr.dqresults`, filtered by the results watermark so only newly generated results are appended.

---

# ✅ Rule Status Processing

Two computed columns on `dqr.dqresults` turn raw numeric outcomes into meaningful statuses.

**`dqruletype`** — a scalar function (`dqr.fn_GetRuleType`) looks up `rulename` against `dqchecks` and returns whether it's a **Single** check (like PrimaryKeyCheck/NullCheck) or a **Comparison** check (like SumCheck).

**`RuleStatus`** — derives a human-readable Pass/Fail/Unknown label:

```text
SourceResult / TargetResult
            │
            ▼
       RuleStatus
            │
       ┌────┴────┐
       ▼         ▼
     Pass       Fail
```

- For Single checks (`TargetResult` is `NULL`): Pass if `SourceResult = 1`, else Fail.
- For Comparison checks (`TargetResult` is not `NULL`): Pass if `SourceResult = TargetResult`, else Fail.

This is the field that everything downstream — including the Logic App — filters on.

---

# 🚨 Failed Result Detection

`dqr.dqfailedresults` exposes failed results (`RuleStatus = 'Fail'`) newer than the current results watermark. This view is the interface between raw DQ results and the automated issue-management process.

---

# 🤖 Logic App → Azure DevOps Automation

```text
DQ Failure
    │
    ▼
dqfailedresults
    │
    ▼
Azure Logic App
    │
    ▼
Azure DevOps Bug
```

When a failed validation is detected, the Logic App automatically creates a bug/ticket in Azure DevOps — closing the loop between detection and remediation. It deliberately runs before the results watermark advances, so newly generated failures remain visible to this step.

---

# ⏱️ Watermark-Based Processing

Watermarks prevent unnecessary reprocessing throughout the framework, via `sp_UpdateWatermark`:

```text
Last Processed Value
        │
        ▼
Identify New Records
        │
        ▼
Process New Records
        │
        ▼
Update Watermark
```

Used for rule metadata migration, DQ result processing, and general incremental data handling.

---

# 📊 Power BI — Gold Layer

The Power BI report represents the analytical/Gold layer, providing executive, vendor, category, and time-series views of the purchasing data.

### Executive Dashboard
![Executive Dashboard](images/powerbi/dashboard-home.png)

### Vendor Analysis
![Vendor Analysis](images/powerbi/dashboard-vendor.png)

### Category Analysis
![Category Analysis](images/powerbi/dashboard-category.png)

### Time Series Analysis
![Time Series Analysis](images/powerbi/dasboard-timeseries.png)

---

# 🏭 Azure Data Factory

```text
datafactory/
│
├── pipeline/
│   ├── DQRuleExecution.json
│   └── PL-DqRuleMigrationToDev.json
│
├── dataset/
├── linkedService/
└── factory/
```

Activities used across the DQ workflows: Lookup, ForEach, Copy Data, Databricks Notebook, Stored Procedure, and Logic App integration.

---

# 📂 Repository Structure

```text
azure-data-quality-engineering-pipeline/
│
├── databricks/
│   ├── Bronze/
│   ├── Raw/
│   ├── Silver/
│   ├── DataQuality/
│   └── Misc/
│
├── datafactory/
│   ├── dataset/
│   ├── factory/
│   ├── linkedService/
│   ├── pipeline/
│   └── publish_config.json
│
├── sql/
│   ├── AddRuleTypeColumn.sql
│   ├── CreateDqTablesInDev.sql
│   ├── DQMetaScripts.sql
│   ├── DQRuleTables.sql
│   ├── IncrementalLoadMappings.sql
│   ├── RulesView.sql
│   ├── UpdateWatermark Procedure.sql
│   └── dqr.dqresults table.sql
│
├── powerbi/
│   └── PurchaseReport.pbix
│
├── images/
│   ├── architecture/
│   ├── databricks/
│   ├── datafactory/
│   └── powerbi/
│
├── .gitignore
└── README.md
```

---

# 🔐 Security and Secrets

Credentials are not hard-coded into the notebooks. Databricks authentication values are retrieved through Databricks secret scopes using `dbutils.secrets.get(...)`, rather than being stored as plain-text variables in source code. Sensitive local configuration and credential files are excluded through `.gitignore`.

> Credentials, secret values, and other sensitive configuration should never be committed to source control.

---

# ▶️ How the Solution Runs

```text
1. Medallion transformation completes
              │
              ▼
2. New DQ rule authored in DQ database
              │
              ▼
3. PL-DqRuleMigrationToDev
              │
              ▼
4. Rule metadata migrated to Development DB
              │
              ▼
5. DQRuleExecution
              │
              ▼
6. Databricks executes DQ checks
              │
              ▼
7. Results stored in dqr.dqresults
              │
              ▼
8. Failed results exposed through dqfailedresults
              │
              ▼
9. Logic App creates Azure DevOps bugs
              │
              ▼
10. Watermark updated
```

---

# 🌟 Key Features

- Metadata-driven Data Quality Framework
- Medallion Architecture with a hand-built dimensional model
- Incremental processing with watermark-based orchestration
- Reusable PySpark DQ functions
- Primary Key and Null validation, with a metadata model ready for additional rule types
- Failed-record capture
- Azure Data Factory master pipeline orchestration
- Azure Logic Apps + Azure DevOps automated bug creation
- Power BI Gold-layer reporting
- Secret-scope-based credential management

---

# 🎯 Skills Demonstrated

### Data Engineering
Azure Data Factory · Azure Data Lake Storage Gen2 · Azure Databricks · PySpark · Delta Lake · Medallion Architecture · Incremental ETL · Metadata-driven pipelines · Dimensional modeling (star schema)

### Data Quality
Data Quality Framework Design · Rule Metadata Management · Primary Key & Null Validation · Failed Record Handling · Watermark Management · Automated Issue Detection

### Database
SQL Server · SQL Views · Stored Procedures · Computed Columns · JDBC Integration · Metadata Tables · Incremental Load Mapping

### Automation
Azure Logic Apps · Azure DevOps · Automated Bug Creation · End-to-End Workflow Orchestration

### Analytics
Power BI · Gold-Layer Data Modeling · Business Reporting

### Development
Python · PySpark · SQL · Git · GitHub

---

# 📚 Learning Outcomes

This project provided hands-on experience in:

- Designing an end-to-end Azure data engineering architecture
- Building Medallion Architecture pipelines from a real (and imperfect) source format
- Working around a deprecated platform connector (CDM) with a manual data-prep solution
- Implementing metadata-driven processing for both transformations and data quality
- Designing a metadata-driven Data Quality Framework with reusable rule functions
- Implementing incremental processing with watermarks across multiple pipelines
- Integrating Databricks with SQL Server via JDBC and Databricks secret scopes
- Orchestrating multi-pipeline workflows using Azure Data Factory
- Automating data quality issue creation via Logic Apps and Azure DevOps
- Building analytical dashboards using Power BI
- Managing project source code using Git and GitHub

---

# 🚀 Future Enhancements

- Additional DQ rule types (`RecordCount`, `SumCheck` — metadata already defined, execution logic pending)
- Automated CI/CD deployment via Azure DevOps release pipelines
- Infrastructure as Code using Terraform or Bicep
- Enhanced monitoring and alerting (Azure Monitor)
- Delta MERGE-based incremental processing
- Slowly Changing Dimension Type 2 implementation
- Expanded data quality reporting and trend analysis in Power BI
- Centralized observability and logging

---

# 👨‍💻 Author

**Noorul Hadi**

Aspiring Azure Data Engineer

- GitHub: https://github.com/noorulhadhi
- LinkedIn: https://www.linkedin.com/in/noorulhadisj/

---

⭐ If you found this project useful, consider giving it a star.
