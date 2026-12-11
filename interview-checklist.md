# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below | 
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The project has different parts for the chat interface, backend, AI agent and tools. Each part has its own job, which makes the project easier to manage, test and update. In Module 3b, I built a LangGraph agent that orchestrates the AI model and tools: the model node decides which tools to call, the tool execution node calls them and gives results back to the model, and a routing edge enforces the 4-call spending limit. Before the agent runs, a guard checks the message for other employees' staff IDs and refuses those requests before any AI call reaches the model.
2. The AI searches the employee handbook and uses the relevant rules to answer questions. We also check whether the rule IDs mentioned in the answer actually came from the search results. In Module 6, I added automated evaluation cases that verify the desk's behavior: 14 of 14 cases passed in replay mode, including verification that a normal receipt is approved with AUTO-001 and a receipt with a hidden instruction goes to manager_review. The evals run on every GitHub push using recorded Gemini answers, so they cost nothing and give the same result every time.
3. The agent cannot access expense claims without an employee ID in metadata, cannot bypass the guard that checks for other staff IDs, cannot exceed 4 tool calls, and cannot decide claims automatically—only humans can. In Module 3b, I added a guard that checks every message for staff IDs (like E012 or e012) using a regex pattern. If the message mentions another employee's ID, the guard returns a refusal immediately—before any AI call or tool call happens—so no question about someone else's data can reach the model. In Module 5, I enforced that manager approval links cannot be forged: each link carries an HMAC-SHA256 signature verified using `hmac.compare_digest()` for timing-safe comparison. A decision is recorded only if the claim's status is still 'manager_review', using a guarded UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` so the first click wins even if two requests arrive simultaneously.
4. The application tries again if the API fails. It waits a little longer after each attempt and stops after 3 tries if the problem continues.
5. The project uses sample data instead of real employee information. API keys are stored in .env, and the employee's identity comes from request metadata rather than the chat message.
6. We use vector search to find relevant handbook information and sets to check rule IDs quickly. In Module 3a, we use csv.DictReader to read expense claims and sort them by date. In Module 5, I implemented HMAC-SHA256 signatures to protect approval links: the sign() function computes a 64-character hex digest that is verified using hmac.compare_digest() for constant-time comparison, preventing timing attacks. The claim lifecycle is a state machine where claims move from 'manager_review' to 'approved' or 'rejected', and a guarded SQL UPDATE with `WHERE status = 'manager_review'` ensures exactly-once semantics—the first decision wins because only one UPDATE can change the status from that value, even if two clicks happen simultaneously.
7. The cost and response time depend on the number of AI calls and tokens used. We can check these details using the response information and LangSmith. In Module 6, the eval suite made 16 AI calls across 14 cases, using 16,752 input tokens and 1,598 output tokens, with an estimated paid API cost of $0.0090 (free tier cost ₹0, embeddings excluded). The median recorded latency was 3.73 seconds per case across the 12 cases that called Gemini.
8. I worked on the project step by step using Kiro. I implemented handbook search in Module 2 and the employee-specific expense claims tool in Module 3a, and tested my implementation. 
