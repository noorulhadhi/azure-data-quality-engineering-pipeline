# 🚀 Azure Data Quality Engineering Pipeline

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

The framework is designed so additional check types can follow the same reusable execution pattern without redesigning the overall orchestration.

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

The overall solution consists of two related workflows.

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

The Azure Data Lake Storage Gen2 environment acts as the central storage
layer for the data engineering pipeline.

![ADLS Container](images/datafactory/adls-container.png)

The data lake is organized into folders corresponding to the different
processing stages of the pipeline.

![ADLS Folder Structure](images/datafactory/adls-folderstructure.png)

The transformation notebooks prepare the datasets for analytical use.

---

# 🥉 Raw Layer

The original source data was provided in CDM format.

The original implementation was intended to use a CDM connector. However, the Databricks runtime available for the project no longer supported the required legacy CDM connector.

As a result, the source files were prepared as CSV files using the available source metadata and headers.

The Raw notebooks therefore represent the source-ingestion stage and preserve the source-oriented structure before the data moves into the Bronze layer.


### Azure Databricks Raw Layer

The Raw layer contains the notebooks used to ingest the source datasets
into the initial data lake layer.

![Databricks Raw Layer](images/databricks/databricks-workspace3.png)

---

# 🥉 Bronze Layer

The Bronze layer provides the initial structured representation of the source datasets.

The Bronze notebooks process the prepared source files and establish the starting point for downstream transformations.

The Raw and Bronze datasets are intentionally similar in this implementation because the source CDM data had already been manually prepared into CSV format.

### Azure Databricks Bronze Layer

The Bronze layer provides the initial structured processing layer for the
ingested datasets.

![Databricks Bronze Layer](images/databricks/databricks-workspace1.png)

---

# 🥈 Silver Layer

The Silver layer contains the main transformation logic.

Transformations include:

- Column name standardization
- Trimming column names
- Data cleansing
- Type handling
- Deduplication where required
- Dimension transformations
- Fact transformations
- Business-oriented data preparation

The transformation requirements were defined through the project-provided transformation specifications.

Silver datasets include dimension and fact tables such as:

- Dimension Date
- Dimension Vendor
- Dimension Party
- Dimension Purchase Category
- Dimension Purchase Item
- Dimension Currency
- Dimension Customer
- Fact Purchase Order
- Fact Sales Order Line

### Azure Databricks Silver Layer

The Silver layer contains the transformed and standardized datasets used
for downstream analytical processing.

![Databricks Silver Layer](images/databricks/databricks-workspace4.png)

### Databricks Project Structure

The Databricks workspace is organized into separate folders for the
Raw, Bronze, Silver, and supporting notebooks.

![Databricks Project Structure](images/databricks/databricks-workspace2.png)
---

# 🥇 Gold Layer

The Gold layer represents the business-ready analytical output of the transformation process.

The Gold-layer datasets are consumed by Power BI to provide reporting and analytical views.

The Power BI report contains views such as:

- Executive/Home dashboard
- Vendor analysis
- Category analysis
- Time-series analysis

---

# 🔍 Data Quality Framework

The Data Quality Framework is independent of the Medallion transformation logic.

Its purpose is to validate tables after the required transformation work has been completed.

The framework follows a metadata-driven design.

Instead of creating a separate pipeline for every table and every rule, rule metadata defines:

- Object/table name
- Source layer
- Rule name
- Rule attributes
- SQL validation query
- Rule metadata
- Incremental processing information

Reusable Databricks functions then execute the appropriate validation.

---

# 🗄️ SQL Data Quality Architecture

Two SQL databases are used for the Data Quality workflow.

### DQ Database

The DQ database acts as the rule-authoring environment.

New rules and their metadata are introduced here before being migrated into the development environment.

Examples include:

- `PrimaryKeyCheck`
- `NullCheck`

### Development Database

The development database is the execution environment for the migrated rules.

Important objects include:

