# CSX4211/ITX4211 Lab 4: A NoSQL database in the cloud

**Lesson 4 · Saturday 19 December 2026**

Today you:

1. make a NoSQL table in Amazon DynamoDB,
2. put 300 customer reviews in it,
3. read it the way the app does,
4. copy the reviews out and flatten them, the way a data engineer does,
5. delete it.

The data comes from **CSX Eats**, the same made-up food-delivery app as in Lab 3. Each review is a document (JSON). Reviews do not all have the same fields: some have photos, some have the customer inside the review, some have no text. Reviews **9001** and **9002** are the two reviews from the slides. On the slides the key was called `_id` (the MongoDB name); in DynamoDB we call it `review_id`.

> **Money:** this lab costs less than 1 US cent from your Learner Lab budget. Step 12 deletes the table anyway.

> **Hand in:** the **CSX4211/ITX4211 Lab 4 check** in MS Teams by **Friday 25 December, 23:59**: your **6 answers** (marked **Write down**) and **3 screenshots**.

---

### 1. Start AWS

Go to https://awsacademy.instructure.com/login/canvas → **AWS Academy Learner Lab** → **Modules** → **Launch AWS Academy Learner Lab**.

Click **Start Lab**. Wait for the green dot. Click **AWS**. At the top right, the Region must be **N. Virginia**.

### 2. Create the table

Search **DynamoDB** → **Tables** → **Create table**.

Change only these settings. Keep everything else.

| Setting | Choose |
|---|---|
| Table name | `csx-eats-reviews` |
| Partition key | `review_id`, type **Number** |
| Table settings | keep **Default settings** |

Under **Default table settings**, check that **Capacity mode** is **On-demand**: you pay only for the reads and writes you make.

Click **Create table** at the bottom. Wait until the status is **Active** (about 1 minute).

**Screenshot 1:** the Tables page with **csx-eats-reviews** **Active** and your name at the top right.

### 3. Open CloudShell and get the lab files

Click the **CloudShell** icon `>_` at the top of the AWS console. The first time, a **Welcome to AWS CloudShell** box opens: click **Close**. Wait for the `$` prompt.

Did Lab 3 in this CloudShell? Type:

```bash
cd ~/csx4211
git pull
```

New CloudShell (no `csx4211` folder)? Type:

```bash
git clone https://github.com/charnsak/csx4211
cd csx4211
```

Then type this line. It makes the AWS answers print straight to the screen:

```bash
export AWS_PAGER=""
```

### 4. Put the reviews in the table

```bash
python3 labs/week04/load_reviews.py
```

You should see `[load_reviews] put 300 reviews into csx-eats-reviews`.

### 5. Look at the reviews

In the AWS console: **DynamoDB** → **Tables** → **csx-eats-reviews** → **Explore table items**. The page shows the first 50 reviews, in no order.

To open review **9001**: choose **Query**, type `9001` in **Value**, click **Run**, then click **9001**. Do not save anything: click **Cancel** at the bottom. Do the same for review **9002**.

One table, different fields: 9001 has text and photos; 9002 has no text but has a `customer` inside it (an object inside the review). This is a **document** database.

Count the reviews in CloudShell:

```bash
aws dynamodb scan --table-name csx-eats-reviews --select COUNT
```

`Count` is the number of reviews: 300. (The **Item count** on the table page is updated only every few hours, so it can still say 0.)

### 6. Read one review by its key (key-value)

```bash
aws dynamodb get-item --table-name csx-eats-reviews --key '{"review_id": {"N": "9150"}}'
```

DynamoDB finds the review by its key without reading the other 299. In the answer, `"N"` means a number, `"S"` a string (text), `"L"` a list and `"M"` a map (an object inside the review).

**Write down 1:** how many stars did review 9150 give?

### 7. Write the same key again (upsert)

The customer changed review 9150. The new version is in a file. Put it in the table, then count again:

```bash
aws dynamodb put-item --table-name csx-eats-reviews --item file://labs/week04/review_9150_v2.json
aws dynamodb scan --table-name csx-eats-reviews --select COUNT
```

`put-item` prints nothing: that means OK.

**Write down 2:** the number of reviews now (`Count`).

Why: the key 9150 was already in the table, so DynamoDB replaced the old review instead of adding a second one. Run the line of step 6 again: now you see 4 stars.

### 8. Different fields, different types (schema-on-read)

Reviews with photos:

```bash
aws dynamodb scan --table-name csx-eats-reviews --select COUNT --filter-expression "attribute_exists(photos)"
```

**Write down 3:** how many reviews have photos (`Count`)?

