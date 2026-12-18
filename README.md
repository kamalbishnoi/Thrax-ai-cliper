# THRAX AI CLIPPER — Personal starter

Mobile-friendly FastAPI/Docker starter for GTA V, BGMI, Free Fire and Valorant.

## What is included
- Upload gameplay recordings.
- Separate game keyword profiles.
- OCR keyword baseline for possible headshot/kill/win indicators.
- Automatic context-window vertical MP4 rendering (1080x1920).
- Job list and clip links.
- AI metadata endpoint: title, description, tags and hashtags. Configure `OPENAI_API_KEY` for generated drafts; otherwise a generic editable fallback is returned.
- YouTube OAuth configuration status and authorization URL scaffold.

## Important limitations — read before deployment
This is NOT a trained high-accuracy gaming AI model. OCR keyword matching is only a baseline and may miss events or misclassify HUD text. Audio/visual activity classifiers, per-game HUD region profiles, labelled training data and validation metrics still need to be implemented. The UI does not claim that every generated segment is a confirmed highlight.

YouTube upload is NOT active yet. A secure OAuth callback, encrypted token persistence, refresh-token handling, upload endpoint, quota/error handling and Google Cloud project verification/configuration are required. The current upload function deliberately raises an explanatory error rather than pretending to publish.

The current processing uses FastAPI background tasks, which are not durable. For reliable long jobs, add a separate worker/queue (e.g. Redis + RQ/Celery) and persistent disk. Do not expose this personal prototype publicly without authentication, rate limits, file validation, HTTPS and secret management.

## Deploy on Render (Android browser)
1. Extract this ZIP on your Android phone.
2. Create a NEW GitHub repository named `thrax-ai-clipper`; upload the extracted files and folders to its root.
3. In Render, create a Web Service from that repository.
4. Choose Docker runtime. Dockerfile path: `./Dockerfile`; leave root directory blank.
5. Add a persistent disk mounted at `/data` if your plan supports it.
6. Add environment variables from `.env.example`. Never commit real API keys.
7. Deploy. Open the Render URL.

Free instances may sleep, restart, run out of memory or lack persistent disk. Long/high-resolution video jobs may fail. Test with a short, small recording first.

## AI accuracy roadmap
For each game, collect recordings with known timestamps for headshots, kills, clutch/wins and false-positive examples. Crop the game's actual HUD/kill-feed regions; tune OCR preprocessing and per-game templates; add visual/audio event models; score candidate windows; evaluate precision/recall on held-out recordings. Keep a manual review step until measured accuracy is acceptable.

## YouTube API setup roadmap
Create a Google Cloud project, enable YouTube Data API v3, configure OAuth consent and a Web application OAuth client. Add the exact redirect URI for the deployed service. Then implement `/oauth/callback`, securely store refresh tokens, and add resumable `videos.insert` uploads with privacy status. Do not ask users to share OAuth secrets in chat.
