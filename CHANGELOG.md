# Changelog

## [0.26.0] - 2026-12-02

### Features
- feat(config): filter tools by name with MCP_TOOLS and MCP_EXCLUDE_TOOLS (bd9feeb)

### Bug Fixes
- fix: keep the read-only lock last when the lifespan is re-entered (ad495f5)

### Documentation
- docs: drop hard-coded test count from AGENTS.md (80ce2b2)

### Chores
- chore(deps): bump cachetools to 8.0.4 (76a1212)
- chore(fleet): template v1.6.3 (7d5f7ad)


## [0.25.2] - 2026-11-30

### Bug Fixes
- fix: disable subscriptions/listen so capabilities match behaviour (7dcc52e)

### Chores
- chore(deps): weekly patch 2026-11-29 (2b8b5bd)


## [0.25.1] - 2026-11-23

### Features
- feat(release): list the GHCR image in the MCP registry (0333b99)


## [0.25.0] - 2026-11-23

### Tests
- test: assert URL hosts without substring matching (5a0c479)

### Chores
- chore(fleet): template v1.6.2 (e304791)
- chore(deps): weekly patch 2026-11-22 (00b028c)
- chore(deps): weekly patch 2026-11-15 (342d994)


## [0.24.0] - 2026-11-10

### Features
- feat(http): /health route (1d684d3)
- feat(config): MCP_TOOLSETS (9dc1fb0)

### Documentation
- docs: Claude Code plugin install (509128a)

### Chores
- chore(fleet): template v1.5.0 (991a28c)


## [0.23.0] - 2026-11-09

### Features
- feat: add server icon (registry and identity) (2b84eed)
- feat: cache hints and server identity (e3f64e0)

### Bug Fixes
- fix(annotations): require approval on destructive tools (8303089)
- fix(registry): title, websiteUrl and runtimeHint in server.json (5922ece)

### Documentation
- docs: link contributing and security policy (0e0a70e)

### Chores
- chore(fleet): template v1.4.1 (fcaabdf)
- chore(fleet): template v1.4.0 (c46b47f)
- chore(deps): weekly patch 2026-11-08 (0d47821)
- chore(deps): weekly patch 2026-11-06 (612bec9)


## [0.22.0] - 2026-11-06

### Features
- feat!: drop Python 3.10 (2267115)

### Bug Fixes
- fix(deps): refresh uv.lock for security advisories (6d878f9)

### Chores
- chore(fleet): template v1.3.0 (4aa295a)

### Other
- ci: pin reusable workflows to v1.3.1 (85945be)
- ci: pin reusable workflows to the 3.14-matrix release (aea78d3)


## [0.21.3] - 2026-11-04

### Bug Fixes
- fix(deps): bump authlib, certifi and dnspython for open security advisories (81afe1d)


## [0.21.2] - 2026-10-22

### Bug Fixes
- fix(transport): per-phase timeout, GET retries, clean startup (R2) (8144a62)

### Chores
- chore(fleet): template v1.1.1 (8b50620)


## [0.21.1] - 2026-10-21

### Chores
- chore: adopt the vish288/.github Copier template (v1.1.0) (56e8f0a)


## [0.21.0] - 2026-10-18

### Features
- feat(review): resolve draft note anchors from the MR diff (6e01b73)

### Bug Fixes
- fix(discussions): anchor inline discussions instead of silently posting body-only (00a836f)

### Documentation
- docs: describe signed rebase + fast-forward landing in AGENTS.md (b05ebd5)

### Tests
- test: isolate APPDATA alongside XDG_CONFIG_HOME in credential tests (4731af5)


## [0.20.2] - 2026-10-14

### Bug Fixes
- fix(ci): dispatch publish with RELEASE_PAT so reconcile's failure path fires (8f2a55e)
- fix(ci): dispatch-only publish.yml and wait for PyPI propagation (677d9f0)


## [0.20.1] - 2026-10-14

### Features
- feat(http): gate token-mode HTTP binds behind a bearer or loopback (ac12dab)

### Bug Fixes
- fix(ci): keep retry.sh stdout clean so captured ids aren't corrupted (8ffae69)
- fix(ci): create the release draft by id, no list-lookup race (45ba241)

### Documentation
- docs(read-only): align joint-review copy and HTTP bearer surface (1889c2c)
- docs(read-only): surface writes-or-read-only as a first-class choice (496e84b)

### Other
- ci: recoverable publish pipeline (split jobs, idempotent targets, reconcile) (1648e4b)
- build(docker): non-root image defaulting to locked read-only (6ac2f57)


### Notes
- Source distributions up to and including 0.20.0 accidentally bundled `mcp-publisher.tar.gz` (about 7.3 MB), the MCP Registry publisher binary that the publish workflow downloaded into the build tree before `uv build`. Wheels were never affected and `pip`/`uv` install the wheel, so there is no runtime impact and those versions are not yanked. The bundled file is a third-party build from modelcontextprotocol/registry (MIT, transitioning to Apache-2.0 per its LICENSE) and was redistributed without its licence text. From this release the build asserts that the sdist contains only tracked files.

