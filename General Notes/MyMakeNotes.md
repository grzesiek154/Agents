# 🔁 Iterator vs 🧱 Aggregator in Make.com

Understanding when to use **Iterator** or **Aggregator** is crucial for efficient data processing and automation design in Make.com.

---

## 🔍 Core Differences

| Feature               | Iterator                                       | Aggregator                                |
| --------------------- | ---------------------------------------------- | ----------------------------------------- |
| **Input**       | Array                                          | Multiple items or bundles                 |
| **Output**      | One item per bundle                            | One combined object/collection            |
| **Typical Use** | Per-item processing (e.g., 1 update per field) | Merge values into one update payload      |
| **Execution**   | One cycle per item                             | One total execution                       |
| **Example**     | Looping through `updates[]`                  | Combining `updates[]` into a single map |
| **Good For**    | Notifications, conditional routes              | Airtable batch updates, summaries         |

---

## 🔁 Iterator

### ✅ What It Does

- Takes an **array** and splits it into **separate bundles**, one per item.
- Each item is processed **independently**.

### 🧪 Practical Example

**Input:**

```json
"updates": [
  { "field": "reps", "value": 10 },
  { "field": "notes", "value": "felt strong" }
]
```

**Output:**

* Bundle 1 → `{ "field": "reps", "value": 10 }`
* Bundle 2 → `{ "field": "notes", "value": "felt strong" }`

### 🧠 Use Iterator When:

* You want to **loop through** each item in an array.
* You want to perform **one action per item** (e.g., update a record field per entry).
* You need to **route logic** based on specific field types.

---

## 🧱 Aggregator

### ✅ What It Does

* Collects **multiple bundles** and combines them into a  **single object or array** .
* Perfect for batch updates or bulk record creation.

### 🧪 Practical Example

**Input:**

Same as above.

**Output after Aggregation:**

```
`{
  "reps":10,
  "notes":"felt strong"
}`
```

### 🧠 Use Aggregator When:

* You want to  **combine multiple fields into one update** .
* You need to  **reduce the number of operations** , like performing one API call for several fields.
* You're building a **merged object** for a downstream module like Airtable or Google Sheets.

---

## 🧠 Summary

* Use **Iterator** when you need  **one execution per array item** .
* Use **Aggregator** when you need to **combine data into a single structure** before processing.

---

## ✅ Final Recommendations

| Use Case                                 | Best Choice |
| ---------------------------------------- | ----------- |
| Updating Airtable field by field         | Iterator    |
| Performing one update with all changes   | Aggregator  |
| Sending alerts for each update           | Iterator    |
| Preparing merged object for one API call | Aggregator  |

# Make Data Structures

---

## 🔹 1. **Bundles** – The Core Unit in Make

* A **bundle** is the smallest unit processed in Make.
* Each record (e.g., one row from a Google Sheet) becomes a separate bundle.
* **Use case** : When sending personalized emails, each row in a spreadsheet (name, email, order) is a separate bundle = one unique email per person.

---

## 🔹 2. **Collections vs Arrays**

### ✅ **Collections**

* A **collection** is a group of **related fields** – like an object or record.
* **Example** : A customer record with `name`, `email`, and `address` is one collection.

### ✅ **Arrays**

* An **array** is a **list of items** (often multiple collections).
* Used for repeatable data, like attachments or tags.
* **Important** : Array indexes in Make start at  **1** , not 0.
* **Example** : An email with 3 attachments would store those in an array. You can use `[1]`, `[2]`, etc., to access each file.

---

## 🔹 3. **Iterators and Aggregators**

### 🔁 **Iterator**

* Breaks an array into  **individual bundles** .
* **Use case** : Split a list of email attachments so each file can be uploaded to Google Drive one by one.

### 🧩 **Aggregator**

* Does the opposite: **combines multiple bundles** into one.
* Useful to summarize, join or group data.
* **Types** :
* **Text Aggregator** – creates a single text block (e.g., for sending a report to Slack).
* **Array Aggregator** – merges multiple bundles into one array.
* **Numeric Aggregator** – sums or averages numbers across bundles.
* **Use cases** :
* Group orders into one invoice (array aggregator).
* Summarize all completed tasks into one message (text aggregator).
* Calculate total sales (numeric aggregator).

---

## 🔹 4. **Using Functions on Arrays**

* Use Make functions like:
  * `map(array; field)` – pulls a specific field from each array element.
  * `join(array; ", ")` – joins values into a single string (e.g., email1, email2, email3).
* **Example** : `join(map(array; email); ", ")` → makes a CSV-style string of emails.

---

## 🔹 5. **JSON & API Integration**

* Bundles often come from APIs as  **JSON objects** .
* JSON fields are turned into collections, and arrays remain arrays.
* **Example** :

```
{
  "name": "Alice",
  "age": 30,
  "hobbies": ["reading", "hiking", "chess"]
}

```

  In Make:

* `"name"` is a field.
* `"hobbies"` is an array – usable with iterators or `map`.
* When calling APIs, you need to structure data correctly using **JSON** – Make makes this easier with mapping tools.

---

## ✅ TL;DR Summary Table

| Concept              | What it is                       | Practical Example                             |
| -------------------- | -------------------------------- | --------------------------------------------- |
| **Bundle**     | One unit of data (record)        | One spreadsheet row → one personalized email |
| **Collection** | Group of related fields          | A client object with name, email, phone       |
| **Array**      | List of items                    | Email attachments, tags, product list         |
| **Iterator**   | Splits array into bundles        | Loop through attachments                      |
| **Aggregator** | Combines bundles into one        | Create one summary message or report          |
| **Functions**  | Transform arrays                 | `map`to extract values,`join`to merge     |
| **JSON**       | API format → turns into bundles | Send or receive structured data               |
