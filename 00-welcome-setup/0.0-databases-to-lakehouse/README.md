# 0.0 — From Databases to the Lakehouse: five trade-offs that keep coming back

No Fabric needed for this lesson. The demo is **optional** and runs locally: CSV vs Parquet vs Delta on the Contoso V2 `sales` table, with DuckDB.

| File | What it does |
|---|---|
| `demo.sql` | The demo from the video, steps 1–8 |
| `prebuild_delta.py` | Builds `sales_delta/` with two commits, for steps 6–8 (run once) |

## 1. Tools

- [DuckDB](https://duckdb.org/docs/installation/) (CLI; `duckdb -ui` opens the browser UI)
- [uv](https://docs.astral.sh/uv/) to run `prebuild_delta.py` (its dependencies are declared inside the file)
- 7-Zip to extract the download (`brew install sevenzip` on macOS gives `7zz`)

## 2. Get the data

```bash
DATA=~/contoso          # any folder you like
mkdir -p "$DATA" && cd "$DATA"
BASE=https://github.com/sql-bi/Contoso-Data-Generator-V2-Data/releases/download/ready-to-use-data
curl -L --fail -C - -O $BASE/csv-1m.7z      # ~47 MB  (csv-10m.7z ~489 MB for the bigger run)
7zz x csv-1m.7z -ocsv-1m && rm csv-1m.7z
```

- `-L` follows GitHub's redirect; `--fail` stops an HTML error page being saved as the `.7z`; `-C -` resumes an interrupted download.
- Compare **extracted** sizes, never download sizes: 7z compresses CSV text far better than already-compressed Parquet.

## 3. Demo folder

```bash
mkdir -p "$DATA/demo" && cd "$DATA/demo"
ln -s ../csv-1m/sales.csv sales.csv
```

The link avoids a second copy of `sales.csv`. Don't link the downloaded `sales.parquet`: step 2 writes its own sorted `sales.parquet` and would overwrite it through the link.

## 4. Run it

1. Start DuckDB **from the demo folder**: `duckdb -ui` (or `duckdb` for the CLI, then `.timer on`).
2. Install the Delta extension once: `INSTALL delta; LOAD delta;`
3. Run **step 2** of `demo.sql` (creates `sales.parquet`).
4. In a terminal, from the demo folder, build the Delta table:
   ```bash
   uv run path/to/prebuild_delta.py
   ```
5. Run `demo.sql` top to bottom. Run each step 4 query twice and compare the second runs.

**What you should see**
- Step 3: Parquet several times smaller than CSV.
- Step 4: the Parquet query clearly faster.
- Step 5: `OrderDate` min/max climbing from row group to row group (the data was sorted in step 2).
- Step 7: commit `…0.json` only adds files; commit `…1.json` adds and removes.
- Step 8: reading the Parquet files directly returns **twice** the rows; `delta_scan` returns the right count, because the log decides which files are the table.

## 5. Reset

```bash
cd "$DATA/demo" && rm sales.parquet && rm -r sales_delta
```

## Troubleshooting

| Symptom | Fix |
|---|---|
| `No files found that match the pattern "sales.parquet"` | Run `prebuild_delta.py` from the demo folder, after step 2 |
| The UI can't find `sales.csv` | An old DuckDB process holds the UI port: `pkill -f duckdb`, then start `duckdb -ui` from the demo folder |
| Binder error on `remove` in step 7 | `sales_delta/` has one commit only: delete it and rerun `prebuild_delta.py` |

## Microsoft Learn

- [What is OneLake?](https://learn.microsoft.com/fabric/onelake/onelake-overview)
- [Delta Lake overview (Fabric)](https://learn.microsoft.com/fabric/fundamentals/delta-lake-overview)
- [Store data in Microsoft Fabric](https://learn.microsoft.com/fabric/fundamentals/store-data)
- [Fabric Data Warehouse architecture](https://learn.microsoft.com/fabric/data-warehouse/architecture)

Further reading: *Designing Data-Intensive Applications*, Martin Kleppmann.
