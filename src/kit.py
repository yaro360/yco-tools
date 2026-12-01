"""Starter kit copy: checklist, prompts, stack blueprint, and FAQs."""

CHECKLIST_GROUPS = [
    {
        "name": "Data & Security",
        "items": [
            (
                "You know what must stay private",
                "Name the customer data, credentials, and regulated records that cannot leave your environment or be pasted into a public model.",
            ),
            (
                "Tools and data you can actually reach",
                "The workflow should not depend on unofficial spreadsheets, one person’s laptop, or access no one can grant twice.",
            ),
            (
                "Access is intentional, not implied",
                "Write down which systems an agent may read or change, and how you revoke that access if something goes wrong.",
            ),
        ],
    },
    {
        "name": "Workflows",
        "items": [
            (
                "One process, 90 days",
                "Name a single business process AI should improve in the next 90 days. “Adopt AI everywhere” is not a plan.",
            ),
            (
                "The workflow is written down",
                "If a new hire, or an AI operator, cannot follow the current process in writing, you are not ready to automate it.",
            ),
            (
                "A baseline for “good”",
                "Define what better looks like in a number or a quality bar you can check before and after the pilot.",
            ),
        ],
    },
    {
        "name": "Tooling",
        "items": [
            (
                "Agents versus chatbots",
                "Be able to tell a useful agentic workflow (goal, tools, checks, owner) from a demo that only answers questions.",
            ),
            (
                "The stack matches the job",
                "Choose tools for the process you named — coding, research, operations, or content — instead of collecting unused licenses. Use the directory to see what teams are actually trying.",
            ),
            (
                "Budget for iteration",
                "Plan time and money for a second and third pass, not just a one-off tool purchase.",
            ),
        ],
    },
    {
        "name": "Governance",
        "items": [
            (
                "A named owner",
                "Someone has to be accountable for the outcome, not just for trying tools. Write down the name.",
            ),
            (
                "A human review loop",
                "Decide who checks AI output before it reaches a customer, a ledger, or a public channel.",
            ),
            (
                "The team can question the output",
                "People need a short brief on when to use, challenge, and override AI. Unsupervised use is not adoption.",
            ),
        ],
    },
]

