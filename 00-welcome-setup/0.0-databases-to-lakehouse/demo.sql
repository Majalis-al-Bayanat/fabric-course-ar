-- Lesson 0.0 demo · CSV vs Parquet vs Delta · DuckDB UI or CLI
-- Run from the demo folder:  duckdb -ui   (or plain `duckdb` for the CLI)
-- Needs: sales.csv (Contoso V2), and sales_delta/ built once with prebuild_delta.py
-- CLI only: .timer on

-- 1) What we start with
DESCRIBE FROM 'sales.csv';
SELECT count(*) AS row_count FROM 'sales.csv';

-- 2) CSV -> Parquet (sorted, so the min/max stats in step 5 are useful)
COPY (FROM 'sales.csv' ORDER BY OrderDate) TO 'sales.parquet' (FORMAT parquet);

-- 3) Same data, two sizes
SELECT filename, round(size / 1e6, 1) AS size_mb
FROM read_blob(['sales.csv', 'sales.parquet']);

-- 4) Same question, two formats (compare the elapsed time)
SELECT year(OrderDate) AS order_year, sum(Quantity * NetPrice) AS net_sales
FROM 'sales.csv'
GROUP BY ALL ORDER BY order_year;

SELECT year(OrderDate) AS order_year, sum(Quantity * NetPrice) AS net_sales
FROM 'sales.parquet'
GROUP BY ALL ORDER BY order_year;

-- 5) Why Parquet can skip data: min/max per row group
SELECT row_group_id, row_group_num_rows, stats_min, stats_max
FROM parquet_metadata('sales.parquet')
WHERE path_in_schema = 'OrderDate'
ORDER BY row_group_id;

-- 6) A Delta table is just a folder: Parquet files + _delta_log
SELECT file FROM glob('sales_delta/**') ORDER BY file;

-- 7) The log decides which files ARE the table
SELECT parse_filename(filename) AS commit_file,
       count(add)    AS files_added,
       count(remove) AS files_removed
FROM read_json('sales_delta/_delta_log/*.json', filename = true)
GROUP BY ALL ORDER BY commit_file;

-- 8) Files alone vs the table
SELECT 'parquet files' AS read_as, count(*) AS row_count FROM 'sales_delta/*.parquet'
UNION ALL
SELECT 'delta table', count(*) FROM delta_scan('sales_delta');
