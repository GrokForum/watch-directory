# Watch directory status

| Date | RFC | Env | Result | Rollback SHA |
|---|---|---|---|---|
| 2026-11-28 | RFC-WD-001 | DEV | E&OE notice on every page, with methodology links for CrimeWatch, MediaWatch and TenderWatch. PublicFunds and PoliticianWatch links were added in the follow-up row below; this directory has no methodology page of its own. noindex and `robots.txt` `Disallow: /` unchanged. | 0549c45ca214fc7b37c5f71fdd4d4e783f31d90e |
| 2026-11-28 | RFC-WD-001 follow-up | DEV | Add PublicFunds and PoliticianWatch `methodology_url` links (`https://publicfunds.grokforum.site/method/` and `https://politicianwatch.grokforum.site/method/`). **Merge-order dependency:** merge or publish only after https://publicfunds.grokforum.site/method/ and https://politicianwatch.grokforum.site/method/ both return 200 with a real method page live. noindex and `robots.txt` `Disallow: /` unchanged. | 339294bd232afb5d24e2df6c7ccac37add3ebe97 |
