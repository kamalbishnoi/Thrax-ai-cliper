"""
YouTube OAuth/upload integration starter.
Requires Google Cloud OAuth credentials and an authorized YouTube channel.
Set YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REDIRECT_URI.
"""
import os
from pathlib import Path

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def oauth_configured():
    return all(os.getenv(k) for k in
               ["YOUTUBE_CLIENT_ID","YOUTUBE_CLIENT_SECRET","YOUTUBE_REDIRECT_URI"])

def get_authorization_url(state="thrax"):
    if not oauth_configured():
        raise RuntimeError("YouTube OAuth credentials are not configured.")
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_config({
        "web":{"client_id":os.environ["YOUTUBE_CLIENT_ID"],
               "client_secret":os.environ["YOUTUBE_CLIENT_SECRET"],
               "auth_uri":"https://accounts.google.com/o/oauth2/auth",
               "token_uri":"https://oauth2.googleapis.com/token",
               "redirect_uris":[os.environ["YOUTUBE_REDIRECT_URI"]]}
    }, scopes=SCOPES, redirect_uri=os.environ["YOUTUBE_REDIRECT_URI"])
    url,_ = flow.authorization_url(access_type="offline", include_granted_scopes="true",
                                    prompt="consent", state=state)
    return url

def upload_video(video_path, title, description, tags, privacy="private"):
    raise RuntimeError(
        "OAuth callback/token storage must be configured before uploads are enabled. "
        "This starter intentionally does not pretend an upload succeeded."
    )
