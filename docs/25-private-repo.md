# Private repo: our numbers and unreleased scripts (Dec 27 2026)

`reelmaker` stays public: that gives free GitHub minutes for the posting timer and renders, and Instagram loads covers from public links. Everything here can be read by anyone, workflow logs included. Two things live in the private repo `ANANT0419/reelmaker-private` instead (owner, Dec 27).

| What | Path in the private repo |
|---|---|
| YouTube stats, history, breakouts, traffic, deep numbers | `status/` |
| Script ideas, drafts, sums | `scripts/` |

**Stats.** `stats.yml` and `traffic.yml` run here but check the private repo out at `private/` (git-ignored) and save only there. They print no numbers. `instagram.yml` reads it to pick the best reel first; if it can't, it still posts, oldest first. Code finds the files through `reelmaker/private.py`. The dashboard reads them with the owner's key, which must include both repos.

**Key.** Secret `PRIVATE_REPO_TOKEN` in this repo: a fine-grained key limited to `reelmaker-private`, Contents read and write. When it expires, stats and traffic runs fail; make a new one and replace the secret.

**Rules for every chat**
- Never commit view counts, retention or audience numbers here. To read them: `git clone https://github.com/ANANT0419/reelmaker-private private`.
- Ideas, drafts and a new reel's working files go in the private repo until the owner approves the upload. A 3D reel's folder and episode file come here only when its GitHub render starts, because the free render needs them public.
- The git history from before Dec 27 still holds the old stats files.