PROMPT_GROUPS = [
    {
        "id": "strategy",
        "name": "Strategy / CTO",
        "prompts": [
            {
                "id": "prompt-cto-brief",
                "title": "Weekly operator brief",
                "body": """You are my AI operator. I will paste notes from the week (meetings, Slack, customer emails, and unfinished tasks). Produce a one-page brief a founder can read in four minutes, with these sections only:

1) What moved
2) What is stuck, and why
3) Decisions I still need to make
4) Risks that need a human review
5) A short plan for the next five workdays, each with an owner and a definition of done

Do not invent facts. If a detail is missing, list it as a question. Flag anything that should not be automated or sent to a customer without review.""",
            },
            {
                "id": "prompt-readiness",
                "title": "AI readiness interview",
                "body": """Interview me as if you are running a founder AI readiness audit. Ask one question at a time. Cover: the one process I want to improve in 90 days, who owns it, what “good” looks like, where the data lives, what cannot be exposed, how work is reviewed today, and whether the team can tell an agentic workflow from a chatbot demo. After 8–10 answers, score my readiness in plain language, name the two highest-leverage gaps, and recommend a first 14-day experiment that a small team could actually finish.""",
            },
            {
                "id": "prompt-build-buy",
                "title": "Build vs. buy memo",
                "body": """Help me decide whether to build, buy, or wait on the AI capability below. Write a one-page memo with: the job to be done, must-have constraints (data, security, integrations), a build option, a buy option, a do-nothing option, switching costs, and a recommended decision with the assumptions it depends on. Do not invent vendors or prices. If you lack a fact, list it as a question.

Capability:
[describe the capability]""",
            },
        ],
    },
    {
        "id": "research",
        "name": "Research & Synthesis",
        "prompts": [
            {
                "id": "prompt-paper-brief",
                "title": "Research paper in plain words",
                "body": """Summarize the paper at the URL or abstract I paste. Write for a founder or operator, not a reviewer. Include: the problem in one sentence, what the authors actually did, the strongest result they report (with the number they give), what would have to be true for this to matter in a real product, and what remains unproven. Do not add results that are not in the text.

Paper:
[paste URL or abstract]""",
            },
            {
                "id": "prompt-compare-tools",
                "title": "Tool comparison from primary sources",
                "body": """Compare the tools below only using the facts I provide or that appear on the official pages I paste. Build a table with: job to be done, who it is for, required integrations, data that leaves the environment if known, review/human-in-the-loop features, and open questions. If a cell is unknown, write “not stated.” Do not invent pricing or capabilities.

Tools:
[paste names and source notes]""",
            },
            {
                "id": "prompt-daily-digest",
                "title": "Daily roundup synthesizer",
                "body": """I will paste today’s curated links (GitHub repos, Product Hunt launches, apps, papers, or news). Produce a short briefing with: three items worth a founder’s time and why, one item to ignore unless it matches a specific use case, and one question I should ask before trying any of them in production. Do not add items I did not paste.""",
            },
        ],
    },
    {
        "id": "engineering",
        "name": "Engineering / Vibe Coding",
        "prompts": [
            {
                "id": "prompt-process-spec",
                "title": "Process-to-agent spec",
                "body": """Turn the process below into an agentic workflow spec a team can actually run. Use this structure:

- Goal and definition of done
- Inputs required, and where they come from
- Tools or systems the agent may use
- Steps the agent can take on its own
- Checkpoints a human must approve
- Data that must not leave our environment
- Failure cases and how to stop the workflow
- A first metric to track for 30 days

Write in plain language. If the process is too vague to automate safely, say so and tell me what I need to document first.

Process:
[paste the current process here]""",
            },
            {
                "id": "prompt-pr-review",
                "title": "Pull request review with guardrails",
                "body": """Review the diff or description I paste as a careful senior engineer. List: correctness risks, security or secret-handling issues, missing tests, and unclear product behavior. Mark anything that must be checked by a human before merge. Do not invent files or failures you cannot see. If the diff is incomplete, say what else you need.""",
            },
            {
                "id": "prompt-eval-plan",
                "title": "Eval plan for an agent",
                "body": """Design a lightweight evaluation plan for the agentic workflow below. Include: 10 realistic test cases, what “pass” looks like for each, which cases a human must judge, and how often we should rerun the set after a prompt or model change. Keep it small enough for a two-person team to run in a week.

Workflow:
[paste the spec]""",
            },
        ],
    },
    {
        "id": "content",
        "name": "Content & Newsletter Growth",
        "prompts": [
            {
                "id": "prompt-issue-outline",
                "title": "Four-minute newsletter outline",
                "body": """Turn the source notes below into an outline for a newsletter issue that can be read in about four minutes. Include a one-sentence hook, three tight sections, and a close that points the reader to one useful next step. Do not invent facts, quotes, or product claims. Flag any line that still needs a source.

Notes:
[paste source notes]""",
            },
            {
                "id": "prompt-social-thread",
                "title": "Roundup thread from a daily list",
                "body": """Using only the curated items I paste, draft a short social thread: one opener, one post per item with the real URL, and a closer that invites people to subscribe to Yaro on AI and Tech Trends at ycoproductions.com/subscribe. Keep the tone plain and specific. Do not add items, star counts, or claims that are not in the paste.""",
            },
        ],
    },
    {
        "id": "operations",
        "name": "Operations & Automation",
        "prompts": [
            {
                "id": "prompt-meeting-actions",
                "title": "Meeting-to-action pipeline",
                "body": """Convert the meeting notes below into an action list. For each item include: owner, due date if one was stated, the next visible step, and whether it is a decision, a delivery, or a follow-up. Separate facts from opinions. Call out any commitment made to a customer or partner. End with three questions I should resolve before the next meeting. If the notes are incomplete, do not fill the gaps with guesses.""",
            },
            {
                "id": "prompt-customer-reply",
                "title": "Customer reply with guardrails",
                "body": """Draft a reply to the customer message below. Stay accurate, concise, and specific to what they asked. Use this policy:

- Do not invent pricing, timelines, legal positions, or product capabilities.
- If I do not have a fact, write a bracketed note for me instead of guessing.
- Mark any sentence that a human must approve before sending.
- Offer one clear next step, not a list of options unless the customer asked for options.

Return three things: (1) the draft reply, (2) the facts I still need, (3) a one-line risk note if the message is sensitive.""",
            },
            {
                "id": "prompt-ops-agent",
                "title": "Ops automation candidate screen",
                "body": """I will describe a repetitive operations task. Tell me whether it is a good first automation: why or why not, the human checkpoint it still needs, the data that would have to be available, and a 14-day trial design. If it is a poor first candidate, name a narrower slice of the same work that would be safer.

Task:
[describe the task]""",
            },
        ],
    },
]

