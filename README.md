# manim-experiments

A self-sustaining workspace for **Manim Community Edition** animation
experiments. The repo is a sandbox: drop a Python file in, push, and
GitHub Actions renders it at 1080p60 and uploads the `.mp4` as a
downloadable artifact. No local install required.

The current scripts live as `*.py` files at the repo root, one scene
(or a few related scenes) per file. As of the most recent commit the
only script here is `dspark_anim.py`, but the pipeline doesn't care
what you animate — math, ML papers, biology, music, anything
Manim can express.

## Using this repo with an AI agent

The whole point of this repo is that **you don't have to write any
Python to get a new animation.** The intended workflow is:

1. **Open a chat with an AI agent** (this one, or any coding agent
   that can read files, run `git`, and call the GitHub API).
2. **Give it the repo URL** and the access it needs to push on your
   behalf (see "Giving an agent access" below).
3. **Describe what you want animated.** A few sentences are
   enough. Examples:
   - "Make a 30-second explainer of how diffusion models work,
     showing the noise schedule and denoising step."
   - "Animate the convergence of a harmonic series vs a p-series
     with p > 1."
   - "Explain the Lottery Ticket Hypothesis — show the
     prune-and-retrain loop with weight magnitudes."
   - "I just read the [paper title / arxiv link], make a video
     about the main idea."
4. **The agent writes the Manim script, updates the workflow,
   commits, pushes, and waits for CI.** When CI goes green, the
   agent gives you a link to download the rendered `.mp4`.
