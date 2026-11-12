# How to Import into Draw.io (diagrams.net)

You have **two seamless methods** to import and view the Bloons TD 6 3NF database schema in [Draw.io (diagrams.net)](https://app.diagrams.net/):

---

## Method 1: Open the Pre-Built Diagram File (`btd6_erd.drawio`)

This file is a fully pre-styled, organized ERD diagram containing all 16 tables, primary keys (`+`), foreign keys (`#`), datatypes, constraints, and relational crow's foot connectors.

1. Go to [https://app.diagrams.net/](https://app.diagrams.net/) (or open Draw.io desktop app).
2. Click **Open Existing Diagram** (or **File** &rarr; **Open From** &rarr; **Device**).
3. Select [`btd6_erd.drawio`](btd6_erd.drawio) from this project folder.
4. The complete 16-table ERD diagram will load on the canvas!

---

## Method 2: Use Draw.io's Built-in SQL Importer (`drawio_import_sql.sql`)

Draw.io has a native database importer that parses standard SQL `CREATE TABLE` and `FOREIGN KEY` definitions and automatically draws the entire diagram with crow's foot relationships.

1. Open [https://app.diagrams.net/](https://app.diagrams.net/) and choose **Blank Diagram**.
2. In the top toolbar, click the **`+` (Insert)** button (or navigate in the menu to **Arrange** &rarr; **Insert** &rarr; **Advanced** &rarr; **SQL**).
3. A dialog box titled **"Insert SQL"** will appear.
4. Open [`drawio_import_sql.sql`](drawio_import_sql.sql), copy all of its text, and paste it into the dialog box.
5. Click **Insert**.
6. Draw.io will instantly generate and lay out all 16 normalized tables and their entity relationship connectors!
