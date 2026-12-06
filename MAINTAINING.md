# Maintaining the website

Live site: https://adityasissodiya.github.io/adityasissodiya/

This repository is also the GitHub profile repository, so `README.md` is shown on
https://github.com/adityasissodiya. Keep it short; website documentation belongs here.

## How it works

| Path | Purpose |
| --- | --- |
| `content/site.toml` | **All page content.** The only file to edit for routine updates. |
| `build.py` | Renders `content/site.toml` into `_site/` (Python 3.11+, standard library only). |
| `assets/style.css` | Styles (light and dark, responsive). |
| `scripts/check.py` | Checks anchors, that every content URL is on the page, and that assets load under `/adityasissodiya/`. `--external` also requests every external link. |
| `.github/workflows/pages.yml` | On every push to `main`: build, check, and publish `_site/` to the `gh-pages` branch. |
| `thesis-direction-notes.md` | Working notes on the thesis direction. In this repository but not on the website: only `_site/` is published, and `build.py` copies only `assets/` into it. Keep it out of `assets/`. |

GitHub Pages serves the `gh-pages` branch (Settings → Pages → Deploy from a branch →
`gh-pages` / root). Do not edit `gh-pages` by hand; it is overwritten on each deploy.

## Updating content

1. Edit `content/site.toml` (directly on GitHub is fine). Comments in the file explain each field.
2. When you have reviewed the statuses, set `site.status_date` to that day. The page shows it as
   "Last updated". Do not change it for typo or style fixes.
3. Commit to `main`. The workflow deploys within a minute or two; check the Actions tab if not.

To preview locally:

```sh
python3 build.py && python3 scripts/check.py
mkdir -p /tmp/preview && ln -sfn "$PWD/_site" /tmp/preview/adityasissodiya
python3 -m http.server -d /tmp/preview 8000   # open http://localhost:8000/adityasissodiya/
```

### Common edits

- **Paper accepted or published:** remove its `[[research]]` block and add a `[[publications]]`
  block (newest first). Keep code and preprint links.
- **New manuscript title:** replace `label`, update `label_note`, and remove the item from
  `to_confirm` and from `[todo]`.
- **Thesis direction:** edit `[direction]`, and set `as_of` when the framing changes (it is separate
  from `site.status_date`). Each `paper` must match the start of a `[[research]]` label or a
  `[[publications]]` title: its status label comes from that entry, and the build fails if there is
  no match. A kind may leave out `paper` and `paper_note` when no ongoing paper studies it. Its
  `to_confirm` items are repeated in `[todo]`.
- **Next actions:** edit `[[actions]]`. Keep `kind = "suggested"` until the action is agreed;
  then use `kind = "confirmed"` and set `target_date = "YYYY-MM-DD"`. Leave dates empty when unknown.
- **Courses:** fill `title`, `code`, `credits` from Ladok only. Canvas page numbers are not
  course codes. Use `code = "None"` for a course that has no code; `""` shows "To add". When a
  course is completed, set `status_key = "completed"` and update the
  credit totals in `[study]` from Ladok; the build checks that the numbers add up.
  Planned courses come from the ISP, with `status_key = "todo"` and `status_label = "Planned"`; an
  empty `code` on one shows a dash. Update `study.planned_note` when you recheck them.
- **Videos:** put the MP4 (H.264/AAC, under ~50 MB), a poster JPEG and a `.vtt` caption file in
  `assets/video/`, then add this line to the research entry, above its `[[research.links]]`:
  `video = { src = "assets/video/x.mp4", poster = "assets/video/x-poster.jpg", captions = "assets/video/x.en.vtt", title = "...", caption = "..." }`.
  Everything in `assets/` is published, whether or not the page links to it.