5. **You watch the video.** If you want changes ("slower", "more
   detail on step 3", "different colors"), just ask in plain
   language. The agent edits the script, re-pushes, CI re-renders.
   Iterate as many times as you want — each render is ~2 minutes
   on the free GitHub tier and costs $0.

You can do this from any device, including a phone, because the
agent is the one running commands. You just need to be able to
chat.

### Giving an agent access

The agent needs to be able to push commits to this repo. There are
three levels of access, in increasing order of trust and
decreasing order of friction:

**1. Paste a Personal Access Token (PAT) into the chat (simplest).**
   - Go to https://github.com/settings/tokens?type=beta
   - Click **Generate new token** → **Fine-grained**.
   - Resource owner: your account. Repository access: **Only select
     repositories** → `manim-experiments`.
   - Permissions: **Contents: Read and write** + **Actions: Read
     and write** (the agent needs Actions to read CI logs and
     trigger runs).
   - Generate, copy the `github_pat_...` string, paste it into
     the chat.
   - **Caveats:** the token is in the chat history. Rotate it
     (delete + regenerate) after each session you don't fully
     trust, or set a short expiry. Fine-grained scoping (above)
     limits the blast radius if it leaks.

**2. OAuth / GitHub App integration (safer, supported by some
   agents).** Some agents (including this one) can connect to
   GitHub via a one-time OAuth flow that doesn't expose the token
   to the chat. The agent surfaces a "Connect GitHub" button, you
   click it, you authorize the scope, and the agent gets a
   short-lived token. Revoke from https://github.com/settings/
   applications at any time.

**3. Local `gh` CLI auth (best for desktop agents).** If the
   agent runs on your machine (not in a browser), run
   `gh auth login` once. The agent will use the `gh` CLI which
   handles credentials securely. It can also use the device-code
   flow inline:
   `gh auth login --web --git-protocol https`.

For most "make me a video" sessions, **option 1 with a
fine-grained token limited to this single repo** is the right
balance of simplicity and safety. The agent only ever needs
`Contents: write` and `Actions: read` on this one repo.

### What to tell the agent on first contact

When you start a new chat, paste this (or similar) so the agent
knows the setup:

> I'm using https://github.com/AiCurv/manim-experiments for all my
> Manim animations. The pipeline is set up: there's a workflow
> that renders any `*.py` file at the repo root and uploads the
> `.mp4` as a workflow artifact. Read the README first, especially
> the "How to add a new animation" and "Agent Notes" sections.
> Then make me an animation of [TOPIC].

That single paragraph tells the agent: don't reinvent the
pipeline, don't install Manim locally, don't render and upload
manually — just write the script, update the workflow, push, and
poll CI.

---

## How to add a new animation (manually, without an agent)

1. **Add a script.** Create a new `.py` file in the repo root. Inside,
   define a `Scene` subclass (Manim convention: class name in
   `PascalCase`):

   ```python
   from manim import *

   class MyNewScene(Scene):
       def construct(self):
           square = Square(color=BLUE)
           self.play(Create(square))
           self.wait(1)
   ```

2. **Wire it into the workflow.** Open
   `.github/workflows/render_animation.yml` and add a matching
   `manim -qh ... <MyNewScene>` step + `actions/upload-artifact` step
   that points at the new `.mp4`. The existing `dspark_anim.py` step
   is the template — copy it and change the class name and output
   path on **both** lines.

3. **Commit and push.**

   ```bash
   git add my_new_anim.py .github/workflows/render_animation.yml
   git commit -m "feat: add <topic> animation"
   git push origin master
   ```

4. **Watch the run.** Go to the **Actions** tab, open the running
   workflow, and wait for it to finish. When it goes green, scroll
   to the bottom of the run page and download the artifact — a
   zipped `.mp4` you can play or share.

That's the whole loop. The pipeline assumes nothing about what you
animate.

## Repository layout

```
.
├── .github/
│   └── workflows/
│       └── render_animation.yml   # one render step per scene
├── dspark_anim.py                 # example script (Speculative Decoding)
├── .gitignore                     # allowlist: only animation files are tracked
└── README.md                      # this file
```

The repo root may contain other folders (`Articles/`, `Images/`,
`About.md`, `Downloads/`, etc.) that are part of the user's broader
workspace but are not part of the animation repo. They are excluded
from git by the allowlist in `.gitignore`. Don't commit them.

## Render locally (optional, fast iteration)

You can render on your own machine, but **the GitHub Actions runner
is the source of truth** — that is the environment the video is
shipped from. Use a local render for fast iteration, then push and
let CI render the final version.

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg freeglut3-dev libpango1.0-dev
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install manim

# Quick low-quality preview (~5–10× faster)
manim -ql my_new_anim.py MyNewScene

# Full 1080p60 (matches the CI output)
manim -qh my_new_anim.py MyNewScene
```

Output lands in `media/videos/<script>/1080p60/<SceneName>.mp4`, or
wherever you pointed `--media_dir`.

---

## Agent Notes

A short playbook for the next AI agent (or human) that opens this
repo to add or fix an animation. These are the things that actually
bit the original setup.

### 1. The CI run is the verdict, not the push

A successful `git push` only means GitHub accepted the commit. The
build can still fail. **Always wait for the workflow run to reach
`completed` with `conclusion: success` before telling the user
"done."** Watch the run, then either:
- confirm success and give the user the artifact download link, or
- download the run logs, find the failing step, fix it, push again,
  and re-watch.

The fastest ways to get logs:

```bash
# via gh CLI (after `gh auth login`)
gh run watch
gh run download <run-id>     # unzips logs into ./<run-id>/

# via API
curl -sS -H "Authorization: token $GH_TOKEN" \
  "https://api.github.com/repos/AiCurv/manim-experiments/actions/runs?per_page=1"

# full log zip
curl -sSL -H "Authorization: token $GH_TOKEN" \
  "https://api.github.com/repos/AiCurv/manim-experiments/actions/runs/<id>/logs" \
  -o logs.zip
```

### 2. Match the workflow step to the scene

The CI command and the upload path both hard-code the class name:

```yaml
- name: Render Animation
  run: manim -qh <script>.py <SceneName> --media_dir ./output
- name: Upload Video Artifact
  uses: actions/upload-artifact@v4
  with:
    name: <artifact-name>
    path: output/videos/<script>/1080p60/<SceneName>.mp4
```

When you add a new scene, change **all four** placeholders. A
mismatch between the rendered class and the upload path silently
uploads a stale or missing video. (`-qh` produces `1080p60/`, not
`1080p30/` — Manim always pairs `qh` with 60fps even though the
folder name could mislead you.)

### 3. The workflow renders one class at a time

The existing `render_animation.yml` runs `manim` once per scene. If
you want a single push to render N scenes, copy the `Render
Animation` + `Upload Video Artifact` pair N times. There is no
"render everything in this folder" job — by design, so each scene's
failure is isolated and doesn't block the others.

### 4. Manim CE uses British spelling for colors

`GRAY_A` does not exist. Use `GREY_A`. Same for any other `*GRAY*`
identifier — the library consistently uses `GREY`. A `NameError`
on a color constant is almost always this.

### 5. `VGroup` is not a `list`

`VGroup` has no `.index()`, no `.append()` (use `.add()`), and you
cannot use `len()`-style positional indexing. For index-aware
loops, use `enumerate`:

```python
for i, mob in enumerate(my_vgroup):
    target_pos = my_vgroup[i].get_center()
    mob.move_to(elsewhere)
    self.play(mob.animate.move_to(target_pos))
```

Capture the target position *before* mutating `mob` if the source
position depends on the group's current layout — moving a child of
a `VGroup` can reflow siblings.

### 6. Common Manim API footguns

These show up in stack traces often:

- `FadeIn(target_position=...)` — fine, but `target_position` is the
  *starting* position, not the destination. If you pass
  `target_position=obj.get_center()` and `obj` is at its own
  center, you get a stationary fade.
- `Text("...")` defaults to a `Pango`-rendered text without a
  custom font; if you need ASCII-only or non-default fonts, pass
  `font="..."` explicitly.
- `MathTex(...)` requires a working LaTeX install on the renderer;
  the GitHub runner ships with `texlive-latex-extra`-equivalent
  packages, so it works. Local rendering may need
  `sudo apt install texlive-full`.
- `self.wait(N)` is in seconds, not frames. `run_time=N` is also
  seconds. Don't confuse them with `60` for "60 frames."

### 7. The `.gitignore` is an allowlist

The repo root is shared with other personal files that should not
be committed (`Articles/`, `Images/`, `About.md`, `Downloads/`).
`.gitignore` denies everything (`*`) and then explicitly
allowlists the files that belong here. **When you add a new file
that should be committed** (a new script, a Dockerfile, a
`requirements.txt`, a `CHANGELOG.md`), add it to the allowlist or
`git add` will refuse with
`The following paths are ignored by one of your .gitignore files`.

The current allowlist:

```
!<your_script>.py          # add one line per new script
!README.md
!.github/
!.github/workflows/
!.github/workflows/render_animation.yml
```

### 8. Don't echo or persist credentials

When pushing via the GitHub API or `git push`, credentials end up
in `.git/config` if you put them in the remote URL. After the
push, reset the remote URL to the clean form so the credential
doesn't sit on disk:

```bash
git remote set-url origin https://github.com/AiCurv/manim-experiments.git
```

`cat .git/config` should show the URL without a
`x-access-token:...@` prefix. Use environment variables for
credentials (`$GH_TOKEN`); never `echo $SECRET` to "verify" they
are set.

### 9. Don't add a Dockerfile prematurely

A Dockerfile is **not necessary** for this workflow. The GitHub
Actions runner is already a clean, ephemeral Ubuntu environment
with the same system packages a Dockerfile would install
(ffmpeg, libpango, freeglut), and `actions/setup-python` + `pip
install manim` gives a deterministic Python install in ~60
seconds. Wrapping that in a Docker image adds build time, image
versioning, base-image CVE churn, and a "works on my machine"
mismatch with the runner.

Reach for Docker only if one of these becomes true:
- You start rendering animations that need GPU/CUDA (Manim GL,
  Cairo GL backends) and want to pin a specific driver stack.
- You want to render locally on macOS or Windows without dealing
  with per-platform Manim install steps.
- A scene needs a non-Python system dependency (e.g. a custom
  LaTeX package) that is painful to install on the runner.

### 10. Verifying an artifact

After a successful run, the artifact lives at
`output/videos/<script>/1080p60/<SceneName>.mp4` in the runner
workspace. To verify:

```bash
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=codec_name,width,height,r_frame_rate \
  <SceneName>.mp4
```

Expect `1920×1080`, `60/1` fps, h264. If any of those differ,
investigate — something in the render chain changed.

---

## License

Code in this repository is for personal use. The visual content of
any individual script is owned by its author; if you reuse or
republish an animation, credit the source material it explains
(whatever paper, concept, or idea the animation was built to
communicate).
