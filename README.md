# My AI study plan

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/skill-tree-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/skill-tree-light.svg">
    <img alt="My AI study plan drawn as a Japanese-maple-shaped spirit tree. Seven chapters sit on layered limbs inside one crown of maple leaves, each with numbered knowledge points; earned points open into glowing wisp-blue blossoms." src="assets/skill-tree-dark.svg" width="100%">
  </picture>
</p>

My self-directed plan to become proficient in AI engineering, with security built in from the start. It has seven chapters, split into 30 knowledge points. Each chapter ends with a "done when" test, and I only move on when I pass it. It's the main quest on my [GitHub profile](https://github.com/Tempore-pro).

## How to read the tree

The tree is drawn like a Japanese maple: a short trunk, limbs that rise and then spread in layered tiers, and one full crown of maple leaves around them, about as wide as the tree is tall.

- **The trunk is the order, in pairs.** Chapter I sits lowest, then II; III and IV sit side by side above them, then V and VI. The Roman numerals give the exact order.
- **Related chapters share a limb.** Their strands twist together where they leave the trunk, then split so each strand becomes its own chapter's tier: *Foundations* (I and II), *Trust & safety* (III and VI) and *Building & running* (IV and V). Networking (VII) runs alongside on its own limb.
- **Each bud is a knowledge point,** numbered outward along its branch in the order I learn them.
- **A bud opens into a glowing wisp-blue blossom only when I pass every step in it** in a quiz or test. Nothing counts until it's tested, so the tree starts in plain green leaf. As points are earned, glowing blossoms fill the crown above them, like bioluminescence, and petals start to fall. The gold ring marks the next point to learn.
- **Each bud has a rank counter, like a WoW talent:** `0/3` means none of its three steps are passed yet. Grey means not open yet, green means open to learn, gold means complete. Small arrows on each branch point the way to go.
- **Purple portal tags name related projects:** things I've built or am building with AI help, mostly Claude, like wisp-bot. They show what I'm working on in each subject. They never count as progress: the whole tree starts at zero, and every point is earned by passing a test.

## The chapters

| Chapter | Knowledge points, in order | Done when | Related projects (not progress) |
| --- | --- | --- | --- |
| I. How AI models work | 1 What an LLM is · 2 Tokens & context · 3 Reasoning & mistakes · 4 Models vs. harnesses | I can explain one full Claude Code request, from my prompt to the file change, without notes | Local models: running an open model (gpt-oss 20B) on my own GPU and measuring its speed, memory use and context limits |
| II. Using Claude & AI tools well | 1 Good prompting · 2 Projects & connectors · 3 Claude Code · 4 Writing skills · 5 Agents that act | I use these tools daily without looking things up | [wisp-bot](https://github.com/Tempore-pro/wisp-bot), a Discord bridge to Claude Code on my desktop; a custom TV launcher built with Claude Code |
| III. AI security & privacy | 1 Prompt injection · 2 Data & privacy · 3 Approvals & sandboxes | I have written access rules for every AI tool, and approvals on every agent that can touch email or files | wisp-bot: one allowed user, permission tiers, a blocked secrets file and no open ports |
| IV. Building AI apps in code | 1 Python & APIs · 2 Tools & MCP · 3 My own agent · 4 RAG over my notes · 5 Testing AI (evals) | A working RAG app and a small agent harness of my own are public on GitHub | None yet: this is where my own code starts |
| V. Running AI on my own hardware | 1 Open models · 2 Fitting in GPU memory · 3 Self-hosted agents · 4 Routing models | One agent on my homelab uses both a local model and a hosted one, sharing my skills | Local models: Ollama running as a tuned service on my desktop GPU |
| VI. AI law, ethics & careers | 1 AI laws & rules · 2 Healthcare AI · 3 Governing agents · 4 Career & portfolio | I can explain how the main AI rules apply to a tool a team wants to adopt | None yet |
| VII. Networking certifications | 1 Network+ basics · 2 Core labs · 3 Network automation · 4 AI for networks · 5 CCNA v2.0 | I pass CompTIA Network+, then Cisco CCNA v2.0 | [pi4-homelab](https://github.com/Tempore-pro/pi4-homelab): a Raspberry Pi server with private DNS and remote access only through Tailscale; homelab upgrades (backups and one dashboard) |

**Capstone projects** (the portals at the bottom of the tree): a homelab operations agent, after chapter V, and a network log analyst that checks every AI finding against the raw logs, after chapter VII. Each gets its own repo and a write-up of what failed and what I changed.

## How the pictures are made

`progress.json` lists every chapter's knowledge points with their steps passed, plus each chapter's related projects. `tools/skill_tree.py` (Python standard library only) reads it and draws two pictures, each in a dark and a light version to match my banner:

- `assets/skill-tree-*.svg`: the full tree at the top of this page. Blossoms, falling petals and fireflies appear as points are earned.
- `assets/quest-card-*.svg`: the main-quest box on my profile, with the same tree in miniature, the seven chapters along a branch, and my progress. My profile links to it straight from this repo, so it updates when this repo does.

The pictures are drawn from code, not by hand, so they can never drift from the data. To update them, change the JSON and run:

```bash
python3 tools/skill_tree.py
```
