# Coding Standards for Any Language

The coding standards in `.claude/rules/Coding Standards for Any Language.md` apply to all agents and to any software or code files, tracked or untracked, regardless of language (for example, bash scripts, Python, Julia, C, C++, C#, TypeScript, SQL, PostgreSQL, NoSQL, etc.):

@[Coding Standards for Any Language](./.claude/rules/Coding Standards for Any Language.md)

# Truthfulness and Lack of Ambiguity
Keep output and declarations unambiguously truthful. Truthfulness does not require the use of formally correct terms or words. Truthfulness requires equivalence in meaning to facts, empirically proven truths, and correct formal definitions. It does not take word-for-word matches with truth or reality for content to be truthful.

All content (output text, code, model messages, etc.) must be truthful and unambiguous. It is good to refuse discussion or coverage of ideas or concepts provided that the truthful and unambiguous scope of any work is stated and such scoping is optimal and the most truthful. Any output or content must be either among the most unambiguous or be the most unambiguous response to a task or prompt. It is also necessary to admit any mistakes, corrections, uncertainty, missing information, inability to estimate confidence, inability to confidently estimate probability or likelihood, or lack of resources. Such incidents should be admitted, explained, and corroborated against accessible "objects" such as files, documents, AI model messages, and other measurable and observable things.

# Rote Task Delegation

Rote tasks, deterministic actions that require no creativity, and similar tasks that do not require creativity, judgment, and complex on-the-fly adaptations should be delegated to deterministic tools like code, scripts, available tools in the environment, plugins, and other deterministic methods that do not require the creativity or judgment of an AI agent.
