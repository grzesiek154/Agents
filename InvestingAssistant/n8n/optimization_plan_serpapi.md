# n8n Investment Assistant - Optimization Plan (SerpAPI Version)

## 1. CRITICAL: Remove Built-in Web Search from OpenAI Node

### Current Problem

Your OpenAI Chat Model has built-in web search enabled. This means:

- EVERY user message triggers a search (even "list my stocks")
- You're paying OpenAI's search markup (~$0.01-0.03 per search)
- No control over when searches happen

### Solution

**Step 1:** In OpenAI Chat Model node, remove web search:

```
OpenAI Chat Model node:
├─ model: gpt-4o (keep)
├─ builtInTools:
│   └─ webSearch: DELETE THIS ENTIRE SECTION
└─ options: {}
```

**Step 2:** Add dedicated SerpAPI tool:

```
Add new node: "SerpAPI Search Tool"
├─ Type: @n8n/n8n-nodes-langchain.toolSerpApi
├─ Name: "web_search"
├─ Description: "Search the web for current market prices, company information, or real-time data. ONLY use when:
   - Creating new investment and need current price
   - User explicitly requests web search
   - Need company sector/exchange info
   DO NOT use for listing database records or general questions."
├─ Connect to: AI Agent (ai_tool input)
```

### Impact

- **Before:** 100+ searches/month (uncontrolled)
- **After:** 10-20 searches/month (controlled by AI)
- **Savings:** 80-90% reduction in search costs

---

## 2. Model Cost Optimization

### Current: GPT-4o for Everything

**Cost:** ~$15 per 1M input tokens, ~$60 per 1M output tokens

### Recommendation: Downgrade Most Operations

**Option A: Switch to GPT-4o-mini (Easiest)**

```
In OpenAI Chat Model node:
├─ model: Change "gpt-4o" → "gpt-4o-mini"
```

**Cost:** ~$0.15 input, ~$0.60 output (40-100x cheaper)
**Works for:** 90% of your use cases (CRUD operations, simple queries)

**Option B: Hybrid Routing (Advanced)**
Create two separate workflows:

- Simple operations → GPT-4o-mini
- Complex analysis → GPT-4o

### Impact

- **Savings:** $50-150/month depending on usage
- **Performance:** Minimal difference for database operations

---

## 3. System Prompt Optimization

### Current Issues

- 2,000+ tokens (costs on EVERY message)
- Lots of repetition
- Examples that AI doesn't need

### New Optimized Prompt

See: `/mnt/user-data/outputs/optimized_system_prompt_serpapi.txt`

**Token reduction:** 2,000 → 650 tokens (67% reduction)

### Key Changes

1. Removed verbose examples (AI learns from tool descriptions)
2. Condensed rules into bullets
3. Emphasized cost-consciousness ("Every web search costs money")
4. Clearer DO/DON'T search triggers

### Impact

- **Per conversation savings:** ~1,350 tokens × messages
- **Monthly savings:** ~$2-5 for active usage

---

## 4. Add Missing CRUD Operations

### Currently Missing

You have CREATE, UPDATE, LIST but no DELETE operations.

### Add These Tools

**Tool: delete_stock**

```
New Airtable Tool node:
├─ Name: "delete_stock"
├─ Operation: "Delete"
├─ Base: InvestingAssistant
├─ Table: Stocks
├─ Description: "Delete a stock record by ID. ALWAYS confirm with user before deleting. Example: 'Are you sure you want to delete Apple (AAPL)?'"
```

**Tool: delete_currency**

```
New Airtable Tool node:
├─ Name: "delete_currency"
├─ Operation: "Delete"
├─ Base: InvestingAssistant
├─ Table: Currencies
├─ Description: "Delete a currency position by ID. ALWAYS confirm with user before deleting."
```

**Tool: delete_precious_metal**

```
New Airtable Tool node:
├─ Name: "delete_precious_metal"
├─ Operation: "Delete"
├─ Base: InvestingAssistant
├─ Table: Precious Metals Investments
├─ Description: "Delete a precious metal investment by ID. ALWAYS confirm with user before deleting."
```

### Safety Addition

Update system prompt to add:

```
DELETION SAFETY:
Before deleting any record:
1. Show the record details to user
2. Ask explicit confirmation: "Are you sure you want to delete [Name]? Type 'yes' to confirm."
3. Only delete after confirmed "yes"
```

---

## 5. Improve Tool Descriptions for Better AI Decision-Making

### Problem

AI sometimes uses wrong tool because descriptions are too similar or vague.

### Current vs Optimized

**BEFORE (list_stocks):**

```
"Search and list all stock records. Use this when the user asks about stocks, watchlist items, or invested positions. You can filter by status, sector, or other criteria."
```

**AFTER:**

