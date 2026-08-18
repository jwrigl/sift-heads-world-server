"""Mock save/login server for Sift Heads World: Act 1.

Serves plain application/x-www-form-urlencoded bodies (LoadVars-style), not JSON,
since that's what the AS2 client actually speaks. Run with sudo (needs port 80,
matching the /etc/hosts redirect for siftheads.net -> 127.0.0.1) via:

    sudo $(which uvicorn) main:app --host 0.0.0.0 --port 80
"""

from datetime import datetime
from urllib.parse import urlencode

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

from db import get_save, put_save

app = FastAPI()


async def _collect_fields(request: Request) -> dict:
    fields = dict(request.query_params)
    if request.method == "POST":
        form = await request.form()
        fields.update(dict(form))
    return fields


def _log(label: str, fields: dict):
    print(f"[{datetime.now().isoformat(timespec='seconds')}] {label}: {fields}")


@app.post("/shw/save.php")
async def save(request: Request):
    fields = await _collect_fields(request)
    user = fields.get("user") or "default"
    _log(f"SAVE submit={fields.get('submit')} user={user}", fields)
    put_save(user, fields)
    # frame_29/frame_42 never register an onLoad callback for this call (fire-and-forget),
    # so the response body genuinely doesn't matter -- but return something valid anyway.
    return PlainTextResponse("", media_type="text/plain")


@app.api_route("/shw/load.php", methods=["GET", "POST"])
async def load(request: Request):
    fields = await _collect_fields(request)
    user = fields.get("user") or "default"
    _log(f"LOAD submit={fields.get('submit')} user={user}", fields)

    state = get_save(user)
    payload = state.model_dump()
    payload["reaction"] = "Success"  # DefineSprite_738/frame_50 login gate

    body = urlencode(payload)
    return PlainTextResponse(body, media_type="text/plain")