- **Documents (PDF):** put the file in `assets/docs/` and add it to a research entry as
  `url = "assets/docs/x.pdf"`; the build adds the base path. Before adding one, remove its metadata
  and black out email addresses and any link that grants access (for example a resubmission link
  that works without logging in). Emails printed from Outlook also hide the recipient's address in
  their links (SafeLinks URLs), so remove the links as well. Everything in `assets/` is published.
- **Landing video:** `[profile.video]` in `content/site.toml` shows a video under the profile text.
  It takes the same fields as above, plus an optional `transcript`. The current video has its
  captions burned into the picture, so it has no `.vtt`. If the narration changes, change the
  transcript to match. To replace the file, copy the new master without re-encoding. This keeps the
  picture and sound as they are, drops the metadata, and lets playback start during the download:

  ```sh
  ffmpeg -i master.mp4 -map 0 -map_metadata -1 -map_chapters -1 -c copy -movflags +faststart assets/video/site-landing.mp4
  ```

  The poster is the frame at 3.3 s, with the caption band below it (from y = 868 at 1080p) painted in
  the background colour, so that it does not show half a sentence.
- **Background photo:** set in the "Photo backdrop" block of `assets/style.css`, which also holds
  the part of the photo kept in view on wide screens (`50% 35%`). To replace the photo, run this
  from the repository root (needs Pillow). It overwrites both sizes and drops the metadata
  (date, device, any location) that should not be published:

  ```sh
  python3 - photo.jpg <<'EOF'
  import sys
  from PIL import Image, ImageOps
  im = ImageOps.exif_transpose(Image.open(sys.argv[1]))
  icc = im.info.get("icc_profile")
  im = im.convert("RGB")
  for w in (1500, 2400):
      im.resize((w, w * im.height // im.width), Image.LANCZOS).save(
          f"assets/aurora-{w}.webp", quality=75, method=6, icc_profile=icc)
  EOF
  ```
- **Status colours:** `status_key` is one of `preparation`, `exploratory`, `review`,
  `published`, `ongoing`, `completed`, `todo`. The visible text comes from `status_label`.
- **Never publish Overleaf share links** (`.../share#...`, `overleaf.com/read/...`): they grant access
  to anyone holding them. Use the plain `https://www.overleaf.com/project/<id>` address.
- **Private links:** add `access = "sign-in"` to links that need sign-in (Overleaf, Canvas, ISP).
  Listing a link does not grant access to it, but it does make the address public.
- **The ISP document:** never add the PDF, or text copied from it, to this repository. It holds
  personal details such as a personal identity number. Copy single facts into `content/site.toml`.

## Provenance of the current content (as of 28 October 2026)

- Statuses of ongoing work, the Casper collaboration and all working links: supplied by Aditya
  on 2026-10-28. The contents of Overleaf, Canvas and the ISP were not inspected for these.
- Project summaries for rescue-ois and Agents and access control: paraphrased from each public
  repository's README (checked 2026-10-28). The target venue and working title quoted there are
  marked "to confirm" on the page.
- Publication and thesis metadata: DiVA records diva2:1991066 and diva2:2020653, and the
  SCITEPRESS record for DOI 10.5220/0013130000003899. One-line summaries paraphrase the abstracts.
- EQuack (IEEE Internet of Things Journal): title, author order, article type and submission
  date (3 June 2026) from the journal's submission overview, supplied by Aditya on 2026-10-28.
  The one-line summary paraphrases the submitted abstract and the public licentiate thesis.
  Co-author emails, funding details and manuscript files are deliberately not published.
- EQuack's move to the Journal of Information Security and Applications: from the revised
  manuscript and its Overleaf project, supplied by Aditya on 2026-11-24. The share token in the
  supplied link was left out. The journal uses single-anonymized review, so the paper can be named.
  The one-line summary now paraphrases the revised abstract.