An old version of the app saved the stars as text (`"4"`) instead of a number (`4`). Find those reviews:

```bash
aws dynamodb scan --table-name csx-eats-reviews --select COUNT --filter-expression "attribute_type(stars, :t)" --expression-attribute-values '{":t": {"S": "S"}}'
```

**Write down 4:** how many reviews keep their stars as text?

DynamoDB accepted both kinds: it checks only the key. Whoever reads the data must cope with the types: **schema-on-read**.

Look at `ScannedCount`: 300 both times. A filter still reads the whole table.

### 9. A fresh read costs more (consistency)

Read review 9150 twice. The second line adds `--consistent-read`.

```bash
aws dynamodb get-item --table-name csx-eats-reviews --key '{"review_id": {"N": "9150"}}' --return-consumed-capacity TOTAL
aws dynamodb get-item --table-name csx-eats-reviews --key '{"review_id": {"N": "9150"}}' --return-consumed-capacity TOTAL --consistent-read
```

Look at `CapacityUnits` at the end of each answer.

- The first read is **eventually consistent**: it is cheaper, but for a moment it can give an old value.
- The second read is **strongly consistent**: it always gives the latest value.

**Write down 5:** the `CapacityUnits` of the second read (`--consistent-read`).

### 10. Copy all reviews out (full extraction)

```bash
python3 labs/week04/export_reviews.py
```

You should see `[export_reviews] 300 reviews, 1 page(s) -> reviews_export.jsonl`. The file has one review per line. This is the first job of a pipeline: extract.

### 11. Flatten the reviews with DuckDB

Install DuckDB in CloudShell and start it:

```bash
curl https://install.duckdb.org | DUCKDB_VERSION=1.5.6 bash
~/.duckdb/cli/1.5.6/duckdb
```

You see the prompt `memory D`. Load the file and look at the columns:

```sql
CREATE TABLE reviews AS SELECT * FROM read_json_auto('reviews_export.jsonl');
DESCRIBE reviews;
```

`customer` is a `STRUCT` (an object inside), `dishes` is a list (`VARCHAR[]`), and `stars` is `JSON`: DuckDB found numbers and text, so it could not choose one type.

Flatten review 9002, as on the slides:

```sql
SELECT review_id, stars, customer.district AS customer_district, unnest(dishes) AS dish
FROM reviews
WHERE review_id = 9002;
```

The object became a column (`customer_district`), and the list became one row per dish.

Now flatten all reviews and count the rows:

```sql
SELECT count(*) AS rows
FROM (SELECT review_id, unnest(dishes) AS dish FROM reviews);
```

**Write down 6:** the number of rows.

**Screenshot 2:** the review 9002 table and the count.

Try: `SELECT avg(stars) FROM reviews;` gives an error. `SELECT round(avg(stars::INTEGER), 2) FROM reviews;` works: you, the reader, chose the type.

Type `.quit` to leave DuckDB.

### 12. Delete the table (do not skip)

```bash
aws dynamodb delete-table --table-name csx-eats-reviews --query TableDescription.TableStatus
```

You see `"DELETING"`.

**Screenshot 3:** CloudShell with `"DELETING"` and your name at the top right.

On the Learner Lab page, click **End Lab**.

---

## Hand in

Teams → Assignments → **CSX4211/ITX4211 Lab 4 check**: your 6 answers and 3 screenshots. Due **Friday 25 December, 23:59**.

Screenshot keys: Windows **Win + PrtScn**, Mac **Cmd + Shift + 3**.

## If something goes wrong

| You see | Do this |
|---|---|
| `ResourceNotFoundException` | The table is not there or not **Active** yet. Do step 2 and wait for **Active**. The name must be `csx-eats-reviews`. |
| `ExpiredToken` or `AccessDenied` | The lab session ended. Click **Start Lab** and **AWS** again, then open CloudShell again. |
| `No such file or directory` | Type `cd ~/csx4211` and `git pull`, then try again. |
| `destination path 'csx4211' already exists` | Type `cd csx4211` and `git pull`, then go on. |
| The answer stops with `:` or `(END)` at the bottom | Press **q**. Type `export AWS_PAGER=""`, then run the line again. |
| `Error parsing parameter` | Copy the whole line again, with the `'` quotes. |
| `duckdb: command not found` | Type the full path: `~/.duckdb/cli/1.5.6/duckdb` |
| `Table with name reviews does not exist` | You left DuckDB. Type the `CREATE TABLE` line of step 11 again. |
| No AWS Academy account, or AWS does not work | Tell the instructor and work with a partner today. |

Next class: **Saturday 26 December** (Lesson 5: data processing fundamentals).
