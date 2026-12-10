# %% [markdown]
# # nb_generate_contoso — the Contoso source system
# Majalis al-Bayanat · S1 lesson 0.4
# 
# Plays the role of Contoso's **source system**. It writes CSV files into the `lh_source` Lakehouse:
# 
# | Run | What it writes |
# |---|---|
# | First run | `Files/contoso/initial/` — all 8 tables, orders up to yesterday (~1M orders) |
# | Every later run | `Files/contoso/daily/<YYYY-MM-DD>/` — only the new days: `orders.csv`, `orderrows.csv`, `sales.csv`, `currencyexchange.csv` |
# 
# How: it runs SQLBI's **Contoso Data Generator V2** (Linux build) with **fixed settings**. The generator is deterministic, so a later run reproduces every earlier day exactly and only the new days are new.
# 
# Before you run it:
# 1. Python notebook (`Home` → language → **Python**), not PySpark.
# 2. Attach **`lh_source`** as the default Lakehouse: Lakehouse explorer → add a Lakehouse → `From OneLake catalog` → pick the **Lakehouse**, not its SQL analytics endpoint (same name, different icon) → check it has the pin.
# 3. `Run all`. First run: ~3–5 min. Daily runs: ~1–2 min.
# 
# Don't change the settings in the "Fixed settings" cell. If you do, your data stops matching the course (and the published row counts).

# %%
# Parameters (a pipeline can override this in 7.x)
# Leave empty = load up to yesterday (UTC). Or set a date like "2026-12-01".
run_until = ""

# %% [markdown]
# ## Fixed settings — don't change

# %%
import datetime as dt, json, os, shutil, subprocess, urllib.request, zipfile

GENERATOR_URL = "https://github.com/sql-bi/Contoso-Data-Generator-V2/releases/latest/download/DatabaseGenerator.linuxx64.zip"

# The contract with every later lesson. Same settings -> same data for every learner.
ORDERS_COUNT        = 1_400_000      # over the whole window (~1.01M up to Dec 2026)
CUSTOMER_PERCENTAGE = 0.05
WINDOW_START        = dt.date(2017, 1, 1)
YEARS_COUNT         = 12             # window ends 2028-12-31
WINDOW_END          = dt.date(WINDOW_START.year + YEARS_COUNT - 1, 12, 31)

LAKEHOUSE  = "/lakehouse/default"                  # lh_source must be the default Lakehouse
GEN_DIR    = f"{LAKEHOUSE}/Files/_generator"       # the zipped generator is kept here
DATA_DIR   = f"{LAKEHOUSE}/Files/contoso"
STATE_FILE = f"{DATA_DIR}/_state.json"
WORK_DIR   = "/tmp/contoso_work"                   # local disk of the notebook node

TABLES       = ["customer", "product", "store", "date", "currencyexchange", "orders", "orderrows", "sales"]
DAILY_TABLES = ["orders", "orderrows", "sales", "currencyexchange"]   # what a new day adds

# %% [markdown]
# ## 1 · Decide what to generate

# %%
assert os.path.isdir(f"{LAKEHOUSE}/Files"), "No default Lakehouse. Pin lh_source in the Lakehouse explorer, then restart the session."

until = dt.date.fromisoformat(run_until) if run_until else dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)
until = min(until, WINDOW_END)

state = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else None
if state is None:
    if os.path.isdir(f"{DATA_DIR}/initial"):
        raise RuntimeError("Files/contoso/initial exists but _state.json is missing. Delete Files/contoso and run again.")
    mode, cut_from = "initial", WINDOW_START
else:
    last = dt.date.fromisoformat(state["loaded_until"])
    mode, cut_from = "daily", last + dt.timedelta(days=1)

if cut_from > until:
    # Not an error: exit() stops the notebook here and shows this message (it replaces the cell output)
    notebookutils.notebook.exit(f"Nothing to do: data is already loaded up to {state['loaded_until']}.")

print(f"Mode: {mode} · orders from {cut_from} to {until}")

# %% [markdown]
# ## 2 · Get the generator (zipped) into the Lakehouse, then unzip it locally

# %%
os.makedirs(GEN_DIR, exist_ok=True)
zip_in_lakehouse = f"{GEN_DIR}/DatabaseGenerator.linuxx64.zip"
if not os.path.exists(zip_in_lakehouse):
    print("Downloading the generator (~30 MB)...")
    urllib.request.urlretrieve(GENERATOR_URL, zip_in_lakehouse)

shutil.rmtree(WORK_DIR, ignore_errors=True)
os.makedirs(f"{WORK_DIR}/out"); os.makedirs(f"{WORK_DIR}/cache", exist_ok=True)
with zipfile.ZipFile(zip_in_lakehouse) as z:
    z.extractall(f"{WORK_DIR}/bin")
