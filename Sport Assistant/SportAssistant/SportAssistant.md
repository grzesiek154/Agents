# ToDo:

* [X] Work on the update flow
* [X] Wyh the create/update scenari was not tirgerre but the old one "Create" was
* [X] why the create flow was not completed?
* [X] work on the iteratior from "create" root
* [X] why last update record is executed 3 times?
* [X] read about datastructures in make https://www.theaiautomators.com/understanding-bundles-arrays-and-collections-in-makecom/

# Current App Flow

Automate creation and updates of training-related data (gym, boxing, bike) using a custom GPT interface, routed through Make.com, and stored in Airtable.

---


# 🧩 Sport Assistant – System Architecture Summary

This document outlines the structure and flow of your **Sport Assistant** automation, combining **Airtable**, **Make.com**, and a **custom GPT** agent.

---

## 📦 Airtable Database Structure

### 1. Training Sessions Table

| Field Name     | Type             | Description                       |
| -------------- | ---------------- | --------------------------------- |
| `Name`       | Single line text | Unique identifier for the session |
| `Date`       | Date             | Training session date (required)  |
| `Sport Type` | Single select    | Gym, Boxing, Bike                 |
| `Category`   | Single select    | Push, Pull, Cardio, etc.          |
| `Notes`      | Long text        | Optional notes                    |

---

### 2. Exercises Table

| Field Name     | Type             | Description                          |
| -------------- | ---------------- | ------------------------------------ |
| `Name`       | Single line text | Exercise name (used as unique ID)    |
| `Category`   | Single select    | Strength, Conditioning, Cardio, etc. |
| `Sport Type` | Single select    | Gym, Boxing, Bike                    |

---

### 3. Training Logs Table

| Field Name         | Type          | Description                        |
| ------------------ | ------------- | ---------------------------------- |
| `Training`       | Linked Record | Links to Training Sessions         |
| `Exercise`       | Linked Record | Links to Exercises                 |
| `Sets`           | Number        | Number of sets                     |
| `Reps`           | Number        | Number of repetitions              |
| `Weight (kg)`    | Number        | Used for strength-based exercises  |
| `Duration (min)` | Number        | For cardio or time-based exercises |
| `Distance (km)`  | Number        | For bike/cycling distance          |
| `Intensity`      | Single select | Low, Medium, High                  |
| `Notes`          | Long text     | Optional comments or observations  |

---

## 🔁 Make.com – Automation Flow

### Webhook Entry Point

- Unified webhook handles both:
  - `mode: "create"` → For new training entries
  - `mode: "update"` → For modifying existing records

---

### 🆕 Create Flow (`mode: create`)

1. Receive `training_nazwa`, `data`, `sport_type`, etc.
2. Create a record in **Training Sessions**
3. For each item in `training_logs`:
   - Search or create the **Exercise**
   - Create a **Training Log**, linking Exercise and Session

---

### 🔁 Update Flow (`mode: update`)

1. Input includes:

   - `training_date`
   - `training_nazwa` (optional)
   - `exercise_name`
   - `updates[]`: array of `{ field, value }` items
2. Lookup the `Training Session`
3. Lookup the relevant `Training Log` using:
4. ```
   AND(
   {Training} = recXXXXXXXXX,
   {Exercise Name} = "..."
   )
   ```

4. Iterate over the `updates[]` array:

- Each field is conditionally mapped:
  ```
  {{if(field = "reps"; value; null)}}
  ```
- Only mapped values are passed to Airtable

---

## 🤖 GPT Agent Integration

- Custom GPT has one unified action schema
- Accepts full payload like:

```json
{
 "mode": "update",
 "update_data": { ... }
}
```



* GPT assists with:
  * Creating new workouts
  * Updating specific training logs
  * Context-aware logic via date/name lookups

---

## ✅ Design Conventions

| Aspect              | Convention                                             |
| ------------------- | ------------------------------------------------------ |
| Record Lookup       | `training_date`+`training_nazwa`                   |
| Exercise Matching   | Based on `exercise_name`                             |
| Update Mode Control | Via `mode: "update"`or `"create"`                  |
| Dynamic Field Logic | Use conditional `if(field = ..., value, null)`       |
| API Call Efficiency | Use aggregators to merge update fields into one object |
