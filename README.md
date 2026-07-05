# manim-experiments

A self-sustaining Manim (Community Edition) animation workspace. Every
animation script in this repo is rendered by **GitHub Actions on every push
to `master`** using the same Ubuntu + Python 3.11 + Manim CE environment,
and the finished 1080p60 `.mp4` is uploaded as a workflow artifact you can
download from the run page.

The first script, `dspark_anim.py`, renders a side-by-side comparison of
traditional autoregressive decoding vs. DeepSeek's **DSpark** (Speculative
Decoding: a small draft model proposes a block of tokens, the large target
model verifies them all in one parallel pass, and any token that fails
verification causes a cascade rejection of everything after it).

## Repository layout

```
.
├── .github/
│   └── workflows/
│       └── render_animation.yml   # CI: render every script on push
├── dspark_anim.py                 # the only animation script so far
├── .gitignore                     # allowlist: only animation files are tracked
└── README.md                      # this file
```

## Render the existing animation (GitHub)

Nothing to install locally. Just:

```bash
git add dspark_anim.py
git commit -m "tweak: ..."
git push origin master
```

Then go to **Actions → Render Manim Animation** to watch the render
progress. When it succeeds, scroll to the bottom of the run page and
download the artifact `dspark-explanation-video` (a zipped `.mp4`).

You can also trigger a render without pushing from the **Run workflow**
button on the Actions tab.

## Add a new animation

1. Add a new `*.py` file alongside `dspark_anim.py`. Define a class that
   extends `Scene` (Manim convention: class name in `PascalCase`).
2. Extend `.github/workflows/render_animation.yml` so it renders your new
   class and uploads the matching artifact. The current workflow is
   parameterised on the class name and the artifact path — keep the same
   pattern for new scenes.
3. Push. The action renders and uploads the video.

## Render locally (optional, fast iteration)

You can render on your own machine, but **the GitHub Actions runner is
the source of truth** — it uses the same pinned Python 3.11 and Manim CE
that the user expects, so always re-verify there before declaring
something done.

```bash
sudo apt-get update
sudo apt-get install -y ffmpeg freeglut3-dev libpango1.0-dev
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install manim

# Quick low-quality preview (~5–10× faster)
manim -ql dspark_anim.py DSparkVersusTraditional

# Full 1080p60 (matches the CI output)
manim -qh dspark_anim.py DSparkVersusTraditional
```

The output `.mp4` lands in `media/videos/<script>/1080p60/<SceneName>.mp4`
by default, or wherever you pointed `--media_dir`.

---

## Agent Notes

A short playbook for the next AI agent (or human) that opens this repo
to add another animation. These are the things that actually bit us.

### 1. The CI is the source of truth

We don't trust a local `manim` render as proof that the animation works.
The GitHub Actions runner uses a clean Ubuntu 24.04 + Python 3.11 + Manim
CE install, and that is the environment the video is shipped from. After
you change a script, push and let CI render it. If you want a local sanity
check first, use `-ql` for speed, but the build is the verdict.

### 2. Match the workflow to the scene

The CI command and the artifact path both hard-code the class name:

```yaml
- name: Render Animation
  run: |
    manim -qh dspark_anim.py DSparkVersusTraditional --media_dir ./output
- name: Upload Video Artifact
  uses: actions/upload-artifact@v4
  with:
    name: dspark-explanation-video
    path: output/videos/dspark_anim/1080p60/DSparkVersusTraditional.mp4
```

When you add a new scene, change **both** lines to your new class name.
A mismatch between the rendered class and the upload path silently
uploads a stale or missing video. (`-qh` produces `1080p60/`, not
`1080p30/`, despite the file sometimes being labelled 60fps elsewhere.)

### 3. Manim CE uses British spelling for colors

`GRAY_A` does not exist. Use `GREY_A`. Same for any other `*GRAY*`
identifier — the library consistently uses `GREY`. If a stack trace
says `NameError: name 'GRAY_A' is not defined`, this is why.

### 4. `VGroup` has no `.index()` method

This bit us on the first run:

```python
self.play(obj.animate.move_to(token_objects[token_objects.index(obj)].get_center()))
```

`token_objects` is a `VGroup`, not a list — it has no `.index()`. Use
`enumerate` and capture the target position **before** you mutate
`obj.move_to(...)` (mutating during the loop also caused subtle
drift):

