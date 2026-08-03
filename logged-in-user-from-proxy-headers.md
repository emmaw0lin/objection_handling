# Getting the logged-in user from proxy identity headers

Instructions for adding "who is using this app" to a web app that sits **behind an
authenticating proxy** (SSO / oauth2-proxy / access gateway). Ported from the
Value Pyramid app (FastAPI + Jinja), but the pattern is framework-agnostic.

## The idea

The app itself does **no auth**. Every request that reaches it has already been
authenticated by a proxy in front of it, and that proxy injects the user's identity
as request headers. The app just reads a header — there is no login code, no session,
no token verification, no user table.

```
browser ──▶ auth proxy (SSO)  ──▶ your app
             adds headers:          reads header:
             x-forwarded-user            ↓
             x-forwarded-email        "mmaddex"
             x-forwarded-preferred-username
```

## Step 1 — Discover the actual header names (do this first)

Header names differ per proxy. Don't guess — look. Add a **temporary** debug route
that dumps all incoming headers, deploy it, hit it in a browser while logged in,
and read the output.

```python
# TEMPORARY — remove before you ship
@app.get("/headers")
async def headers(request: Request) -> JSONResponse:
    return JSONResponse({"headers": dict(request.headers)})
```

Equivalents: Express `res.json(req.headers)`, Flask `dict(request.headers)`,
Rails `request.headers.to_h`, Go `r.Header`.

Look for one of these families in the dump:

| Header | Emitted by | Contains |
|---|---|---|
| `x-forwarded-preferred-username` | oauth2-proxy | short username, e.g. `mmaddex` |
| `x-forwarded-user` | oauth2-proxy | user id / subject |
| `x-forwarded-email` | oauth2-proxy | full email |
| `cf-access-authenticated-user-email` | Cloudflare Access | full email |
| `x-goog-authenticated-user-email` | Google IAP | `accounts.google.com:user@x.com` |
| `x-ms-client-principal-name` | Azure App Service / Easy Auth | UPN |
| `tailscale-user-login` | Tailscale serve/funnel | email |

**Delete the debug route once you know the name.** It leaks internal headers,
including any auth tokens the proxy forwards.

## Step 2 — Read the header where you need the user

Read it off the request object at the point of use. Header lookup is
case-insensitive in most frameworks (Starlette, Express, Rails), so lowercase is fine.
Always supply a default and strip whitespace — the header is absent in local dev.

```python
from fastapi import Request

@app.post("/research")
async def start_research(request: Request, company_name: str = Form(...)):
    created_by = request.headers.get("x-forwarded-preferred-username", "").strip()
    ...
```

If you want this in more than one route, wrap it once:

```python
def current_user(request: Request) -> str:
    """Username injected by the auth proxy; '' when running locally."""
    return request.headers.get("x-forwarded-preferred-username", "").strip()
```

...and in FastAPI you can inject it as a dependency:

```python
from fastapi import Depends

@app.post("/thing")
async def create_thing(user: str = Depends(current_user)):
    ...
```

## Step 3 — Delete the manual "your name" input

The whole point is that the user no longer types who they are. Remove:

- the form field from the template

  ```html
  <!-- delete -->
  <div class="field narrow">
    <label for="created_by">Your name</label>
    <input id="created_by" name="created_by" type="text" placeholder="optional">
  </div>
  ```

- the corresponding form parameter in the handler (`created_by: str = Form("")`)

Keep the *storage* field — only the input goes away.

## Step 4 — Thread the value through and display it

Attribution is most useful when it survives to the record and the UI:

1. Pass it into whatever object represents the work (`Job(created_by=...)`).
2. Copy it onto the persisted record (`ResearchRecord(created_by=job.created_by)`),
   with a `created_by text` column in the schema.
3. Render it defensively — it can be empty:

   ```jinja
   {% if r.created_by %} · {{ r.created_by }}{% endif %}
   ```

   ```jinja
   {% if j.created_by %}<span>{{ j.created_by }}</span> is researching {{ j.company_name }}…
   {% else %}Researching {{ j.company_name }}…{% endif %}
   ```

## Rules and caveats

**Never trust the header unless the app is only reachable through the proxy.**
Anything that can hit your app directly can send `X-Forwarded-Preferred-Username: ceo`
and impersonate anyone. This pattern is only safe when the app is on a private
network / behind the proxy with no public origin. Use it for *attribution and
display*, not for authorization decisions, unless you've confirmed the network path.

**Strip client-supplied copies at the proxy.** A correctly configured proxy
overwrites these headers rather than appending to whatever the client sent —
verify yours does.

**Always handle the empty case.** Local dev, health checks, and internal callers
have no header. Default to `""` and branch on it; don't crash and don't render
a blank byline.

**Store it as a plain string.** No foreign key, no user table — you're recording
"who submitted this", not modeling identity.

**Pick the header that reads well.** A short username (`mmaddex`) beats a full
email in UI text; use email only if you need it to be unambiguous.

## Checklist

- [ ] Temporary `/headers` route added, deployed, inspected
- [ ] Identity header name confirmed from real output
- [ ] `/headers` route deleted
- [ ] Header read at point of use, with `""` default and `.strip()`
- [ ] Manual name input removed from template and handler
- [ ] Value threaded to the persisted record + column exists
- [ ] Templates guard against empty user
- [ ] Confirmed the app is not reachable bypassing the proxy