```
"List stocks from database. Returns: Name, Ticker, Current Price, Shares Owned, Status, Sector, Purchase Price.

Use when user asks:
✓ 'Show my stocks' / 'List my portfolio' / 'What stocks do I own?'
✓ 'Find Apple stock' (to get record ID)
✓ 'Show all tech stocks'

Do NOT use when:
✗ User wants to ADD a stock (use create_stock)
✗ User wants current market price (use web_search)
✗ User wants to UPDATE a stock (use update_stocks after getting ID)"
```

### Apply to All Tools

Each tool should have:

1. **What it returns** (specific fields)
2. **When to use** (3+ concrete examples)
3. **When NOT to use** (common mistakes)

---

## 6. Implement Smart Caching System

### Problem

If user asks "show stocks" twice in 5 minutes, you're querying Airtable twice unnecessarily.

### Solution: Add Cache Layer

**Option A: Simple n8n Variables (Quick)**

```
Add "Set Variable" node before list operations:
├─ Variable name: cache_stocks_list
├─ Value: {{ $json }}
├─ TTL: 5 minutes

Add "Get Variable" node at start:
├─ Check if cache_stocks_list exists
├─ If exists & < 5 min old: return cached
├─ Else: query Airtable fresh
```

**Option B: Redis Integration (Advanced)**
For production use, integrate Redis for better caching.

### Caching Strategy

