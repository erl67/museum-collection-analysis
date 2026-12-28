# Website preparation

The AviList chat prepares the bird page locally each time it finishes an update.
Follow [the project instructions](../AGENTS.md) and use the
[AviList regression checks](../WEBSITE_HANDOFF.md#regression-checks-by-version)
where applicable. The owner runs the website publisher.

## AviList v2026 · follow-up on 882 records

The [standalone page](review/index.html) and the local copy at
`ericlaslo-website/dist/research/avilist/index.html` passed validation. The owner’s
`python publish_webpage.py publish --web-only` includes the prepared page and
selected dodo before the Research directory and homepage. No files were uploaded.

- Standalone HTML with the [shared layout](../review-style/README.md) · 8,227,088 bytes · SHA-256 `c413cf6bf56d33c196d41f3a488cef79d7e670e1c67c70ffb818429462fdb431`
- Website HTML · 8,227,194 bytes · SHA-256 `36d13f469b92abf76cf166c62aecb3072cb823c7cae675680ca2790996ee6acb`
- Dodo · both embedded icons match `assets/flamingo.svg`. Both cards use `v=d26f07f1`.
- Specimen URLs · Open `?record=P4`, `?S11606` and the earlier `#record=E841`. Copy an address and reopen it on the same host. Follow E841 to P57348, then go Back. Both `?37` and `?CM37` should offer A37, E37, F37, P37 and S37. Check a return to the bookmarked Types list too.
- Embedded data · The 554 reviewed records retain their earlier evidence. All 206,823 other records keep their comparisons, including the 27 previous skin rechecks. The five related Lake County jays retain the earlier proposal and reasoning.
- Bird Literature Checkpoint 47 · The embedded lookup matches all 5,852 catalogue numbers with individual evidence. The 655 additions include 119 in Updates. The taxonomy payload is unchanged. Check the round trips for E5015 (R269), P117294 (R270) and P117452 (R271). E3760 remains a strong candidate and E9099 remains unresolved in R215. A1 has no evidence link.
- Default list · 206,753 named records, 30,412 updates, 1,750 in Review and 93 Unresolved. Choose **More filters → Catalogue entries → Include all entries** for all 207,377 and 485 Unresolved. No type status changed.
- Consolidated view · The opening list has 13,750 comparisons. Updates has 2,887. Review has 514. Look up P25907 and choose **All records under this ORNIS name**. One family change covers 50 skins. Look up a number within that group, open it and verify the link and the Back button. **Copy all numbers** and the CSV should still include all 50. Clear **Consolidate records** to see individual entries. P127402 and P127404 must remain separate. The [browser checks](scripts/check-consolidation.mjs) also compare the shared explanations and citations, narrow the group for A1 to 195 skins and check literature and egg links on the selected specimen.
- Latest round · `#research=nonmixed` selects 683 records in 304 comparisons. `#research=priority` shows all 554 checks, `#research=priorityplaced` the 199 proposals in 49 comparisons and `#research=priorityheld` the other 355. Check `#research=prioritydirect` for 25, `#research=prioritynames` for 34, `#research=priorityseries` for 13 and `#research=prioritypop` for 127. Verify P166242, E2864, P123187 and the shared T-12297 on P168450 and S12186.
- Earlier large groups · `#research=largest` selects 605 records across 29 starting groups. `#research=largeten` shows 479. `#research=largeplaced` shows 175, including 163 updates and 12 matches. `#research=largepop` shows 90 conditional placements, `#research=largecards` 41 based on egg slips, `#research=largenames` 16 recorded-name mappings and `#research=largemono` 28 monotypic placements. `#research=largeheld` selects the original 430 holds, including 27 now placed. Verify E7957 and N046, P71504 and 0729, Peterson’s series for P162463 and the two cross-referenced preparations of the Eighty Four bird (P154589 and S9770).
- Earlier skin review · `#research=skins27` selects 27 held records. `#research=partial27` selects two Hermit Thrushes and two Kentish Plovers with subspecies open. `#research=species27` selects 23 with species open. The disposition filters `transfer27`, `missing27` and `blank27` select 15, six and six. Filter the last set to the Philippines for two records. Test the Aldrich scan on P130721, Buffalo O10145 on P10149 and the four scrub-jay comparisons on P1806.
- Previous round · `#research=skins29` selects 29. `#research=placed29` selects P127402 and P127404. `#research=lakejays` selects seven conditional California Scrub Jay proposals. P127376 preserves the former Woodhouse’s proposal. Check the links to Pitelka p. 397 and AviList 1099. The 109-column export retains the Lake County fields and six fields for each of the two ranked reviews.
- Earlier rounds · `#research=skins35` selects 35. `#research=placed35` selects six, `#research=records35` selects four and `#research=names35` selects two. Check the expedition evidence on P122881, 1099 on P127212 and the topotype note on P108113. `#research=placed39` selects two conditional population proposals and two translations of recorded names. `#research=skinsheld` selects 27 including the two plovers in `#research=partial39`. The earlier `#research=placed49` still selects ten.
- Record checks · P165502 shows “Clapper Rail” and “New species: crepitans”. Rallidae appears only on the ORNIS side of the list. A39 shows “Strong-billed Woodcreeper” and “New family: Furnariidae”. On P4708, check the two separate proposed values *striolatus* and *antioquiae*. S2067 displays Undated and preserves 1560 in a note. The first three years are 1842, 1845 and 1859. Check the year controls again with the four `#research=records35` placements selected.

Two runs of `python publish_webpage.py prepare --avilist` produced identical
files. Local tests covered desktop and phone layouts at `/research/avilist/` and
`/birds/research/avilist/`, keyboard navigation, filters, record links, source links,
the exact footer, CSV downloads, intercepted analytics and the explicit web-only
file list. The shared specimen-link test now waits for the missing-record dialog to close before checking the address. The CSV exports and working notes stay out of the website.
