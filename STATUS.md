# Watch directory status

| Date | RFC | Env | Result | Rollback SHA |
|---|---|---|---|---|
| 2026-11-28 | RFC-WD-001 | DEV | E&OE notice on every page, with live methodology links for CrimeWatch, MediaWatch and TenderWatch. PublicFunds, PoliticianWatch and this directory have none, so no URL was added for them. noindex and `robots.txt` `Disallow: /` unchanged. Awaiting review. | 0549c45ca214fc7b37c5f71fdd4d4e783f31d90e |
| 2026-11-28 | RFC-WD-001 follow-up | DEV | Add PublicFunds and PoliticianWatch `methodology_url` links (`https://publicfunds.grokforum.site/method/` and `https://politicianwatch.grokforum.site/method/`). **Merge-order dependency:** those pages go live only after PublicFunds CHG-2026-084 (`edc8a232`) and PoliticianWatch CHG-PW-021 (`179975d2`) merge, so this directory must not merge before them. noindex and `robots.txt` `Disallow: /` unchanged. Awaiting review. | 339294bd232afb5d24e2df6c7ccac37add3ebe97 |