STACK = [
    {
        "title": "A coding or operator assistant",
        "body": "Use this for drafting, refactoring, and first-pass analysis — not for unsupervised merges or customer-facing changes. Browse the directory’s GitHub repos and AI tools to see what teams are testing, and read Vibe Coding in the glossary before you skip the review step.",
        "links": [("/directory/?cat=github", "GitHub directory"), ("/glossary/#vibe-coding", "Vibe Coding")],
    },
    {
        "title": "A place where work is written down",
        "body": "Docs, issue trackers, or a simple checklist beat a chat history. Agentic workflows need a goal, inputs, and a definition of done that outlive one session. See Agentic Workflows and AI Orchestration in the glossary.",
        "links": [("/glossary/#agentic-workflows", "Agentic Workflows"), ("/glossary/#ai-orchestration", "AI Orchestration")],
    },
    {
        "title": "A review and eval loop",
        "body": "Decide who signs off, and keep a short set of test cases you rerun when the prompt or model changes. The glossary entries on guardrails and evals, plus research papers in the directory, are a useful starting point.",
        "links": [("/glossary/#guardrails", "Guardrails"), ("/directory/?cat=research", "Research papers")],
    },
    {
        "title": "A curiosity habit, not a tool pile",
        "body": "The daily roundups exist so you can watch what is launching and trending without adopting everything. Pick one process, then use the directory when a tool clearly fits that job.",
        "links": [("/daily/", "Daily roundups"), ("/directory/", "Tools & GitHub directory")],
    },
]

FAQS = [
    {
        "q": "What is the Agentic Workflow Starter Kit?",
        "a": "It is a free briefing from Yaro Celis with a 12-point Founder AI Readiness Checklist, a set of copy-paste operator prompts, and a simple stack blueprint. It is meant to help founders and operators put AI to work on a real process, then follow new examples in the daily roundups and in Yaro on AI and Tech Trends.",
    },
    {
        "q": "Who is this kit and directory for?",
        "a": "Founders, operators, and tech leaders who want a practical starting point for agentic workflows and a single place to review the tools, GitHub repos, launches, and papers the newsletter team is already curating for social posts.",
    },
    {
        "q": "Where do the tools, GitHub repos, and papers in the directory come from?",
        "a": "They come from two real sources: the daily roundups produced for X, Instagram, Facebook, and LinkedIn, and the existing YCO AI Tools catalog. Every external link on this site appears in those sources. Nothing is invented for this page.",
    },
    {
        "q": "How do I subscribe to Yaro on AI and Tech Trends?",
        "a": "Subscribe at ycoproductions.com/subscribe. The newsletter is the only list this kit points to. There is no separate email list to join in order to use the checklist, prompts, directory, or glossary.",
    },
    {
        "q": "How often does the newsletter publish, and how long is each issue?",
        "a": "Yaro on AI and Tech Trends publishes three issues a week. Each issue is written to be read in about four minutes.",
    },
]

PROMPT_COUNT = sum(len(g["prompts"]) for g in PROMPT_GROUPS)
CHECKLIST_COUNT = sum(len(g["items"]) for g in CHECKLIST_GROUPS)
