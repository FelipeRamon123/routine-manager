# Routine Manager

**English** | [Português (Brasil)](README.pt-BR.md) | [Español](README.es.md)

## What is it?

An agent skill for organizing your routine and work inside ChatGPT. It brings your Space, file folders, Pages and chats/projects into a navigable operations center, tailored to your personal and professional responsibilities.

![Illustrative preview of the operations center inside ChatGPT](assets/workspace-en.png)

## Why?

Conversations are useful for thinking and doing work, but decisions, next actions, deadlines and files become difficult to find across conversations. The center provides a compact view of those commitments without replacing the tools in which the work and knowledge already live.

## How does it work?

![Routine Manager overview](assets/workflow-en.png)

| Layer | Purpose |
|---|---|
| Areas & projects | Responsibilities and concrete outcomes |
| Tasks & calendar | Next actions, commitments and completed work |
| Someday/Maybe | Possibilities that are not commitments |
| File folders | Actual artifacts, linked from their projects |
| Governance | Agreed conventions and verified monitoring |
| Optional modules | Learning, publications, capabilities, knowledge transfer |

On first use, your assistant proposes your own structure and asks for approval before creating records. Start blank or approve specific context for discovery. The visual templates and maintenance method are shared; private content, permissions and links are yours. The center does not schedule anything by default.

## How do I use it?

1. [Download the installable ZIP](https://github.com/FelipeRamon123/routine-manager/releases/tag/v1.0.0) and upload it to a ChatGPT conversation with Plugin Creator and native Pages access. Ask to install the plugin.
2. Invoke **Routine Manager** and say: "Help me set up my operations center based on my actual responsibilities. Propose the structure first, and let me approve the sources and plan."
3. Approve the exact plan. The agent checks for existing resources, creates only the chosen modules, and returns links to your own center.
4. Later, say "Register this task", "Update the project", "Record this study session", or "Review my center".

In Codex, the included explicit-invocation policy disables automatic selection. Other hosts may expose different controls. For ongoing updates, invoke it in the relevant conversation. After setup, it can propose a daily deadline check or another relevant periodic review. With separate approval and host scheduling support, the check can update the center from authorized sources and notify you about meaningful changes.

### Hosts

- ChatGPT / Dot: native Pages and file folders when those capabilities are available; otherwise a native-text or portable alternative.
- Codex and other local agents: use the included Agent Skills folder and optional offline Python engine.
- Other hosts: compatible instruction format, with persistence and permissions verified before setup. No claim of native installation across every host.

### Local quickstart

Python 3.10+; no third-party dependencies. From `skills/routine-manager`, configure your own `assets/config.example.json` copy and choose a new directory.

```sh
python scripts/center.py plan --root ./my-center --config assets/config.example.json --output plan.json
# Review plan.json, then pass its approval_hash:
python scripts/center.py apply --root ./my-center --plan plan.json --approve YOUR_APPROVED_HASH
python scripts/center.py audit --root ./my-center
```

Open the generated `my-center/index.html`. To update through the agent, use the record contract and current revision; the local engine has no deletion or scheduling commands.

[Skill instructions](skills/routine-manager/SKILL.md) · [Host adapters](skills/routine-manager/references/hosts.md) · [Method references](REFERENCES.md)

[MIT License](LICENSE) · Version 1.0.0
