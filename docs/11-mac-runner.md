# Review builds on the owner's Mac (self-hosted runner)

Review builds (`render-check.yml`) are the heavy part: 10–25 min per reel. They can run on the owner's
MacBook Air (M1) as a GitHub self-hosted runner, which uses no Actions minutes. Posting (`produce.yml`)
stays on GitHub so posts go out while the laptop sleeps; when the reviewed master matches, posting only
downloads and uploads it (a few minutes).

The switch is the repo variable `REVIEW_RUNNER`:
- `reelmaker-mac`: review builds go to the Mac. If the Mac is off, they wait in the queue (up to 24 h)
  and start when it comes back.
- unset (delete the variable): review builds run on GitHub again.

## One-time setup on the Mac (about 10 minutes; done Dec 9: runner "anants-macbook-air" in ~/actions-runner, running as a login service)

1. Homebrew (skip if `brew --version` works), from https://brew.sh, then `brew install gh`.
   ffmpeg + ffprobe (HyperFrames needs both): on macOS 14 Homebrew has no ready-made ffmpeg and its source
   build fails (x265 vs. Apple's build tools 16.2), and PyPI's imageio-ffmpeg has no ffprobe. So the owner
   installs conda-forge's ffmpeg into `~/.reelmaker/conda` (a few minutes, ~150 MB, touches nothing else):
   ```bash
   mkdir -p ~/.reelmaker/mamba && cd ~/.reelmaker/mamba && curl -fsSL https://micro.mamba.pm/api/micromamba/osx-arm64/latest | tar -xj bin/micromamba && ./bin/micromamba create -y -r ~/.reelmaker/mamba -p ~/.reelmaker/conda -c conda-forge ffmpeg && ~/.reelmaker/conda/bin/ffprobe -version | head -1
   ```
   The workflow uses it if present (else Homebrew's). Claude's sessions are not allowed to download and run
   this themselves, so this one step is the owner's (done Dec 9: ffmpeg 9.1).
2. On GitHub: repo **Settings → Actions → Runners → New self-hosted runner → macOS, ARM64**. Run the
   commands it shows, in a folder such as `~/actions-runner`. At `./config.sh`, add the label:
   ```bash
   ./config.sh --url https://github.com/ANANT0419/reelmaker --token <the token GitHub shows> --labels reelmaker-mac
   ```
   Press Enter for the other questions.
3. Tell the runner where to keep tools (actions/setup-node etc. otherwise try `/Users/runner`), then
   start it at every login, in the background:
   ```bash
   printf 'AGENT_TOOLSDIRECTORY=%s\nRUNNER_TOOL_CACHE=%s\n' "$PWD/_work/_tool" "$PWD/_work/_tool" >> .env
   ```
   ```bash
   ./svc.sh install && ./svc.sh start
   ```
4. Repo **Settings → Secrets and variables → Actions → Variables → New variable**:
   `REVIEW_RUNNER` = `reelmaker-mac`.
5. Power: **System Settings → Battery → Options**: turn on "Prevent automatic sleeping on power adapter
   when the display is off". Renders are long; plug in while one runs.

Python comes from a venv in `~/.reelmaker/venv`, made once from the Mac's `python3.12` (actions/setup-python
cannot install on a self-hosted Mac). The first build on the Mac downloads Python 3.12, Node, the voice model, the Whisper model and Chromium
(~1 GB, once). Later builds start in about a minute. Everything stays under `~/actions-runner/_work`,
`~/.reelmaker` (models and photos) and `~/.cache`; nothing else on the Mac is touched.

## Notes
- One build at a time; others queue. GitHub-hosted runs could run several in parallel.
- Speed: a reel takes ~3 min on the M1 (10–25 min on GitHub's runner). The Air has no fan, so a long
  batch may slow a little when it gets hot.
- Only people with push access to this private repo can start jobs on the Mac.
- Stop it: `cd ~/actions-runner && ./svc.sh stop`. Remove it: `./svc.sh uninstall`, then delete the
  runner under Settings → Actions → Runners, and delete `REVIEW_RUNNER`.
