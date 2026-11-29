# Yub Intelligence v1

## Run
Download index.html and open it in a desktop browser. Alternatively serve this directory locally with python -m http.server 8765 and visit http://localhost:8765. No account, paid API, build, or network connection is needed for the dashboard. External research links open their respective sites. Local storage is browser/origin-specific; export snapshots regularly. Never commit private snapshots, credentials, or exported analytics to this public repo.

## TikTok-first research loop
1. Open https://ads.tiktok.com/creative/creativeCenter/trends?region=GB and explore relevant hashtags, videos and creators. Official usage guide: https://ads.tiktok.com/resources/help/article/how-to-use-trends?lang=en-GB.
2. Search Creator Search Insights inside the TikTok app and look at content gaps. Save actual observations and dates, not guessed search volumes. Research seeds (not verified current trends): McLaren F1, Ferrari F40, Porsche 959, Countach, unusual engineering and ownership rules.
3. Select relevant creators; for each promising post, manually capture its public URL, creator, topic, publication date, observation time and visible views. Include at least three other similarly aged posts from each creator. Revisit selected videos at 24 and 48 hours. Do not circumvent logins or collect restricted data.
4. Import snapshot JSON or enter the data. Compare breakout ratios and interval views/hour. Three comparison posts are a minimal exploratory baseline, not statistical proof; a matched sample may be biased. Record actual publication times if available; otherwise omit uncertain records.
5. Add original ideas and link independent measured breakout examples, trend evidence and search-gap evidence. The heuristic ranks production priority, not probability of virality. Validate claims, avoid copying footage and keep source links.
6. Export the idea queue; use the production brief with the existing Blender pipeline. Publishing remains a separate approval.

## Own-account integration
Metricool connector was successfully queried for the connected TikTok brand, returning 15 posts on 29 Nov 2026, with views, likes, comments and shares. Watch time/completion were null; they are not inferred. Request getAnalyticsDataByMetrics using TKPO02, TKPO03, TKPO05, TKPO06, TKPO07, TKPO08, TKPO09, TKPO10, TKPO13, TKPO15 in that order, and paste the returned rows object into the dashboard privately. Compact timestamps are interpreted in the browser timezone; use Europe/London for this account and check timestamp consistency. Alternatively enter TikTok Studio metrics manually or import normalized snapshot JSON. The dashboard has no direct API credentials and does not send your data to GitHub. The connector-to-browser transfer is currently manual.

## Limitations
TikTok Research API is limited to qualifying researchers: https://developers.tiktok.com/products/research-api/ . Display API requires app approval and authorized user scopes: https://developers.tiktok.com/docs/en/display-api-get-started . Creative Center is a permitted public research UI, not an unrestricted competitor API. No verified current automotive trend figures were accessible through public research in this session. No fake trend data is seeded.

## Verification
Core scoring, interval velocity, deduplication, missing data, validation, Metricool mapping and mocked-DOM rendering/persistence were checked on the exact source blob e4f783e9fcadb45b50b59a60d7532de1b5fe371d using Node (17 assertions passed). Actual Chromium navigation was blocked by administrator restrictions in the execution environment, so real browser end-to-end testing remains outstanding. Use test.cjs with Node for the reproducible mocked-DOM check. No paid API calls were used.