- `dqr.Vw_Rules`
- `dqr.dqresults`
- `dqr.dqfailedresults`
- `dqr.incremental_load_mappings`
- DQ rule metadata tables
- Watermark procedures

---

# ⚙️ Rule Authoring

A new data quality rule is first added to the DQ database.

The rule metadata identifies:

```text
Table
  │
  ├── Layer
  ├── Rule Type
  ├── Attribute
  └── SQL Validation Query
```

The reusable Databricks functions already contain the execution logic.

This means adding a rule for another table primarily requires metadata rather than creating an entirely new orchestration pipeline.

---

# 🔄 Master Pipeline

The Master pipeline orchestrates the complete Data Quality workflow by
integrating the rule migration and rule execution pipelines.

The pipelines execute in the following order:

```text
PL-DqRuleMigrationToDev
     ↓
DQRuleExecution
```


# 🔁 Pipeline 1 — Rule Migration

### `PL-DqRuleMigrationToDev`

The `PL-DqRuleMigrationToDev` pipeline is responsible for migrating newly introduced or changed rule metadata from the DQ database into the development database.

Workflow:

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

The pipeline uses `incremental_load_mappings` to identify data that has not yet been migrated.

For each eligible entry, the pipeline retrieves information such as:

- Table name
- Watermark column
- Watermark value
- Metadata
- Rule/query information

The corresponding records are copied into the development database.

After successful migration, the watermark is updated using `sp_UpdateWatermark`.

### Watermark Update

After the rule metadata is successfully copied into the development
database, `sp_UpdateWatermark` is executed to update the migration
watermark.

This ensures that the next migration run processes only new or changed
rule metadata that has not already been migrated.

![Azure Data Factory Pipeline](images/datafactory/adf-pipeline.png)

---

# ▶️ Pipeline 2 — Data Quality Rule Execution

### `DQRuleExecution`

After rule migration is complete, the DQ Rule Execution pipeline is triggered.

The pipeline follows a controlled sequence:

```text
Databricks Notebook
        │
        ▼
Logic App
        │
        ▼
sp_UpdateWatermark
```
### Results Watermark Update

After the Databricks notebook completes and the Logic App has processed
the newly generated failures, `sp_UpdateWatermark` is executed again.

This time, the procedure advances the `dqresults` watermark in
`incremental_load_mappings`.

This ensures that the next execution processes only newly generated DQ
results and prevents previously processed results from being handled
again.

The ordering is important because failure processing must occur before the results watermark is advanced.

---

# ⚡ Databricks DQ Execution

The `DQRuleExecution` Databricks notebook acts as the execution engine.

It reads active rules from:

```text
dqr.Vw_Rules
```

The notebook then loops through the available rule metadata.

Based on the rule name, it dispatches execution to the appropriate reusable function.

```text
PrimaryKeyCheck → executePrimaryKeyCheck()

NullCheck       → executeNullCheck()
```

The check functions:

1. Build the required query for the target object.
2. Execute the validation query.
3. Determine whether the rule passed or failed.
4. Generate a standardized result.
5. Store offending records when applicable.
6. Write DQ results to the configured results location.

---

# 📋 Data Quality Results

The check execution produces raw result information such as:

- Object name
- Source layer
- Rule name
- Source result
- Target result where applicable
- Run timestamp

The results are subsequently loaded into:

```text
dqr.dqresults
```

The notebook uses the results watermark to ensure that only newly generated results are appended to the SQL database.

---

# ✅ Rule Status Processing

The DQ results are converted into meaningful statuses.

### `dqruletype`

Identifies whether the rule represents a:

- Single check
- Comparison check

### `RuleStatus`

Converts the underlying numerical results into a human-readable status:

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

---

# 🚨 Failed Result Detection

The view:

```text
dqr.dqfailedresults
```

exposes failed data quality results based on the configured failure logic and watermark window.

This view acts as the interface between the DQ results and the automated issue-management process.

---

# 🤖 Logic App → Azure DevOps Automation

The Logic App reads the failed DQ results.

When a failed validation is detected, the Logic App automatically creates a bug/ticket in Azure DevOps.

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