```python
for i, obj in enumerate(token_objects):
    target_pos = token_objects[i].get_center()
    obj.move_to(draft_box.get_center())
    self.play(obj.animate.move_to(target_pos), run_time=0.25)
```

### 5. Watch CI before declaring victory

When you push, **wait for the GitHub Actions run to finish before
responding to the user.** A push is not "done" — the build is. Watch
the run, then either:
- confirm success and give the user the artifact download link, or
- download the run logs (`gh run download` or the Actions UI), find
  the failing step, fix it, push again, and re-watch.

The fastest way to grab logs is via the API:

```bash
# 1. trigger
curl -X POST -H "Authorization: token $GH_TOKEN" \
  "https://api.github.com/repos/AiCurv/manim-experiments/actions/workflows/render_animation.yml/dispatches" \
  -d '{"ref":"master"}'

# 2. poll
curl -sS -H "Authorization: token $GH_TOKEN" \
  "https://api.github.com/repos/AiCurv/manim-experiments/actions/runs?per_page=1"
```

Or use the GitHub CLI: `gh run watch`.

### 6. Cascade rejection is a `VGroup` membership test, not an index

The DSpark scene has a key moment: when token #3 ("much") fails
verification, every token after it is also rejected by the target
model, even ones that would have been correct. The animation builds
this with a `VGroup` of "rejected" marks and a `for` loop that adds a
mark to every token with `i >= fail_index`. Keep the logic in
`enumerate` form (`for i, obj in enumerate(token_objects)`) so the
condition is readable and correct.

### 7. The `.gitignore` is an allowlist, not a denylist

This repo's root is shared with other personal files (Articles/,
Images/, About.md, Downloads/, etc.) that should not be committed. The
`.gitignore` denies everything (`*`) and then explicitly allowlists
the animation files. **When you add a new file that should be
committed** (e.g. another script, a Dockerfile, a `requirements.txt`,
or a `README.md`), add it to the allowlist or `git add` will refuse
with `The following paths are ignored by one of your .gitignore files`.

The current allowlist:

```
!dspark_anim.py
!README.md
!.github/
!.github/workflows/
!.github/workflows/render_animation.yml
```

### 8. Don't echo secret values

When pushing via the GitHub API or `git push`, credentials end up in
`.git/config` if you put them in the remote URL. After the push, reset
the remote URL to the clean form so the credential doesn't sit on
disk:

```bash
git remote set-url origin https://github.com/AiCurv/manim-experiments.git
```

`cat .git/config` should show the URL without a `x-access-token:...@`
prefix. Use environment variables for credentials (`$GH_TOKEN`),
never `echo $SECRET` to "verify" them — just trust that they're set.

### 9. Container question: do you need Docker?

A Dockerfile is **not necessary** for this workflow. The GitHub
Actions runner is already a clean, ephemeral Ubuntu environment with
the same system packages the Dockerfile would install (ffmpeg,
libpango, freeglut), and `actions/setup-python` + `pip install manim`
gives a deterministic Python install in ~60 seconds. Wrapping that
in a Docker image would add an extra build layer, slow CI down, and
give no real reproducibility win because the Dockerfile's base image
and the runner's image would still need to be reconciled.

Reach for Docker only if one of these becomes true:
- You start rendering animations that need GPU/CUDA (Manim GL, Cairo
  GL backends) and want to pin a specific driver stack.
- You want to render locally on macOS or Windows without dealing with
  the per-platform Manim install dance.
- A scene needs a non-Python system dependency (e.g. a custom LaTeX
  package) that is painful to install on the runner.

None of those apply yet, so the current setup stays.

### 10. Verifying the artifact

After a successful run, the artifact lives at
`output/videos/dspark_anim/1080p60/<SceneName>.mp4` in the runner
workspace. To verify locally:

```bash
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=codec_name,width,height,r_frame_rate \
  DSparkVersusTraditional.mp4
```

Expect `1920×1080`, `60/1` fps, h264, and a few seconds long.

---

## License

Code is for personal use. DeepSeek and the "DSpark" name belong to
DeepSeek AI; this animation is an educational explanation of the
publicly described Speculative Decoding technique.
