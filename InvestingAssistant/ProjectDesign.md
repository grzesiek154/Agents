
1. Start the conversation

* Start the conversation in the Slack UI.
  * Use an OpenAI model to extract the JSON needed for further processing. For now extract these values:
    * isAirtableActionRequired (boolean)
    * airtableActionType (string)
    * isCasualConversation (boolean)
  * If `isAirtableActionRequired` is true:
    * Validate the provided data against the JSON schema for the given `airtableActionType`.
    * If any required fields are missing or invalid, reply to the user explaining which fields are missing/incorrect and request them.
    * **Store and track user-provided data:** When asking for missing fields, store valid data already collected (e.g., in a Make Data Store or Airtable) using the session identifier (Slack thread ID or user ID). When the user provides new values later, merge them with previously stored data, re‑validate the combined record, and continue requesting only the remaining missing fields until all required information is gathered.

2. Retrieve missing data (API or web scraping)

* For any missing fields, retrieve values using a stock-data API or by web scraping.
* Implement source priority (preferred APIs first, then fallbacks), caching, and rate-limit handling.

3. Consolidate and execute Airtable action

* Collect and normalize all investor information required for the action.
* Execute the specified Airtable action (create/update/delete) according to `airtableActionType`.
* Record audit metadata (timestamp, who/what input, action result). - optional
* On failure, use retry/fallback logic and notify an ops channel or responsible owner.
