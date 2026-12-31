# The page

Save it as `plans/<name>/page.md` in the folder that holds the repository's main checkout, so it never ends up in a pull request. For `~/repos/shop/api` that is `~/repos/shop/plans/<name>/page.md`. The map, mock-ups and proof go beside it.

Keep it to one page. Plain words, no code. Someone who has never opened the repository should be able to approve it. Leave out an empty section.

```markdown
# <Name>

Approved: no

<One or two sentences: who needs this, and what gets better for them.>

## New
- <something people can do that they can't do today>

## Changes from today
| Today | New |
| --- | --- |
| <what happens now, including things people rely on without noticing> | <what happens instead> |

## Decisions
| Question | Who decides | Answer |
| --- | --- | --- |
| <question> | You | <what they answered> |
| <question> | Legal | **Open.** Piece 2 waits for it. |
| <question> | Operations | **Open.** Nothing waits for it. |

## Stage choices
| Stage | Agent | Model and effort |
| --- | --- | --- |
| Plan | <agent> | <configured default or model ID and optional effort> |
| Build | <agent> | <...> |
| Review | <agent> | <...> |
| Test | <agent from another vendor> | <...> |

## Pieces
| # | What works when it's done | Status |
| --- | --- | --- |
| 1 | <works on its own, from screen to database> | Can start now |
| 2 | <...> | Waits for Legal |

[Mock-up](mockup.html) · [How it works today](map.md)
```

- **Changes from today** is the section that catches surprises. Take it from the map: every row there that behaves differently afterwards gets a row here.
- **Pieces**: put the one that proves the riskiest part first.