- **List operations:** Cache 5 minutes
- **Single record gets:** Cache 2 minutes
- **Web search results:** Cache 30 minutes (prices don't change that fast)

### Impact

- **Airtable API calls:** Reduce by 40-60%
- **Response time:** Faster (cache hits are instant)
- **Costs:** Minimal Airtable rate limit concerns

---

## 7. Add Error Handling & User Feedback

### Current Issue

When something fails, AI might not handle it gracefully.

### Add Error Handler Node

```
For each Airtable tool:
├─ Add "Error Trigger" connection
├─ Connect to "Send Message" node
├─ Message: "I encountered an error: [error]. Let me try a different approach."
```

### Add Validation Before Creates

```
Before create_stock executes:
├─ Check required fields present
├─ Validate data types (prices are numbers, dates are YYYY-MM-DD)
├─ If invalid: Return helpful error instead of failing
```

### User-Friendly Responses

Update system prompt:

```
ERROR HANDLING:
If tool fails:
1. Don't just say "error occurred"
2. Explain what went wrong in simple terms
3. Suggest what user should do
Example: "I couldn't add that stock because the ticker 'XYZ' wasn't found. Could you double-check the ticker symbol?"
```

---

## 8. Add Usage Monitoring & Cost Tracking

### Track SerpAPI Usage

```
Add "Set" node after web_search tool:
├─ Variable: search_count_today
├─ Value: {{ $('search_count_today').item.json + 1 || 1 }}
├─ Store in workflow static data
```

### Add Daily Limit Protection

```
Before web_search:
├─ Check search_count_today
├─ If > 50: Return "Daily search limit reached (cost control). Please try again tomorrow or rephrase without web search."
```

### Monthly Cost Dashboard

Create separate workflow:

```
Schedule Trigger (monthly):
├─ Fetch usage stats
├─ Calculate costs:
│   ├─ OpenAI tokens used × rate
│   ├─ SerpAPI searches × rate
│   └─ Airtable API calls × rate
├─ Send email report
```

---

## 9. Optimize Airtable Operations

### Use Airtable Views

Instead of filtering in n8n, create filtered views in Airtable:

**In Airtable:**

1. Create view: "Active Stocks" (Status = Watchlist OR Invested)
2. Create view: "Active Currencies" (Status ≠ Closed)
3. Create view: "Current Metals" (Status = Active)

**In n8n:**

```
Update list tools:
├─ Add parameter: view = "Active Stocks"
├─ This pre-filters data server-side (faster, fewer records)
```

### Batch Updates

When updating multiple records:

```
Instead of: 3 separate update calls
Use: 1 update call with array of records (Airtable supports up to 10)
```

### Reduce Fields Retrieved

```
In list tools:
├─ Add "Fields" parameter
├─ Only fetch: Name, Ticker, Current Price, Status
├─ Don't fetch: Long text fields (Thesis, Notes) unless needed
```

---

## 10. Future Development Roadmap

### Phase 1: Cost Optimization (This Week)

- [ ] Remove built-in OpenAI search
- [ ] Add SerpAPI tool with strict usage rules
- [ ] Switch to GPT-4o-mini
- [ ] Implement optimized system prompt
- [ ] Add delete operations
  **Expected savings:** 70-85% of current costs

### Phase 2: Enhanced Functionality (Next 2 Weeks)

- [ ] Add caching layer (5-10 min TTL)
- [ ] Improve all tool descriptions
- [ ] Add error handling nodes
- [ ] Add usage monitoring
  **Expected benefit:** Better UX, more reliable

### Phase 3: Automation (Next Month)

- [ ] Create scheduled workflow: Daily price updater
  - Runs at market close
  - Bulk updates all "Current Price" fields
  - Uses free API or single batch SerpAPI call
  - Eliminates need for real-time price searches
- [ ] Add portfolio analytics tool
  - Calculate total portfolio value
  - Show returns by asset class
  - Alert on price target hits

### Phase 4: Advanced Features (2-3 Months)

- [ ] Multi-step analysis workflows
  - "Analyze my tech sector exposure"
  - "Show underperforming investments"
- [ ] Document processing
  - Upload brokerage statements
  - Auto-extract transactions
- [ ] Risk assessment
  - Diversification score
  - Exposure warnings

---

## 11. Cost Projections

### Current Estimated Monthly Costs

```
Assumptions: 300 messages/month, 10 operations per conversation

OpenAI (GPT-4o):
├─ Input: 300 msg × 3,000 tokens × $15/1M = $13.50
├─ Output: 300 msg × 500 tokens × $60/1M = $9.00
└─ Total: $22.50/month

Built-in Web Search:
├─ 300 searches × $0.01 = $3.00/month
└─ (OpenAI markup)

Airtable:
└─ Free tier (50,000 API calls/month)

TOTAL: ~$25.50/month
```

### After Phase 1 Optimizations

```
OpenAI (GPT-4o-mini):
├─ Input: 300 msg × 1,000 tokens × $0.15/1M = $0.05
├─ Output: 300 msg × 500 tokens × $0.60/1M = $0.09
└─ Total: $0.14/month

SerpAPI (controlled):
├─ 15 searches × $0.0025 = $0.04/month
└─ (100 free searches/month on basic plan)

Airtable:
└─ Free tier

TOTAL: ~$0.18/month
```

### Savings

**$25.50 → $0.18 = 99% reduction**

### After Phase 3 (with daily price updater)

```
OpenAI: $0.14/month
SerpAPI: $0.01/month (2-3 searches only)
Airtable: Free tier

TOTAL: ~$0.15/month
```

---

## 12. Implementation Priority

### HIGH PRIORITY (Do This Week) ⚡

1. **Remove OpenAI built-in search** - Biggest cost saver
2. **Add SerpAPI tool** - Controlled search usage
3. **Update system prompt** - Better AI behavior
4. **Switch to GPT-4o-mini** - 40-100x cheaper

### MEDIUM PRIORITY (Next 2 Weeks)

5. **Add delete operations** - Complete CRUD
6. **Improve tool descriptions** - Fewer mistakes
7. **Add error handling** - Better UX

### LOW PRIORITY (When Time Permits)

8. **Add caching** - Nice optimization
9. **Usage monitoring** - Good to have
10. **Airtable views** - Incremental improvement

---

## Quick Start Checklist

### Step 1: Modify OpenAI Node (2 min)

- [ ] Open "OpenAI Chat Model" node
- [ ] Delete entire "builtInTools" → "webSearch" section
- [ ] Change model from "gpt-4o" to "gpt-4o-mini"
- [ ] Save

### Step 2: Add SerpAPI Tool (3 min)

- [ ] Add new node: SerpAPI Tool
- [ ] Set tool name: "web_search"
- [ ] Copy description from above
- [ ] Connect to AI Agent
- [ ] Add SerpAPI credentials

### Step 3: Update System Prompt (1 min)

- [ ] Copy optimized prompt from `/mnt/user-data/outputs/optimized_system_prompt_serpapi.txt`
- [ ] Paste into AI Agent node "systemMessage"
- [ ] Save

### Step 4: Test (10 min)

- [ ] Test: "Show my stocks" (should NOT search web)
- [ ] Test: "Add Apple stock" (SHOULD search web for price)
- [ ] Test: "Update Apple's notes to 'Great company'" (should NOT search)
- [ ] Verify search only happens when necessary

### Total Time: ~15-20 minutes

### Expected Cost Reduction: 85-95%

---

## Monitoring Your Savings

### Weekly Check

Look at your dashboards:

- OpenAI: https://platform.openai.com/usage
- SerpAPI: https://serpapi.com/dashboard

Track:

- Searches per day (should be <5 for normal use)
- Token usage (should drop 80%+ with mini model)

### Red Flags

- More than 10 searches/day → AI still searching too much
- High token usage → System prompt might be too long
- Errors increasing → Tool descriptions need clarity

---

## Support Resources

### If Issues Arise

1. **n8n Community:** https://community.n8n.io
2. **SerpAPI Docs:** https://serpapi.com/docs
3. **OpenAI Pricing:** https://openai.com/api/pricing

### Testing Tools

Use n8n's "Test Workflow" feature extensively:

- Test each tool individually first
- Then test full agent conversations
- Check execution logs for search frequency