- rescue-ois manuscript title and author order: supplied by Aditya on 2026-10-28. On 2026-12-06
  Aditya asked to hide that paper (Command Succession under Intermittent Connectivity), which is
  no longer pursued. Its card, next action and to-do item were removed. Thesis direction no longer
  names a paper for "Which order binds"; its wording is unchanged. At Aditya's request, the two
  NCA 2026 PDFs the card linked now sit under the withdrawal paper's card, labelled as the
  earlier rescue-ois paper. The decision PDF was redacted on 2026-12-06 with `mutool`. The four
  LTU addresses and the workshop chair's address are blacked out, and the Outlook URL is gone from
  the page headers and the title metadata. Its three links are also gone: a mailto and two
  Outlook SafeLinks wrappers that carried the recipient's address. The unredacted version was
  published from 1 to 6 December 2026 and remains in git history.
- When Can Dispatch Treat a Rescue Assignment as Withdrawn?: status, next action and venue plan
  condensed from Aditya's supervisor update, supplied on 2026-12-06. It is a separate entry from
  the rescue-ois Command Succession manuscript, which that update did not change. The four
  scripted cases are the synthetic fixture in `withdrawal/` on the rescue-ois `withdrawal-draft`
  branch, not field data. The ISCRAM 2027 track, CoRe deadline (11 January 2027) and notification
  date (12 February 2027) were checked against the official call and important-dates pages on
  2026-12-06. ISCRAM reviews double-blind; its call asks for an anonymous submission and says
  nothing about naming the work elsewhere.
- Task-Scoped Authorization: working title, Casper Lundberg's LTU profile and the Overleaf
  project supplied by Aditya on 2026-10-28. The Overleaf share token in the supplied link was
  deliberately left out; the page links the plain project URL, which requires sign-in.
- Completed courses, credits, programme (SRTCYBFY, 240 hp) and registrations: Ladok, as
  supplied by Aditya on 2026-10-28. No grades are published. `build.py` fails if the completed
  courses do not add up to `study.course_credits`, or thesis + courses to `study.total_credits`.
- Thesis direction: wording supplied by Aditya on 2026-11-03.
- Current course (Programming for PhD students): title, 7.5 hp and that it has no course code
  supplied by Aditya on 2026-11-03; not checked against Ladok.
- Thesis supervisors are as listed in the thesis. Current doctoral supervisors, the course code
  D7042E, planned courses and the Spring 2028 degree target: ISP 2025/100:2, established 2026-10-16,
  supplied by Aditya on 2026-11-03. Aditya confirmed the target and which courses remain planned the
  same day. D7042E is from the ISP's planned-course table and matches LTU's course catalogue.
- Course code D7043E: LTU's course catalogue, confirmed by Aditya on 2026-11-03. The ISP's table of
  completed courses shows no code for either D7042E or D7043E.
- The self-study course title, "Agentic AI Security, Identity, and Access Control", is from its
  repository README; the ISP lists that course only by its repository address.
- Course changes supplied by Aditya on 2026-11-12, not checked against Ladok: TCS Introduction
  Course at SRT is ongoing and worth 4.0 hp (the ISP listed 1.5 hp); the self-study course is
  ongoing; Research methodologies and AI (4.5 hp) is a new ongoing course; Digital Product
  Passports is no longer planned. Course codes for these were not supplied.
- Background photo (`assets/aurora-*.webp`): supplied by Aditya on 2026-11-03 as `IMG_0659.JPG`;
  resized to WebP with its metadata removed.
- Portrait (`assets/aditya.jpg`): supplied by Aditya on 2026-11-17 as `file.enc` (a JPEG);
  resized to 480×480 with its metadata removed.

## Maintenance checklist (information still missing)

- [ ] Agreed scope and author list of the Task-Scoped Authorization paper (with Casper Lundberg)
- [ ] Doctoral thesis title and research questions
- [ ] Which ongoing papers will form part of the doctoral thesis
- [ ] Programming for PhD students: period, assessment deadlines
- [ ] Course credits required for the doctorate
- [ ] Next ISP review date
- [ ] Optional: code/data links for published papers, Google Scholar, CV
