"""Answer-first glossary terms with internal cross-links. No fabricated product claims."""

GROUPS = [
    {
        "id": "agentic",
        "name": "Agentic Systems",
        "terms": [
            {
                "slug": "agentic-workflows",
                "name": "Agentic Workflows",
                "definition": "An agentic workflow is a repeatable process in which an AI system can plan, use tools, and move a task forward under rules a human has set. Unlike a one-off chatbot answer, it has a goal, inputs, checkpoints, and an owner who is accountable for the result.",
                "why": "If you cannot name the goal, the human checkpoint, and the data the system may touch, you have a demo, not an agentic workflow.",
                "related": ["ai-agent", "human-in-the-loop", "ai-orchestration"],
                "also": [("/", "Starter Kit")],
            },
            {
                "slug": "ai-agent",
                "name": "AI Agent",
                "definition": "An AI agent is a system that can decide on next steps and call tools or APIs in order to pursue a goal, rather than only returning a single reply. The quality of the agent depends as much on the tools, permissions, and review loop around it as on the model itself.",
                "why": "Treat “agent” as a job description with boundaries, not as a synonym for a chatbot with a friendlier name.",
                "related": ["agentic-workflows", "tool-use", "autonomous-agents"],
            },
            {
                "slug": "multi-agent-system",
                "name": "Multi-Agent System",
                "definition": "A multi-agent system splits work across more than one AI agent, each with a role such as researcher, implementer, or reviewer. Coordination and handoffs become part of the design, which can help — or can multiply errors if no one owns the final result.",
                "why": "Add a second agent only when a role is truly distinct. A reviewer agent is useful; a crowd of unsupervised peers is not a process.",
                "related": ["ai-agent", "human-in-the-loop", "ai-orchestration"],
            },
            {
                "slug": "human-in-the-loop",
                "name": "Human-in-the-Loop",
                "definition": "Human-in-the-loop means a person must approve, correct, or stop work at defined checkpoints before the result is final. It is a control in the workflow, not a vague promise that “someone is watching.”",
                "why": "Put the human where a mistake is expensive: customer messages, payments, code merges, and anything that changes production data.",
                "related": ["guardrails", "agentic-workflows", "ai-governance"],
            },
            {
                "slug": "tool-use",
                "name": "Tool Use / Function Calling",
                "definition": "Tool use, sometimes called function calling, is how a model asks to run a specific action — search, query a database, open a ticket — instead of only writing text. The tool’s result is then fed back so the model can continue the task.",
                "why": "Give an agent the smallest set of tools that can finish the job, and log every call. Open-ended tool access is a security decision, not a feature.",
                "related": ["mcp", "ai-agent", "guardrails"],
            },
            {
                "slug": "autonomous-agents",
                "name": "Autonomous Agents",
                "definition": "An autonomous agent is designed to keep going for multiple steps without a person prompting each one. Autonomy is a spectrum: more independence can save time, and it can also let a bad action travel farther before anyone notices.",
                "why": "Grant autonomy only after the workflow, permissions, and stop conditions are written down. Start with short runs and a human review.",
                "related": ["ai-agent", "human-in-the-loop", "ai-governance"],
            },
        ],
    },
    {
        "id": "llms",
        "name": "LLMs & Models",
        "terms": [
            {
                "slug": "large-language-model",
                "name": "Large Language Model (LLM)",
                "definition": "A large language model is a machine-learning model trained on large amounts of text so it can predict and generate language, code, and other sequences. It does not automatically know your business, and it does not guarantee that a statement is true.",
                "why": "Pick a model for the job and the risk, then wrap it in retrieval, tools, and review. The model is only one layer of a working system.",
                "related": ["context-window", "hallucination", "reasoning-models"],
            },
            {
                "slug": "context-window",
                "name": "Context Window",
                "definition": "The context window is the amount of text, code, and tool output a model can consider at once. When the window is full, older material is dropped or compressed, which can make the model “forget” earlier instructions.",
                "why": "A bigger window is not a filing system. Put durable facts in documents or retrieval, and keep prompts focused on the current task.",
                "related": ["rag", "prompt-engineering", "large-language-model"],
            },
            {
                "slug": "rag",
                "name": "Retrieval-Augmented Generation (RAG)",
                "definition": "Retrieval-augmented generation fetches relevant documents or records and passes them to the model before it answers. The aim is to ground the response in sources you control, rather than relying only on what the model memorized in training.",
                "why": "RAG is only as good as the sources you retrieve and the way you cite them. If the index is stale or messy, the answers will be too.",
                "related": ["vector-database", "hallucination", "context-window"],
            },
            {
                "slug": "hallucination",
                "name": "Hallucination",
                "definition": "In this context, a hallucination is a confident model output that is not supported by the source material or by the real world — a fake citation, an invented API, or a date that never happened. It is a predictable failure mode, not a rare glitch.",
                "why": "Require sources, block invented numbers, and have a human check anything that will be published, billed, or shipped.",
                "related": ["rag", "evals", "human-in-the-loop"],
            },
            {
                "slug": "prompt-engineering",
                "name": "Prompt Engineering",
                "definition": "Prompt engineering is the craft of giving a model clear goals, constraints, examples, and output formats so it does a specific job more reliably. It is most useful when it is written down and tested, not improvised in a one-off chat.",
                "why": "A good prompt is an operating instruction. Keep a short library for repeated work, and change it only when an eval shows the change helps.",
                "related": ["evals", "agentic-workflows"],
                "also": [("/", "Starter Kit")],
            },
            {
                "slug": "fine-tuning",
                "name": "Fine-tuning",
                "definition": "Fine-tuning continues training a model on a narrower set of examples so it better matches a style, domain, or task. It is more expensive and less reversible than prompting or retrieval, and it will not fix missing or messy source data by itself.",
                "why": "Try a prompt, a tool, or RAG first. Fine-tune when you have a clear task, enough clean examples, and a way to measure improvement.",
                "related": ["evals", "rag", "large-language-model"],
            },
            {
                "slug": "reasoning-models",
                "name": "Reasoning Models",
                "definition": "Reasoning models are trained or configured to spend more compute on intermediate steps before answering, which can help on multi-step problems. They still need tools, data, and review, and they can still be wrong — just more verbosely.",
                "why": "Use them when the task has clear checkable steps. Do not assume a longer chain of thought is the same thing as a verified result.",
                "related": ["evals", "agentic-workflows", "large-language-model"],
            },
        ],
    },
    {
        "id": "engineering",
        "name": "AI Engineering & Protocols",
        "terms": [
            {
                "slug": "mcp",
                "name": "Model Context Protocol (MCP)",
                "definition": "The Model Context Protocol is an open standard for connecting AI applications to tools and data sources through a shared interface. It reduces the need for a custom integration every time a team adds a model, an assistant, or a business system.",
                "why": "Treat MCP as plumbing: it is useful when you want an assistant to use approved tools under control, not as a strategy on its own.",
                "related": ["tool-use", "ai-orchestration", "guardrails"],
            },
            {
                "slug": "vibe-coding",
                "name": "Vibe Coding",
                "definition": "Vibe coding is the practice of building software by describing intent to an AI coding assistant and steering the result, rather than writing every line by hand. It can speed up prototypes, but the human still has to review architecture, security, and whether the code actually solves the problem.",
                "why": "Use it to get to a working draft faster, then apply the same review standard you would apply to a junior engineer’s pull request.",
                "related": ["evals", "guardrails", "agentic-workflows"],
                "also": [("/directory/?cat=github", "GitHub directory")],
            },
            {
                "slug": "evals",
                "name": "Evals / Evaluation Harness",
                "definition": "An eval, or evaluation harness, is a repeatable set of tests that score how well a prompt, agent, or model does on real tasks. It can include exact-match checks, human judgments, or safety tests, and it should be rerun when you change the system.",
                "why": "If you cannot rerun a small, honest test set, you are guessing whether a change made the product better.",
                "related": ["guardrails", "hallucination", "ai-readiness-audit"],
            },
            {
                "slug": "guardrails",
                "name": "Guardrails",
                "definition": "Guardrails are the rules and technical checks that limit what an AI system may say or do — from blocking secrets in prompts to requiring approval before a write action. They complement, but do not replace, a named human owner.",
                "why": "Write the policy first (what must never happen), then implement the check. A filter without an owner is not governance.",
                "related": ["human-in-the-loop", "ai-governance", "tool-use"],
            },
            {
                "slug": "vector-database",
                "name": "Vector Database",
                "definition": "A vector database stores embeddings — numerical representations of text, images, or other data — so a system can retrieve items by meaning rather than by exact keywords. It is a common building block for RAG and semantic search.",
                "why": "A vector store is an index, not a source of truth. Keep the original documents, and watch for stale or poorly chunked content.",
                "related": ["rag", "context-window"],
            },
            {
                "slug": "ai-orchestration",
                "name": "AI Orchestration",
                "definition": "AI orchestration is the layer that sequences prompts, tools, retrieval, and human steps into a reliable workflow. It can be a simple script or a more formal graph, but someone still has to define the path and the failure cases.",
                "why": "Start with a visible checklist of steps. Orchestration tools help once the path is clear, not before.",
                "related": ["agentic-workflows", "mcp", "multi-agent-system"],
            },
        ],
    },
    {
        "id": "search",
        "name": "Search & AEO",
        "terms": [
            {
                "slug": "aeo",
                "name": "Answer Engine Optimization (AEO)",
                "definition": "Answer engine optimization is the work of making a page easy for AI assistants and answer engines to understand, quote, and cite. It favors clear definitions, structured markup, and pages that can stand alone as an answer, in addition to ranking in traditional search.",
                "why": "Write the answer first, keep facts tight and current, and use schema and supporting files such as llms.txt so machines can find the same explanation a person would.",
                "related": ["json-ld", "llms-txt", "canonical-url"],
            },
            {
                "slug": "json-ld",
                "name": "Structured Data / JSON-LD",
                "definition": "JSON-LD is a way to add machine-readable structured data to a page, describing things like an organization, a person, a FAQ, or a defined term. Search engines and some answer engines use it as a hint, not as a guarantee of ranking.",
                "why": "Markup should match the visible content. A FAQ schema with questions the page does not actually ask is noise, not AEO.",
                "related": ["aeo", "canonical-url"],
            },
            {
                "slug": "llms-txt",
                "name": "llms.txt",
                "definition": "llms.txt is a plain-text file, usually at the site root, that summarizes a site for language models and points them to the most useful pages. It is a courtesy map, similar in spirit to robots.txt, not a ranking switch.",
                "why": "Keep it short, honest, and limited to the host it lives on. Point to real pages you are willing to have quoted.",
                "related": ["aeo", "canonical-url"],
                "also": [("/llms.txt", "This site’s llms.txt")],
            },
            {
                "slug": "canonical-url",
                "name": "Canonical URL",
                "definition": "A canonical URL is the preferred address for a piece of content, used to tell search engines which page to treat as the original when the same work could appear at more than one path. It is set in page metadata and should match the page you actually want indexed.",
                "why": "Give every durable page one stable address. Daily roundups and glossary terms are much more useful when they do not compete with copies of themselves.",
                "related": ["aeo", "json-ld"],
            },
        ],
    },
    {
        "id": "business",
        "name": "Business & Fractional CTO Strategy",
        "terms": [
            {
                "slug": "fractional-cto",
                "name": "Fractional CTO for AI Adoption",
                "definition": "A fractional CTO for AI adoption is a senior technical leader who works with a company part-time to decide what to build, buy, or skip as it introduces AI. The role is about judgment, architecture, and risk, not about running one-off prompt workshops.",
                "why": "This is a fit when AI experiments are spreading without an owner, a data policy, or a roadmap, and a full-time CTO is not yet the right hire.",
                "related": ["ai-readiness-audit", "ai-governance", "build-vs-buy"],
                "also": [("https://services.ycoproductions.com", "YCO services")],
            },
            {
                "slug": "ai-readiness-audit",
                "name": "AI Readiness Audit",
                "definition": "An AI readiness audit is a structured review of whether a company can adopt AI on a real process without creating hidden risk. It looks at the workflow, the data, the tools, the review loop, and the team’s ability to supervise the output.",
                "why": "The useful output is not a score for its own sake. It is a short list of what is ready to pilot, what should wait, and what has to be fixed first.",
                "related": ["fractional-cto", "shadow-ai", "evals"],
                "also": [("/", "Starter Kit checklist")],
            },
            {
                "slug": "shadow-ai",
                "name": "Shadow AI",
                "definition": "Shadow AI is the unsanctioned use of AI tools by employees, often because official options are missing, slow, or unclear. It can uncover real demand, and it can also leak data or create inconsistent customer answers.",
                "why": "Do not only ban it. Offer an approved path for the jobs people are already trying to do, with a clear rule about what data may never be pasted.",
                "related": ["ai-governance", "ai-readiness-audit", "guardrails"],
            },
            {
                "slug": "build-vs-buy",
                "name": "Build vs. Buy for AI",
                "definition": "Build vs. buy for AI is the decision to create a capability in-house, purchase a product, or wait. The right call depends on how unique the workflow is, where the data must live, and whether you can staff the maintenance, not on how impressive a demo looks.",
                "why": "Write the job, the constraints, and the switching costs first. Then look at the directory for what already exists, and only then decide to build.",
                "related": ["fractional-cto", "ai-readiness-audit"],
                "also": [("/directory/", "Tools directory")],
            },
            {
                "slug": "ai-governance",
                "name": "AI Governance",
                "definition": "AI governance is the set of policies, owners, and reviews that decide how a company may use AI — including data rules, approval paths, and what happens after an incident. It should be light enough to follow and specific enough to enforce.",
                "why": "Name an owner, write the two or three rules that actually matter, and review them when a new tool is added. A long policy no one uses is not governance.",
                "related": ["shadow-ai", "human-in-the-loop", "guardrails"],
            },
            {
                "slug": "ai-operating-cadence",
                "name": "AI Operating Cadence",
                "definition": "An AI operating cadence is a regular rhythm for reviewing what AI systems are doing: weekly operator briefs, eval reruns, and a short look at new tools or incidents. It turns AI from a one-time project into an ongoing practice.",
                "why": "A 30-minute weekly review beats a quarterly scramble. Use the daily roundups for awareness, and the checklist for whether you are ready to adopt anything new.",
                "related": ["evals", "agentic-workflows", "ai-governance"],
                "also": [("/daily/", "Daily roundups")],
            },
        ],
    },
]


def all_terms():
    terms = []
    for group in GROUPS:
        for term in group["terms"]:
            item = dict(term)
            item["group"] = group["name"]
            item["group_id"] = group["id"]
            terms.append(item)
    return terms


TERM_COUNT = len(all_terms())
