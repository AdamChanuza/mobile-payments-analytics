# Reproduce Mobile Payments Analytics

## Requirements

Use Python 3.10, PostgreSQL with `psql` and `createdb`, and Power BI Desktop on Windows for the report. Grant your local PostgreSQL role permission to create a database, or have an administrator provide a dedicated empty database that the role can create schemas and tables in.

## Prepare the datasets

Run the commands from the repository root in PowerShell.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
New-Item -ItemType Directory -Force data/public | Out-Null
Invoke-WebRequest -Uri 'https://static.nbp.pl/systemy/platniczy/BLIK.xlsx' -OutFile 'data/public/BLIK.xlsx'
Get-FileHash data/public/BLIK.xlsx -Algorithm SHA256
```

Compare the workbook hash, coverage and sheet name with the [source notes](data_sources.md). NBP may revise the file at the same URL. Exact historical replication requires the referenced snapshot. A newer workbook can change period counts or the layout on which the extractor relies.

```powershell
.\.venv\Scripts\python.exe python/prepare_public_data.py
.\.venv\Scripts\python.exe python/generate_dimensions.py
.\.venv\Scripts\python.exe python/generate_transactions.py
```

The scripts create `data/processed/` and `data/synthetic/`. The NBP exploration script `python/explore_public_data.py` is optional.

## Load and check PostgreSQL

The commands prompt for your local PostgreSQL role. Authenticate using the password prompt or your local PostgreSQL credential manager. Adjust the host and port for your instance.

```powershell
$env:PGHOST = 'localhost'
$env:PGPORT = '5432'
$env:PGUSER = Read-Host 'PostgreSQL role'
$db = 'mobile_payments_analytics'
createdb $db
if ($LASTEXITCODE -ne 0) { throw 'Database creation failed' }

$scripts = @(
    'sql/01_create_schema.sql'
    'sql/02_load_data.sql'
    'sql/03_data_validation.sql'
    'sql/04_business_analysis.sql'
    'sql/05_analytical_views.sql'
    'sql/06_kpi_validation.sql'
)
foreach ($script in $scripts) {
    psql -X -v ON_ERROR_STOP=1 -d $db -f $script
    if ($LASTEXITCODE -ne 0) { throw "Failed to run $script" }
}
```

For a database provisioned by an administrator, use its name and skip `createdb`. Run the load from the repository root because `\copy` resolves CSV paths relative to the client working directory. Use an empty target for a fresh load. Review the row-count and quality result sets alongside the [KPI reference values](kpi_validation.md). For the reference NBP workbook, the one expected weekday reconciliation exception is 2025 Q1.

## Open and refresh the report

Download the PBIX from the release and open it in Power BI Desktop. You can browse the embedded data without a PostgreSQL connection. [Power BI report](https://github.com/AdamChanuza/mobile-payments-analytics/releases/tag/v1.0.0)

The saved source points to a local PostgreSQL instance and the `mobile_payments_analytics` database. To refresh, open **File → Options and settings → Data source settings → Data sources in current file** and authenticate with your local role. If your host, port or database name differs, update the connection in your local copy. You can review the `PostgreSQL.Database` source steps under **Transform data**. Then select **Home → Refresh**. [Power BI Desktop data sources](https://learn.microsoft.com/power-bi/connect-data/desktop-data-sources)

The Python and SQL steps reproduce the datasets, warehouse and validation queries. The PBIX supplies the authored report and its semantic model.
