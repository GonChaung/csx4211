# CSX4211/ITX4211 Lab 3: Your own database in the cloud

**Week 3 · Saturday 28 November 2026**

Today you:

1. make a PostgreSQL database in AWS,
2. put one week of food orders in it,
3. ask it questions with SQL,
4. use it from GitHub Codespaces,
5. delete it.

The data comes from **CSX Eats**, a made-up food-delivery app in Bangkok. It has 8 tables:

![The 8 tables of CSX Eats](https://raw.githubusercontent.com/charnsak/csx4211/main/labs/week03/csx_eats_er_diagram.png)

> **Money:** the database costs about 2 US cents an hour from your $50 Learner Lab budget. Step 15 deletes it. **Do not skip step 15.**

> **Hand in:** the **CSX4211/ITX4211 Lab 3 check** in MS Teams by **Monday 30 November, 23:59**: your **6 answers** (marked **Write down**) and **3 screenshots**.

---

### 1. Start AWS

Go to https://awsacademy.instructure.com/login/canvas → **AWS Academy Learner Lab** → **Modules** → **Launch AWS Academy Learner Lab**.

Click **Start Lab**. Wait for the green dot. Click **AWS**. At the top right, the Region must be **N. Virginia**.

### 2. Create the database

Search **RDS** → **Aurora and RDS** → **Databases** → the small arrow next to **Create database** → **Full configuration**.

Change only these settings. Keep everything else.

| Setting | Choose |
|---|---|
| Engine type | **PostgreSQL** |
| Templates | **Free tier** |
| DB instance identifier | `csx-eats` |
| Master password | your own password: 8 or more characters, no `/` `'` `"` `@`. **Write it down.** |
| Additional storage configuration → Enable storage autoscaling | **untick** |
| Public access | **Yes** |
| VPC security group | **Create new**, name `csx-eats-sg` |
| Additional configuration → Enable automated backup | **untick** |

Click **Create database** at the bottom. It takes about 10 minutes. Go on with step 3.

### 3. Open CloudShell and make the data

Click the **CloudShell** icon `>_` at the top of the AWS console. A terminal opens. Type:

```bash
git clone https://github.com/charnsak/csx4211
cd csx4211
python3 labs/week03/make_data.py
```

You should see `[make_data] done`.

### 4. Find the address of CloudShell

```bash
curl -s https://checkip.amazonaws.com
```

Write this number on paper, for example `3.91.20.15`. You need it in step 5.

### 5. Open the firewall for CloudShell

1. **Databases** → **csx-eats** → tab **Connectivity & security**.
2. Scroll down to **Security group rules**. Click **csx-eats-sg**. A new tab opens. Click the **Security group ID**.
3. **Edit inbound rules** → **Add rule**. Type: **PostgreSQL**. Source: your number and `/32`, for example `3.91.20.15/32`.
4. Click **Save rules**.

### 6. Wait until the database is ready

**Databases** → click refresh until **csx-eats** is **Available**.

**Screenshot 1:** this page with **Available** and your name at the top right.

Then copy the address of the database: on the **csx-eats** page, under **Connect using**, choose **Endpoints** and copy the **Endpoint**. It ends with `rds.amazonaws.com`.

### 7. Connect

In CloudShell, type this and put your endpoint in place of `PASTE-YOUR-ENDPOINT`:

```bash
psql -h PASTE-YOUR-ENDPOINT -U postgres
```

Type your password and press Enter. You do not see the letters while you type. A `WARNING` about versions is OK. You should see `postgres=>`.

### 8. Make the tables and load the data

```sql
\i labs/week03/sql/1_schema.sql
\i labs/week03/sql/2_load.sql
```

At the end you see the 8 tables and their number of rows.

**Write down 1:** the number of rows in `orders`.

**Screenshot 2:** this list of tables and rows.

### 9. Look at the data

```sql
\dt
SELECT * FROM orders LIMIT 5;
```

`\dt` lists the tables. `LIMIT 5` shows only 5 rows. When you paste many lines, CloudShell asks first: click **Paste**.

### 10. Find one order (WHERE)

```sql
SELECT * FROM orders WHERE order_id = 104204;
SELECT * FROM payments WHERE order_id = 104204;
```

**Write down 2:** how much was paid for order 104204 (`amount_thb`)?

### 11. Join tables (JOIN)

An order keeps only numbers, such as `customer_id` and `restaurant_id`. JOIN finds the names.

```sql
SELECT o.order_id, c.full_name AS customer, r.name AS restaurant
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN restaurants r ON r.restaurant_id = o.restaurant_id
WHERE o.order_id = 104204;
```

**Write down 3:** the restaurant of order 104204.

### 12. Count by group (GROUP BY)

Orders per day:

```sql
SELECT ordered_at::date AS day, count(*) AS orders
FROM orders
GROUP BY day
ORDER BY day;
```

**Write down 4:** the day with the most orders.

The 3 busiest hours:

```sql
SELECT extract(hour FROM ordered_at) AS hour, count(*) AS orders
FROM orders
GROUP BY hour
ORDER BY orders DESC
LIMIT 3;
```

**Write down 5:** the busiest hour.

### 13. Put it all together

The 3 restaurants in Bang Rak that earned the most:

```sql
SELECT r.name, sum(p.amount_thb) AS revenue_thb
FROM payments p
JOIN orders o ON o.order_id = p.order_id
JOIN restaurants r ON r.restaurant_id = o.restaurant_id
JOIN districts d ON d.district_id = r.district_id
WHERE d.name = 'Bang Rak'
GROUP BY r.restaurant_id, r.name
ORDER BY revenue_thb DESC
LIMIT 3;
```

**Write down 6:** the top restaurant in Bang Rak.

Now try your own district: change `'Bang Rak'`. `SELECT name FROM districts;` shows all 50.

### 14. Connect from GitHub Codespaces

Your database is in the cloud, so your codespace can use it too.

Go to https://github.com/codespaces and open **the same codespace** as in Lab 1 and Lab 2. No codespace yet? Go to https://github.com/charnsak/csx4211 → **Code** → **Codespaces** → **Create codespace on main**.

In the codespace terminal, find its address:

```bash
curl -s https://checkip.amazonaws.com
```

Add this number to the firewall, as in step 5: **csx-eats-sg** → **Edit inbound rules** → **Add rule**. Type: **PostgreSQL**. Source: the codespace number and `/32`. Keep the CloudShell rule. Click **Save rules**.

In the codespace terminal, install psql and connect. Put your endpoint in place of `PASTE-YOUR-ENDPOINT`:

```bash
sudo apt-get update -qq
sudo apt-get install -y -qq postgresql-client
psql -h PASTE-YOUR-ENDPOINT -U postgres -c "SELECT count(*) FROM orders;"
```

Type your password. You see the same number as in Write down 1: the same database, from another computer.

### 15. Delete the database (do not skip)

1. In CloudShell, type `\q` to leave psql.
2. **Databases** → **csx-eats** → **Actions** → **Delete**.
3. **Untick** Create final snapshot. **Tick** "I acknowledge…". Type `delete me`. Click **Delete**.

**Screenshot 3:** the Databases list with **csx-eats** in the status **Deleting**, and your name at the top right.

4. On the Learner Lab page, click **End Lab**.
5. Stop your codespace: https://github.com/codespaces → **…** → **Stop codespace**.

---

## Hand in

Teams → Assignments → **CSX4211/ITX4211 Lab 3 check**: your 6 answers and 3 screenshots. Due **Monday 30 November, 23:59**.

Screenshot keys: Windows **Win + PrtScn**, Mac **Cmd + Shift + 3**.

## If something goes wrong

| You see | Do this |
|---|---|
| psql waits a long time, then `timeout` | Do steps 4 and 5 again (in the codespace: step 14). The address may be new. |
| `psql: command not found` in the codespace | Run the two `sudo apt-get` lines of step 14. |
| `password authentication failed` | Wrong password. Do step 7 again. |
| `No such file or directory` | Type `\q`, then `cd ~/csx4211`, then do step 7 again. |
| `relation "orders" does not exist` | Do step 8 again. |
| `destination path 'csx4211' already exists` | Type `cd csx4211` and `git pull`, then go on. |
| CloudShell closed or restarted | Type `cd ~/csx4211`, then do step 7 again. |
| No AWS Academy account, or AWS does not work | Tell the instructor and work with a partner today. |

**No class on Saturday 5 December.** Next class: Saturday 12 December.