## [0.20.0] - 2026-10-13

### Features
- feat(read-only): lock via MCP_READ_ONLY; hide write tools and prompts (dcd1a7b)


## [0.19.0] - 2026-10-13

### Features
- feat(errors): treat an unreachable GitLab instance as an expected failure (afa3b9b)

### Tests
- test: drop contract-row duplicates in test_tools and pin inline-discussion bodies (91fde94)


## [0.18.0] - 2026-10-12

### Features
- feat!: send tool results as structuredContent objects and drop the placeholder outputSchema (f261629)

### Bug Fixes
- fix: report gitlab_merge_mr_sequence partial failure via isError (927ab34)

### Tests
- test: harden mcp-gitlab suite — read-only gate, secrets, value sets, hermeticity (289130d)


## [0.17.0] - 2026-10-11

### Features
- feat!: report expected tool failures with isError (810a208)

### Bug Fixes
- fix: drop structuredContent from error results (628b0fa)

### Chores
- chore: gate releases on CI, sign release commits, pin mcp-publisher, deprecate token flags, cap deps (17a565a)


## [0.16.0] - 2026-10-10

### Bug Fixes
- fix: path-traversal guard, MR diffs endpoint, merge-sequence status (review 2026-10-06) (44761ab)


## [0.15.0] - 2026-10-06

### Features
- feat(auth): local OAuth sign-in for stdio (mcp-gitlab auth login) (66bb53d)
- feat: repository file and draft-note review tools (d6b5f00)

### Documentation
- docs: OAuth 2.1 usage guide (2db55b5)
- docs: list mcp-argocd in related servers and refresh counts (ef96516)


## [0.14.0] - 2026-10-06


## [0.13.0] - 2026-10-06

### Features
- feat(auth): opt-in OAuth 2.1 for the streamable-http transport (8d3a817)

### Documentation
- docs(resources): verify and correct shipped rules, guides and prompts (7224e0f)


## [0.12.2] - 2026-10-03

### Bug Fixes
- fix(deps): require fastmcp 4.0.10 for MCP 2026-07-28 (a3a6495)

### Documentation
- docs: complete STE-100 pass; tighten MCP 2026-07-28 wording (c095c55)
- docs: claim MCP 2026-07-28 support; AEO/SEO and STE-100 pass (825de6e)


## [0.12.1] - 2026-09-28

### Bug Fixes
- fix: close the closing-review findings on 0.12.0 (f653b53)


## [0.12.0] - 2026-09-27

### Refactoring
- refactor: shared annotation aliases and two small helpers in the tool module (f6a1723)
- refactor: inline one-caller client methods into their tools (6524678)
- refactor: drop unused mypy config and three one-caller helpers (8f6684a)

### Documentation
- docs: record the test-confidence and error-contract spec (1c18286)

### Chores
- chore: housekeeping remainder from the review pass (605c4a8)

### Other
- build: fix the derive script after the manifest change (4c1782d)
- build: derive the whole Gemini manifest from server.json (48ca1b0)
- build: derive gemini-extension.json and llms.txt instead of hand-maintaining them (4f547c2)
- deps: fastmcp 4.0.10 (8061107)


## [0.11.0] - 2026-09-26

### Features
- feat: report bugs as tool errors, keep the API envelope for expected failures (6d0c04a)


## [0.10.3] - 2026-09-25

### Tests
- test: pin the wire request, the failure envelope and the registry per tool (11ef4f7)
- test: share the through-Client fixtures and close every client (b1367ab)

### Chores
- chore: ignore the .internal tracker directory (4b6dc25)

### Other


## [0.10.2] - 2026-09-20

### Tests
- test: pin the HTML guard on the raw response path (8a3236a)

### Other


## [0.10.1] - 2026-09-20

### Bug Fixes
- fix: stop link checks reddening unrelated PRs, and unify project-URL parsing (611d5ae)


## [0.10.0] - 2026-09-20

### Bug Fixes
- fix: surface GitLab paging headers so list tools stop truncating silently (d68b3ee)

### Refactoring
- refactor: share response-body decoding between both request paths (ba79996)


## [0.9.7] - 2026-09-20

### Bug Fixes
- fix(deps): bump click to clear PYSEC-2026-2132 (a126341)


## [0.9.6] - 2026-09-20

### Chores
- chore(deps): bump anyio in the uv group across 1 directory (92af51b)


## [0.9.5] - 2026-09-20

### Bug Fixes
- fix(ci): changelog classified commits by whole message, not subject (418527e)

### Chores
- chore(deps): bump cryptography in the uv group across 1 directory (ce94c53)


## [0.9.4] - 2026-09-20

### Bug Fixes
- fix: correct error masking in merge sequence, tighten docs and messages (7b43094)

### Documentation
- docs: consolidate GEMINI.md into AGENTS.md (bcfb75f)

