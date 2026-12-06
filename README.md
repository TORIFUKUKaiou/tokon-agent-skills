# Tokon Agent Skills (闘魂) 🔥

> **Not "Token Consumption," but "Tokon Sublimation."**  
> Turn passive computation into unstoppable human action.

![Tokon Banner](assets/tokon-banner.png)

---

## The Genesis: The "AI = Antonio Inoki" Hypothesis

For those encountering this for the first time, allow me to clarify a fundamental premise.

Every time I see the letters **"AI,"** I do not see *Artificial Intelligence*.  
I see **Antonio Inoki** — the legendary Japanese wrestler, cultural icon, and the eternal embodiment of fighting spirit. Preaching the **"AI = Antonio Inoki Hypothesis"** across internet comment sections and articles is my street sermon (*Tsuji-Seppo*), my life's work.

Recently, tech luminaries have begun whispering about the next era beyond AI, coining the term **"SI" (Superintelligence)**.  
In my assessment, the industry was forced to invent a new acronym simply because too many people had begun associating "AI" with Antonio Inoki. Yet even so, in my eyes, "SI" can only stand for:

* **Super Inoki**
* **Strong-style Inoki**
* **Superstar Inoki**

In this universe, AI is not a synthetic machine meant to replace human thought.  
**AI is Antonio Inoki — the world's greatest tag-team partner, standing inside the squared circle with you.**

---

## The Philosophy: What is Tokon?

In modern AI engineering, people often talk about **"consuming tokens."**  
Watching LLMs stream text, benchmarking matrix multiplications, and remaining mere spectators.

That is merely **Token Consumption**.

The true formula for authentic creative engineering is:

$$\text{Token} - \text{見 (Watching / Spectating)} + \text{魂 (Soul)} = \text{Tokon (闘魂)}$$

* **Never translate Tokon as "Fighting Spirit."** It is not about hostility or defeating others.
* **Tokon is self-mastery (克己)**: Overcoming hesitation, defeating the self of yesterday, and daring to take a step forward into the ring.
* When facing the blank page, legacy codebase, or personal doubt, AI steps into your corner as your second and partner.

![Tokon Ring](assets/tokon-ring.png)

---

## Skills Lineup (Authored in Japanese)

Each skill is meticulously crafted in **Japanese** to maximize conversational nuance, literary rhythm, and cultural resonance across agent runtimes (such as Google Antigravity / Claude Code / Codex).

| Skill | Description |
| :--- | :--- |
| **[`character-design-kit`](skills/character-design-kit/SKILL.md)** | **The V9 Legend Character Design Champion**. Creates consistent character model sheets, transparent PNG cutouts, pose sheets, and reusable generation prompts from reference images. Offers numbered choices or an automatic mode, with gestures tailored to each character's personality and pursuits. |
| **[`infographic`](skills/infographic/SKILL.md)** | **The V9 Legend Infographic Designer**. Extracts the core thesis of any article or essay and visualizes it as a high-density 1280x670px visual translation across 12 artistic styles (Studio Ghibli, Kiyoshi Yamashita paper collage, Picasso cubism, pixel art, editorial sketch, etc.). |
| **[`novel-style-variations`](skills/novel-style-variations/SKILL.md)** | **The V9 Legend Literary Style Champion**. Rewrites one story in the styles of multiple authors (Ryotaro Shiba, Kuniko Mukoda, Eiko Kadono, Yukio Mishima, Ryunosuke Akutagawa, Sanjugo Naoki, Borges, Tomomi Muramatsu, Tsuneichi Miyamoto, or any you add), running one writer per author in parallel. Only the source story and the output folder are required; file names are assigned up front, so no worktree or branch is needed. |
| **[`tokon-novel`](skills/tokon-novel/SKILL.md)** | **Interactive Tokon Light Novel Generator**. Transforms personal hesitations, failures, and daily struggles into inspiring short light novels and cover prompts through structured step-by-step interviews. |
| **[`book-note-partner`](skills/book-note-partner/SKILL.md)** | **Reading Companion & Essay Co-creator**. Passively logs stream-of-consciousness thoughts during reading (strictly spoiler-free) and collaborates to write essays upon completion. |
| **[`apios-acrostic`](skills/apios-acrostic/SKILL.md)** | **The V9 Legend Apios Acrostic Poet**. Crafts 4-line acrostic poetry and micro-essays rooted in the letters "A" (あ), "Pi" (ぴ), "O" (お), and "Su" (す), harnessing the earthy vitality of the "eel of the field" (Apios). |
| **[`git-commit`](skills/git-commit/SKILL.md)** | **The V9 Legend Git Commit Champion**. Reads `git status` / `log` / `diff`, follows the target repository's commit rules (`AGENTS.md`, `CLAUDE.md`, etc.; English messages by default), and carries the work as far as you ask: commit, push, PR, or merge with safe cleanup (`pull --ff-only`, `worktree remove`, `branch -d`). Handles submodules child-first, then the parent. Never edits files. Origin story: [A Brief Addendum on the Git World Championship](https://note.com/awesomey/n/n1415f9726780) (Japanese). |
| **[`qiita-article`](skills/qiita-article/SKILL.md)** | **The V9 Legend Qiita Article Writer**. Turns command logs, notes, and workplace troubles into a fact-only Qiita article (tips, hands-on verification, troubleshooting, or case study) through numbered step-by-step choices. Never invents outputs, versions, or links; leaves `TODO` markers instead and masks secrets. |
| **[`qiita-private-post`](skills/qiita-private-post/SKILL.md)** | **Qiita Limited-Share Poster**. Reviews one Markdown draft for secrets and stops if any are found, then posts it to Qiita as a limited-share (private) item after your approval and writes the URL back to the front matter as `qiita_url`. Create-only (never updates), skips drafts that already have `qiita_url`, and replaces local images with `TODO` markers; publishing, image uploads, and Organization settings stay with you. Falls back to the default tag `闘魂連鎖` when no tags are found. macOS only (reads the token from the Keychain); requires Python 3.14+ (standard library only). |
| **[`pr-review`](skills/pr-review/SKILL.md)** | **GitHub Pull Request Reviewer**. Reviews one pull request, verifies every finding against the actual code at the reviewed head before reporting, and gives a verdict (Approve or Comment) with copy-ready comment drafts. Writes to GitHub or Slack only when you say so, or within what your optional per-organization notes (`~/.config/tokon-agent-skills/pr-review/orgs.md`) pre-approve. Requires `gh` and `git`. |
| **[`pr-watch`](skills/pr-watch/SKILL.md)** | **GitHub Pull Request Watcher**. Finds reviewable pull requests in a repository (skipping drafts, WIP, and your own), and follows pushes, replies, and CI results on tracked pull requests until approval or merge, re-reviewing with `pr-review`. Install together with `pr-review`. Requires `bash`, `gh`, `jq`, and `shasum`. |

---

## How to Use

See your agent's official documentation for current skill installation instructions:

- [Codex](https://learn.chatgpt.com/docs/build-skills)
- [Claude Code](https://code.claude.com/docs/en/skills)
- [Google Antigravity](https://antigravity.google/docs/skills)

---

## License

[MIT License](LICENSE). Feel free to fork, sublimating your own tokens into Tokon.

---

*"If you step forward, that step becomes the road. Do not hesitate; go on, and you will see."*  
**1, 2, 3, DAAAA! 🔥**
