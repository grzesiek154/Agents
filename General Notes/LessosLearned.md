# Problem

The operation failed with an error. [422] Value "[rec2Bugt9ljxUckJT]" is not a valid record ID. Could not find record with matching name and we can not create linked records because their primary field is computed

# Solution

There was no issue with the setup itself, I did add a records to aritable with "old" tables schema, then I wanted to add another router condition using the previously added data but with "new" tables scheam. After cleaning all the records, I have run the autoamtion again, and evverything works as expected

---




# 📝 **Lessons Learned — Airtable Update via Make.com (Conditional Field Updates)**

### 🔍 **Problem Faced:**

When updating Airtable records via Make.com with dynamic update instructions (updates[] array), mapping fields conditionally using `if()` and `null` results in unwanted field clearing. Airtable interprets `null` values in updates as  **“clear this field”** , not “ignore it.”

### ✅ **Key Takeaways:**

1. **Conditional mapping to `null` will clear the field in Airtable.**
2. Airtable does **not ignore nulls** if explicitly mapped — they overwrite.
3. **Leaving a field unmapped in Make.com skips updating that field** , but dynamic conditional skipping isn't possible within native Update Record module mappings.
4. **To prevent clearing fields not targeted for update:**
   * Retrieve the current record values beforehand (via Search/Get Record module).
   * In conditional mapping, fallback to **the current field value** if no update is intended.
     * Example: `{{if(field = "reps"; new_value; current_reps_value)}}`
5. This ensures Airtable receives a value (new or existing) and avoids clearing fields.
6. Alternative (advanced) solution: Use HTTP PATCH API directly to send only desired fields.



---



# Lessons Learned: Custom GPTs & Domain Limits

## Key Points

* Custom GPTs can call external actions, but each must be hosted under a **unique domain**.
* You cannot register multiple GPT actions pointing to webhooks under the **same domain** (e.g., `<span>hook.eu2.make.com</span>`). Each action must point to a webhook on a different domain/subdomain.

## Workaround

* Use a custom domain strategy where each Make.com webhook is assigned a unique subdomain.
* Alternatively, consolidate logic within Make.com and expose only the essential endpoints through differently routed domains.

## Tip

* Plan action structure early to accommodate domain constraints.
* Use Make.com as the central processor and abstract complexity from GPT actions.

---