### Chores
- chore: ignore local 1Password plugin state (8d0b554)


## [0.9.3] - 2026-08-22

### Chores
- chore(deps): bump mcp in the uv group across 1 directory (fcf3ec8)


## [0.9.2] - 2026-07-08

### Chores
- chore(ci): bump actions/checkout from 6 to 7 (c32bdfb)
- chore(deps): bump pydantic-settings in the uv group across 1 directory (41a233e)


## [0.9.1] - 2026-06-16

### Documentation
- docs: fix doc drifts and bump server.json/gemini-extension.json in release workflow (458c169)


## [0.9.0] - 2026-06-16

### Features
- feat: accept full GitLab URLs in project_id and group_id params (3ef4c5a)

### Documentation
- docs: front-load actions and return values in tool descriptions (d36cde3)

### Chores
- chore(deps): bump python-dotenv from 1.2.1 to 1.2.2 (2637e5a)
- chore(deps): bump authlib from 1.6.8 to 1.6.12 (5ae17fc)
- chore(deps): bump cryptography from 46.0.5 to 48.0.1 (c465c53)
- chore(deps-dev): bump pytest from 9.0.2 to 9.0.3 (8ae0d3b)
- chore(deps): bump starlette from 0.52.1 to 1.3.1 (9701556)
- chore(deps): bump idna from 3.11 to 3.15 (472ce05)
- chore(deps): bump fastmcp from 3.0.1 to 3.2.0 (500c1b7)
- chore(ci): bump codecov/codecov-action from 5 to 7 (6337fa0)
- chore(deps): bump pyjwt from 2.12.0 to 2.13.0 (5749f9a)
- chore(deps): bump pygments from 2.19.2 to 2.20.0 (273640e)
- chore(deps): bump python-multipart from 0.0.22 to 0.0.31 (3a9fef7)
- chore(ci): bump softprops/action-gh-release from 2 to 3 (194e2c2)
- chore(deps): bump pyjwt from 2.11.0 to 2.12.0 (9c9ddd3)

### Other


## [0.8.0] - 2026-03-05

### Features
- feat: slim pipeline and job responses (#44) (f52a665)


## [0.7.1] - 2026-03-05

### Documentation
- docs: add Documentation Freshness rule to AGENTS.md (#43) (e06baa2)


## [0.7.0] - 2026-03-03

### Features
- feat: MR approval tools, startup logging, approval resources (#41) (c4bcf19)


## [0.6.11] - 2026-02-27

### Bug Fixes
- fix: shorten server.json description to <=100 chars for MCP Registry (#38) (f0b7456)


## [0.6.10] - 2026-02-27

### Bug Fixes
- fix: correct broken MCP Registry URLs (#37) (f170046)


## [0.6.9] - 2026-02-27

### Chores
- chore: improve SEO and discoverability (#36) (f9ed76d)


## [0.6.8] - 2026-02-27

### Bug Fixes
- fix: harden resource/prompt loading and add URL support (#34) (0e493ea)


## [0.6.7] - 2026-02-27

### Features
- feat: add MCP Registry auto-publish on release (977d699)


## [0.6.6] - 2026-02-25

### Bug Fixes
- fix: update installation gateway URLs to SPA route (#33) (df8e6cb)


## [0.6.5] - 2026-02-25

### Chores
- chore(ci): bump actions/checkout from 4 to 6 (#32) (bd0bf9b)
- chore(ci): bump astral-sh/setup-uv from 5 to 7 (#31) (c5c64a9)
- chore(ci): bump codecov/codecov-action from 4 to 5 (#30) (8542487)
- chore: add Dependabot for Python deps and GitHub Actions (#29) (a0d64ec)


## [0.6.4] - 2026-02-24

### Features
- feat: add Gemini CLI extension manifest and context (#28) (d048429)


## [0.6.3] - 2026-02-24

### Documentation
- docs: sync README structure across MCP repos (#27) (9088736)


## [0.6.2] - 2026-02-24

### Features
- feat: support GITLAB_PERSONAL_ACCESS_TOKEN and GITLAB_API_TOKEN env vars (#26) (4e7a80f)

### Other


## [0.6.1] - 2026-02-24

### Bug Fixes
- fix: disable FastMCP startup banner (#24) (e6f1d47)


## [0.6.0] - 2026-02-24

### Features
- feat(#22): add 5 MCP prompts for multi-tool workflows (#23) (1b136d0)


## [0.5.0] - 2026-02-24

### Features
- feat(server): MCP Builder compliance — immediate fixes (#20) (dc58850)

### Documentation
- docs: update AGENTS.md — add release workflow, fix stale info (9e6e4ea)

### Other


## [0.4.0] - 2026-02-23

### Other


## [0.3.1] - 2026-02-23

### Bug Fixes
- fix(ci): use temp files for blob creation to avoid ARG_MAX (#16) (5ffab9d)
- fix(ci): include uv.lock and CHANGELOG.md in release commits (#15) (0cb22e0)

