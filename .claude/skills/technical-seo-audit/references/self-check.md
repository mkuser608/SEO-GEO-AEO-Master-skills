# Self-check

Run this before showing any result. A wrong finding costs more than a missing one, because someone may change a working site.

## 1. Write the findings as data

Save them as `findings.json` outside the website's repository. `python3 scripts/verify_findings.py --example` prints a complete example. Give every finding the smallest set of checks that would fail if the finding were wrong.

| Kind | Passes when | `expect` |
| :- | :- | :- |
| `status` | The first response has this code | `404` |
| `redirect_hops`, `final_url` | Redirects behave this way | `1`, or a URL |
| `canonical` | The only canonical is this URL | a URL, or `null` for none |
| `noindex` | A robots meta tag or header has it, or not | `true` or `false` |
| `title` | The title is this | text |
| `text_contains`, `text_lacks` | Visible text in the raw HTML | text |
| `html_contains`, `html_lacks` | Anything in the raw HTML | text |
| `jsonld_type`, `jsonld_lacks_type` | A type is in the JSON-LD | `Product` |
| `robots_blocks`, `robots_allows` | robots.txt decides this for a bot | `OAI-SearchBot` |
| `file_contains`, `file_lacks` | Source code, with `file` in place of `url` | text |

When no check fits, such as for Search Console data or a judgement about content, write `manual_evidence`: what you looked at, where and when.

## 2. Test them again

```bash
python3 scripts/verify_findings.py findings.json
python3 scripts/verify_findings.py findings.json --root path/to/repository   # for file checks
```

| Result | Do this |
| :- | :- |
| REPRODUCED | Keep it, then try to disprove it in step 3 |
| NOT REPRODUCED | Drop it, or find out what you misread. Never adjust the check only to make it pass |
| UNVERIFIED | Lower the confidence to "likely" or "needs access", and say why |
| BY HAND | Look at the evidence once more. The script did not test it |
| INVALID, or a FIX line | Correct the report and run it again |

Without Python, repeat each observation with a second method, such as `curl` after a browser.

## 3. Try to prove yourself wrong

The script confirms what you saw, not what you concluded. For every P0 and P1, answer these:

1. **Is there an innocent explanation?** Use the list under "Self-check" in SKILL.md.
2. **Does it hold for a second URL** of the same template, and is a healthy page free of it?
3. **Is it the cause or a symptom?** Merge findings that share one cause.
4. **Does the cited page say this?** Open it now. If you cannot, say that the rule comes from the registry and give its date.
5. **Would the fix break something that works?** Name what could go wrong.

If an answer is "I don't know", the finding is not confirmed.

## 4. Check the answer itself

- Every number has a source. Numbers you did not measure are removed.
- Facts, inferences and guesses are worded differently.
- What could not be checked is listed.
- Nothing promises rankings, traffic, indexing or AI citations.
- The person's actual question is answered in the first lines.

## 5. Say what happened

End the report with one line, using real counts:

```text
Self-check: 9 findings tested, 7 reproduced, 1 dropped, 1 lowered to likely. Not checked: Search Console, logs.
```

If you skipped the self-check or part of it, say so there.
