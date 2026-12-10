# 0.4 — The Contoso dataset and the project architecture we'll build

`nb_generate_contoso` is a **Fabric Python notebook** that plays Contoso's **source system**. It runs SQLBI's [Contoso Data Generator V2](https://github.com/sql-bi/Contoso-Data-Generator-V2) (Linux build) with fixed settings and writes CSV files into the `lh_source` Lakehouse:

- **First run:** everything up to yesterday (about 1M orders, 2.4M order lines) → `Files/contoso/initial/`
- **Every later run:** only the new days, one folder per day → `Files/contoso/daily/<YYYY-MM-DD>/`
- **Same-day re-run:** stops with "Nothing to do". That's not an error.

| File | What it is |
|---|---|
| `nb_generate_contoso.ipynb` | The notebook to import into Fabric |
| `nb_generate_contoso.py` | The same code as a script, for reading on GitHub |
| `expected_counts.csv` | Orders and order rows per day, with running totals (2017-01-01 → 2028-12-31) |
| `diagrams/contoso-source-tables-er.drawio` | The eight source tables and how they relate |
| `diagrams/architecture-source-to-report.drawio` | What the course builds: source → Bronze → Silver → Gold → semantic model → report |

## Run it

1. **Workspace:** create a new workspace **`WS_Source`** on your trial or F2 capacity. It plays a system *outside* our project; everything we build later lives in `Course-Dev` and copies from here.
   ⚙️ Tenant setting `Create workspaces` must be on.
2. **Lakehouse:** in `WS_Source` → `New item` → `Lakehouse` → name it **`lh_source`**. (Underscore, not a hyphen.)
   ⚙️ Tenant setting `Users can create Fabric items` must be on.
3. **Import:** in `WS_Source` → `Import` → `Notebook` → `From this computer` → upload `nb_generate_contoso.ipynb`.
4. **Python, not PySpark:** open the notebook and check the language on the `Home` tab is **Python**. The generator is one single-node program: Spark would only add cost.
5. **Attach the Lakehouse:** in the Lakehouse explorer, add a Lakehouse → `From OneLake catalog` → pick **`lh_source`**.
   ⚠️ `lh_source` appears **twice** in the list: the Lakehouse and its SQL analytics endpoint have the same name. Pick the one with the **Lakehouse** icon (hover over it, or filter by Lakehouse).
   Check that `lh_source` has the **pin**: the notebook writes to the *default* Lakehouse.
6. **`Run all`.** The first run takes a few minutes. Optional: set `run_until` in the parameter cell to an earlier date (e.g. three days ago), then run again with it empty to see the daily folders appear.

Don't change the **Fixed settings** cell: those settings are what make everyone's data identical.

## What it writes

```text
lh_source/Files/
├─ _generator/DatabaseGenerator.linuxx64.zip    the generator, downloaded once
└─ contoso/
   ├─ _state.json                               loaded_until + one entry per run
   ├─ initial/   customer · product · store · date · currencyexchange · orders · orderrows · sales (.csv)
   └─ daily/<YYYY-MM-DD>/   orders · orderrows · sales · currencyexchange (.csv)
```

## Check your counts

Open `expected_counts.csv`, find the row for your `loaded_until` date (in `_state.json`), and compare `orders_total` and `order_rows_total` with the notebook's last line. They must match exactly.

Example: loaded up to 2026-12-01 → **1,011,834 orders · 2,423,632 order rows**.

## Good to know about the data

| Fact | Why it matters later |
|---|---|
| One row in `orders` = one order; one row in `orderrows` = one line of an order (`OrderKey` + `LineNumber`) | The **grain** of each table drives every model we build |
| `sales` = `orders` joined with `orderrows`, already flattened | Module 2 decides which shape we land in Bronze |
| `StoreKey` **999999** = the Online store (about half the orders) | Filters and the store dimension |
| `DeliveryDate` can be **after today** (open orders) | Don't use it as a watermark |
| Money is in **USD**; `currencyexchange` converts to the order's currency | Reports in other currencies |
| The data is clean (no broken keys or duplicates) | We'll damage a copy on purpose when we practise cleaning |

## If something goes wrong

| Symptom | Fix |
|---|---|
| `No default Lakehouse. Pin lh_source…` | Attach `lh_source`, make sure it has the pin, restart the session |
| Errors after attaching, or files not where you expect | You attached the **SQL analytics endpoint** or another Lakehouse is the default: remove it, attach the `lh_source` Lakehouse, pin it |
| The session starts on Spark and burns CUs | The notebook language is PySpark: switch to **Python** |
| "Nothing to do: data is already loaded up to …" | Not an error: today's data is already there |
| Your counts don't match | A fixed setting was changed: restore it, delete `Files/contoso`, run again |
| The generator download fails | Your tenant blocks outbound downloads from notebooks (common in company tenants): use your own course tenant (lesson 0.2) |
| F2: the session doesn't start | The capacity is paused: resume it in the Azure portal |

## Start again

Delete `Files/contoso` in `lh_source` and run the notebook again. Keep `Files/_generator`: it saves a download.

F2 users: **pause** the capacity when you're done. The files stay (storage is still billed); compute stops.

## Microsoft Learn

- [Use the Python experience in notebooks](https://learn.microsoft.com/fabric/data-engineering/using-python-experience-on-notebook)
- [How to use Microsoft Fabric notebooks](https://learn.microsoft.com/fabric/data-engineering/how-to-use-notebook) (import, attach and pin a Lakehouse)
- [Load data with a notebook](https://learn.microsoft.com/fabric/data-engineering/lakehouse-notebook-load-data) (the `/lakehouse/default` mount)
- [Create a lakehouse](https://learn.microsoft.com/fabric/data-engineering/create-lakehouse)

Data: Contoso Data Generator V2 by SQLBI (MIT licence). Synthetic data, no real company.