This creates a closed-loop data quality process where validation failures are not only detected but also converted into actionable development tasks.

The Logic App is deliberately executed before the results watermark is advanced so that newly generated failures remain visible to the failure-processing step.

---

# ⏱️ Watermark-Based Processing

Watermarks are used throughout the framework to prevent unnecessary reprocessing.

The framework uses:

```text
sp_UpdateWatermark
```

Watermarks support processes such as:

- Rule metadata migration
- DQ result processing
- Incremental data handling

General pattern:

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

---

# 📊 Power BI — Gold Layer

The Power BI report represents the analytical/Gold layer of the project.

The report provides business-facing views of the processed purchasing data.

The Power BI report provides multiple views of the purchasing data,
including executive, vendor, category, and time-series analysis.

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

The repository contains the exported Data Factory configuration.

Key pipelines include:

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

The DQ workflows use activities such as:

- Lookup
- ForEach
- Copy Data
- Databricks Notebook
- Stored Procedure
- Logic App integration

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

Credentials are not hard-coded into the notebooks.

Databricks authentication values are retrieved through Databricks secret scopes using:

```python
dbutils.secrets.get(...)
```

Azure storage authentication uses secret-backed values rather than exposing client secrets directly in source code.

SQL authentication is also retrieved through the configured Databricks secret scope.

Sensitive local configuration and credential files are excluded through `.gitignore`.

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
- Medallion Architecture
- Incremental processing
- Watermark-based orchestration
- Reusable PySpark DQ functions
- Primary Key validation
- Null validation
- Failed-record capture
- SQL-based metadata management
- Azure Data Factory orchestration
- Azure Logic Apps automation
- Azure DevOps bug creation
- Power BI Gold-layer reporting
- Secret-scope-based credential management
- Git/GitHub source control

---

# 🎯 Skills Demonstrated

### Data Engineering

- Azure Data Factory
- Azure Data Lake Storage Gen2
- Azure Databricks
- PySpark
- Delta Lake
- Medallion Architecture
- Incremental ETL
- Metadata-driven pipelines

### Data Quality

- Data Quality Framework Design
- Rule Metadata Management
- Primary Key Validation
- Null Validation
- Failed Record Handling
- Watermark Management
- Automated Issue Detection

### Database

- SQL Server
- SQL Views
- Stored Procedures
- JDBC Integration
- Metadata Tables
- Incremental Load Mapping

### Automation

- Azure Logic Apps
- Azure DevOps
- Automated Bug Creation
- End-to-End Workflow Orchestration

### Analytics

- Power BI
- Gold-Layer Data Modeling
- Business Reporting

### Development

- Python
- PySpark
- SQL
- Git
- GitHub

---

# 📚 Learning Outcomes

This project provided hands-on experience in:

- Designing an end-to-end Azure data engineering architecture
- Building Medallion Architecture pipelines
- Implementing metadata-driven processing
- Developing reusable PySpark functions
- Designing a metadata-driven Data Quality Framework
- Implementing incremental processing with watermarks
- Integrating Databricks with SQL Server
- Orchestrating workflows using Azure Data Factory
- Automating data quality issue creation
- Integrating Azure Logic Apps with Azure DevOps
- Building analytical dashboards using Power BI
- Managing project source code using Git and GitHub

---

# 🚀 Future Enhancements

Potential future improvements include:

- Additional DQ rule types
- Automated CI/CD deployment
- Azure DevOps release pipelines
- Infrastructure as Code using Terraform or Bicep
- Enhanced monitoring and alerting
- Delta MERGE-based processing
- Slowly Changing Dimension Type 2 implementation
- Expanded data quality reporting
- Centralized observability and logging

---

# 👨‍💻 Author

**Noorul Hadi**

Aspiring Azure Data Engineer

- GitHub: https://github.com/noorulhadhi
- LinkedIn: https://www.linkedin.com/in/noorulhadisj/

---

⭐ If you found this project useful, consider giving it a star.