exe = f"{WORK_DIR}/bin/DatabaseGenerator"
os.chmod(exe, 0o755)           # zip files don't keep the "executable" flag
print(sorted(os.listdir(f"{WORK_DIR}/bin")))

# %% [markdown]
# ## 3 · Run the generator → CSV files on local disk

# %%
cmd = [exe, "config.json", "data.xlsx", f"{WORK_DIR}/out", f"{WORK_DIR}/cache",
       "param:OutputFormat=CSV",
       f"param:OrdersCount={ORDERS_COUNT}",
       f"param:CustomerPercentage={CUSTOMER_PERCENTAGE}",
       f"param:StartDT={WINDOW_START}",
       f"param:YearsCount={YEARS_COUNT}",
       f"param:CutDateBefore={cut_from}",
       f"param:CutDateAfter={until}"]
# First run also downloads ~470 MB of static files (fake customers, exchange rates) into the cache.
run = subprocess.run(cmd, cwd=f"{WORK_DIR}/bin", capture_output=True, text=True)
summary = [l for l in run.stdout.splitlines() if "> Orders" in l or "> OrdersRows" in l or "THE END" in l]
print("\n".join(summary) or run.stdout[-3000:])
if run.returncode != 0:
    raise RuntimeError(f"Generator failed (exit {run.returncode}):\n{run.stdout[-3000:]}\n{run.stderr[-3000:]}")

# %% [markdown]
# ## 4 · Write the CSV files to `lh_source`

# %%
import duckdb   # preinstalled in Fabric Python notebooks (used for the counts)
out = f"{WORK_DIR}/out"
written = {}

if mode == "initial":
    target = f"{DATA_DIR}/initial"
    os.makedirs(target, exist_ok=True)
    for t in TABLES:
        shutil.copyfile(f"{out}/{t}.csv", f"{target}/{t}.csv")
    for t in ["orders", "orderrows"]:
        written[t] = duckdb.sql(f"select count(*) from read_csv('{target}/{t}.csv')").fetchall()[0][0]
else:
    # One folder per order date, like a source system that drops files every day.
    # Lines are copied exactly as the generator wrote them (same format as the initial load).
    from collections import defaultdict
    def split_by_day(table, date_col=None, keys_by_day=None):
        by_day = defaultdict(list)
        with open(f"{out}/{table}.csv", encoding="utf-8") as f:
            header = f.readline()
            cols = header.strip().split(",")
            for line in f:
                v = line.split(",")          # these four tables have no text with commas
                if date_col:
                    by_day[v[cols.index(date_col)]].append(line)
                else:                        # orderrows has no date: find its order's date
                    by_day[keys_by_day[v[cols.index("OrderKey")]]].append(line)
        return header, by_day
    h_o, orders_by_day = split_by_day("orders", "OrderDate")
    order_day = {line.split(",")[0]: d for d, lines in orders_by_day.items() for line in lines}
    parts = {"orders": (h_o, orders_by_day),
             "orderrows": split_by_day("orderrows", keys_by_day=order_day),
             "sales": split_by_day("sales", "OrderDate"),
             "currencyexchange": split_by_day("currencyexchange", "Date")}
    days = sorted(orders_by_day)
    for d in days:
        folder = f"{DATA_DIR}/daily/{d}"
        os.makedirs(folder, exist_ok=True)
        for t in DAILY_TABLES:
            header, by_day = parts[t]
            with open(f"{folder}/{t}.csv", "w", encoding="utf-8", newline="") as f:
                f.write(header); f.writelines(by_day.get(d, []))
    written["orders"]    = sum(len(v) for v in orders_by_day.values())
    written["orderrows"] = sum(len(v) for v in parts["orderrows"][1].values())
    written["days"]      = len(days)

print(mode, written)

# %% [markdown]
# ## 5 · Save the state and check the counts

# %%
runs = (state or {}).get("runs", [])
runs.append({"mode": mode, "from": str(cut_from), "until": str(until),
             "orders": written["orders"], "orderrows": written["orderrows"],
             "at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")})
new_state = {"generator_settings": {"OrdersCount": ORDERS_COUNT, "CustomerPercentage": CUSTOMER_PERCENTAGE,
                                    "StartDT": str(WINDOW_START), "YearsCount": YEARS_COUNT},
             "loaded_until": str(until), "runs": runs}
with open(STATE_FILE, "w") as f:
    json.dump(new_state, f, indent=2)

total_orders = sum(r["orders"] for r in runs)
total_rows   = sum(r["orderrows"] for r in runs)
print(f"Loaded up to {until}: {total_orders:,} orders · {total_rows:,} order rows in total")
print("Compare with expected_counts.csv in the course repo (sum of the days up to the same date).")
shutil.rmtree(WORK_DIR, ignore_errors=True)
