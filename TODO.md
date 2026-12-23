# TODO: windytranslate (Python client)

WAVE 1 (Grant GO 2026-11-17): this repo is PARKED. Read kit-army-config doctrine/07-FOCUS-WAVE-1.md first.

Owner of every line: the Windy Translate team unless a line names someone else.
Read this first at every session start and turnover. A promise or date that names this team goes in here the same day. Line standard: `- [ ] what · OWNER · ADDED · DUE · STATUS · SOURCE`; done lines `- [x] what · OWNER · ADDED · DONE · PROOF` move to Done.
Items leave only into Done (shipped and tested) or by a recorded owner decision saying why.

**WE ARE LIVE. NOT A SANDBOX.** (owner's standing rule, 2026-11-06). Build and ship for real. What does not change: don't break what's live (every change has a way back), say only what's true, and every production release has an owner's go.
The owner's gates before any big marketing push, in order: (1) the owner and a few friends use everything and call it solid; (2) record-keeping works end to end (ledger, signed documents, support email, sign-up); (3) an attorney reviews the legal documents; (4) every credential is renewed; (5) then the marketing spend.

## Now

- [ ] Publish 0.1.1 to PyPI · OWNER Windy Translate · ADDED 2026-12-23 · STATUS ready; waits for Windy Boss's go, then Windy Git's one-job runner · SOURCE Mac stranger run 2026-12-23

Honest state (2026-12-23): version 0.1.0 is on PyPI (published 2026-10-01). Main is 0.1.1, not published: it finds codes in capitals (#13), warns about characters a model cannot read (#15), and keeps Intel Macs on NumPy 1. The PyPI page of 0.1.0 still calls the hosted API "early access, free in beta"; there is no such API, and only a release corrects that page. Publishing is manual only (release.yml, run by hand from a v* tag).


## Waiting on


## Later


## Branches

Checked 2026-11-09. Besides `main`: only this PR's branch (merge, then delete).

Gone, each tip kept by a tag: ci/tests-on-every-pr (#1) -> archive/ci-tests-on-every-pr-20261104; docs/todo-md (#2) -> archive/docs-todo-md-20261104; docs/todo-compress-20261104 (#3) -> archive/docs-todo-compress-20261104-20261107 (= #3's merged head 791e30cd).

## Done (last 30 days)

- [x] STRUCK: Rename this repo windytranslate-python -> windy-translate-python (repos named like their team): first count every reference to the old name (CI lists, scripts, site links, uptime checks, docs), then rename in a planned batch with a before/after check; GitHub redirects the old URL. The PyPI package keeps the name windytranslate. · OWNER Windy Translate · ADDED 2026-11-06 · STRUCK 2026-12-22 · PROOF tracked once, in windy-translate TODO.md; one row a promise · SOURCE owner decision 2026-11-06
- [x] STRUCK: A public "Windy Translate" tile in the Windy Fly apps (badge: developer) linking to windytranslate.com, the developer side that this package belongs to; nothing changes here for it; done when the tile is live · OWNER the Windy Fly app teams · ADDED 2026-11-06 · STRUCK 2026-12-22 · PROOF tracked once, in windy-translate TODO.md; one row a promise · SOURCE owner decision 2026-11-06
- [x] STRUCK: A client for a hosted Windy Translate API; the hosted developer API does not exist yet · OWNER Windy Translate · ADDED 2026-11-04 · STRUCK 2026-12-22 · PROOF tracked once, in windy-translate TODO.md; one row a promise ("Developer API") · SOURCE TODO.md 2026-11-04
- [x] Catch-up TODO PR merged to main (the we-are-live line, the gates, the line standard) · OWNER Windy Translate · ADDED 2026-11-06 · DONE 2026-11-07 · PROOF #4 5033da66
- [x] Deleted the merged branch docs/todo-compress-20261104 (#3) after the tip check · OWNER Windy Translate · ADDED 2026-11-07 · DONE by 2026-11-09 (tag dated 2026-11-07) · PROOF tag archive/docs-todo-compress-20261104-20261107 = #3 head 791e30cd; branch absent on origin (read 2026-11-09)
- [x] TODO.md re-dated · OWNER Windy Translate · ADDED 2026-11-04 · DONE 2026-11-05 · PROOF #3 840732a1
- 2026-11-04: #2 TODO.md + CLAUDE.md line (ad8f926); ci/tests-on-every-pr (#1) deleted after re-checking tip = merged PR head = archive tag archive/ci-tests-on-every-pr-20261104.
- 2026-10-28: #1 tests run on every PR; PyPI release is manual only and refuses unless run from a v* tag; workflow guards parse the YAML.
