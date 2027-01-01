"""Builds llmvega.com/problems/: one page for every `code` the LLMVega Gateway management API (and
the dashboard's proxy) returns in an application/problem+json body. Their `type` is
https://llmvega.com/problems/<code>, so each code needs a page at that address.

Usage: python3 -I tools/build-problems.py .   (then commit problems/ and sitemap.xml)

When the gateway gains a code, add it to PROBLEMS below. The list was taken from the code:
crates/lv-gateway/src (Problem::new, Problem::invalid/not_found/forbidden/internal, problems_only,
cli.rs `answer`) and dashboard/src/lib/proxy.ts.
"""
import html, pathlib, sys

SITE = pathlib.Path(sys.argv[1])
DOCS = "https://docs.gateway.llmvega.com"
ISSUES = "https://github.com/llmvega/llmvega-gateway/issues"

# (code, group, statuses, summary, when, what to do)
PROBLEMS = [
    # Requests
    ("invalid_request", "Requests", "400, 415 or 422",
     "The request body or its parameters are not valid.",
     "The JSON could not be read, a field has the wrong type, or a value breaks a rule (a name with spaces, an unknown guardrail, a budget below zero). <code>detail</code> lists every problem it found, separated by semicolons.",
     "Fix the fields named in <code>detail</code> and send the request again."),
    ("not_found", "Requests", "404",
     "The resource does not exist, or you cannot see it.",
     "The id or name in the path is wrong, the resource was deleted, or it belongs to a team your key or account cannot see. The gateway answers the same way in both cases, so it does not reveal what exists.",
     "Check the id, and that you are signed in as someone (or using a key) that can see it."),
    ("method_not_allowed", "Requests", "405",
     "That HTTP method, or that action, does not exist at this address.",
     "For example a <code>DELETE</code> where only <code>GET</code> is served, or an action such as <code>:drain</code> that the resource does not have. <code>detail</code> names the actions that exist.",
     "Use one of the methods or actions in <code>detail</code>."),
    ("conflict", "Requests", "409",
     "The request clashes with what is already there.",
     "A resource with that name already exists, the thing you are acting on is not in a state that allows it (an export that has not finished, a guardrail decision that was already made), or a feature it needs is not configured (alerts without a database or email).",
     "Read <code>detail</code>: pick another name, wait for the resource to be ready, or configure what it asks for."),
    ("precondition_failed", "Requests", "412",
     "The resource changed after you read it.",
     "You sent <code>If-Match</code> with a version that is no longer current, because someone else saved a change in between.",
     "Fetch the resource again, apply your change to the new version, and send it with the new version."),
    ("too_large", "Requests", "413",
     "The request body is too large.",
     "The body is over the management API's size limit.",
     "Send less in one request, for example by splitting a bulk change into several."),
    ("idempotency_in_progress", "Requests", "409",
     "A request with the same <code>Idempotency-Key</code> is still running.",
     "You retried before the first request finished. The response carries <code>Retry-After</code>.",
     "Retry with the same key after <code>Retry-After</code>; once the first request finishes you get its response."),
    ("idempotency_key_reused", "Requests", "422",
     "This <code>Idempotency-Key</code> was already used for a different request.",
     "The key was sent before with another method, path or body. A key stands for one request.",
     "Use a new key for a new request. Reuse a key only to retry exactly the same request."),
    ("error", "Requests", "500",
     "The request failed inside the gateway.",
     "Something unexpected went wrong. The gateway's log has the cause, next to the request's <code>x-llmvega-call-id</code>.",
     f"Retry once. If it keeps failing, look in the gateway's log, and <a href=\"{ISSUES}\">open an issue</a> with the log lines (take out keys and prompts first)."),

    # Signing in and access
    ("unauthenticated", "Signing in and access", "401",
     "The request has no valid credentials.",
     "There is no <code>Authorization</code> header or session cookie, the key is unknown, expired or blocked, or the session has ended.",
     "Send an admin key as <code>Authorization: Bearer &lt;key&gt;</code>, or sign in again (<code>llmvega login</code> for the command line)."),
    ("invalid_credentials", "Signing in and access", "401 or 403",
     "The email and password do not match.",
     "Returned by sign-in (401), and by changing your password when the current password is wrong (403).",
     "Check the email and password. After several failures, sign-in answers <code>too_many_attempts</code> for a while."),
    ("permission_denied", "Signing in and access", "403",
     "You are signed in, but not allowed to do this.",
     "Your role, your team or your key's scope does not cover the action; the key has no admin scope; an admin key does not belong to a user; or the request came from an address the gateway does not accept for this API. <code>detail</code> says which.",
     "Ask an administrator for the role or scope, or use a key that has it."),
    ("csrf_failed", "Signing in and access", "403",
     "The <code>x-csrf-token</code> header is missing or wrong.",
     "Requests made with a session cookie must also send the token the gateway gave at sign-in, so other sites cannot act for you.",
     "Send the token from the sign-in response in <code>x-csrf-token</code>. The dashboard does this for you; if you see this there, sign in again."),
    ("too_many_attempts", "Signing in and access", "429",
     "Too many attempts; try again later.",
     "Too many failed sign-ins for this account or address, or the command line is starting sign-ins too quickly. Sign-in sends <code>Retry-After</code> with the seconds left.",
     "Wait the number of seconds in <code>Retry-After</code> (or a few minutes) before trying again."),
    ("password_login_disabled", "Signing in and access", "403",
     "Passwords are turned off on this gateway.",
     "The gateway is set to single sign-on only.",
     "Sign in with single sign-on."),
    ("invalid_token", "Signing in and access", "400",
     "The link is invalid or has expired.",
     "A password-reset or email link was used after it expired, or was already used.",
     "Ask for a new link."),
    ("invalid_invitation", "Signing in and access", "404",
     "The invitation is invalid, already used or expired.",
     "An invitation link was opened after it expired, after it was accepted, or after it was withdrawn.",
     "Ask whoever invited you to send a new invitation."),
    ("no_email", "Signing in and access", "501",
     "Email is not configured, so password resets by email cannot be sent.",
     "The gateway has no <code>email</code> section.",
     "Ask an administrator to reset your password, or to configure <code>email</code>."),
    ("no_database", "Signing in and access", "501",
     "Sign-in needs a database, and this gateway has none.",
     "The gateway runs from its configuration file alone, without <code>database</code>, so there are no users or sessions.",
     f"Use the master key, or configure <code>database</code> (see <a href=\"{DOCS}/reference/configuration.html\">the configuration reference</a>)."),
    ("sso_failed", "Signing in and access", "400",
     "Single sign-on did not complete.",
     "The provider refused the sign-in, the sign-in expired or was started in another browser, or the identity token could not be verified. <code>detail</code> says which.",
     "Start the sign-in again. If it keeps failing, an administrator can compare the provider's settings with the gateway's <code>sso</code> section."),
    ("no_account", "Signing in and access", "403",
     "Single sign-on worked, but there is no account for you here.",
     "No account is linked to this identity, and the gateway could not match one by email: the email is not in a domain the gateway accepts, the provider has not verified it, or no account has it.",
     "Ask an administrator to invite you."),
    ("provider_unavailable", "Signing in and access", "503",
     "The single sign-on provider cannot be reached.",
     "The gateway could not fetch the provider's settings or exchange the sign-in with it.",
     "Try again in a moment. If it persists, an administrator should check that the gateway can reach the provider."),

    # Command-line sign-in (the OAuth device flow)
    ("authorization_pending", "Command-line sign-in", "400",
     "The sign-in has not been approved in the browser yet.",
     "<code>llmvega login</code> polls while you approve the sign-in in the browser; this is the normal answer until you do.",
     "Approve the sign-in in the browser. The command line keeps polling by itself."),
    ("slow_down", "Command-line sign-in", "400",
     "The command line is polling too often.",
     "A client asked for the result of a sign-in sooner than the interval the gateway gave.",
     "Poll less often. <code>llmvega login</code> already waits the right time; this comes from other clients."),
    ("expired_token", "Command-line sign-in", "400",
     "The sign-in expired, or was already collected.",
     "The approval was not given in time, or the result was already fetched once.",
     "Run <code>llmvega login</code> again."),
    ("access_denied", "Command-line sign-in", "400",
     "The sign-in was refused.",
     "The account is blocked, or it is no longer a member of the team the sign-in was for.",
     "Ask an administrator about your account or team."),

    # Features and their backends
    ("database_unavailable", "Features and their backends", "503",
     "The database is unavailable.",
     "The gateway could not reach PostgreSQL, or a query failed. Requests to models keep working where they can; the management API needs the database.",
     f"Check the database and the gateway's connection to it. See <a href=\"{DOCS}/troubleshooting.html\">troubleshooting</a>."),
    ("limits_unavailable", "Features and their backends", "503",
     "Rate limits cannot be read here.",
     "Rate limits are not enforced on this gateway, or their backend (Redis, when several gateways share limits) could not be reached.",
     "Configure rate limits, or check the Redis connection."),
    ("cache_unavailable", "Features and their backends", "503",
     "The response cache's backend failed.",
     "The cache is configured, but its store (Redis, disk, S3 or Azure) could not be reached.",
     "Check the cache backend in the <code>cache</code> section and the gateway's access to it."),
    ("secret_manager_failed", "Features and their backends", "502",
     "A key's secret could not be stored in its secret manager, so nothing changed.",
     "Keys can be kept in an external secret manager. It refused or could not be reached; <code>detail</code> has its answer.",
     "Fix the secret manager's access or permissions, then try again. The key is unchanged."),
    ("bad_gateway", "Features and their backends", "502",
     "A server the gateway talks to answered with an error.",
     "For example an MCP server that could not be reached, or gave an answer the gateway could not read, while listing or testing its tools. <code>detail</code> has the server's answer.",
     "Check that the server is running and reachable from the gateway, and its address and credentials."),
    ("team_models_disabled", "Features and their backends", "403",
     "Teams are not allowed to add their own models on this gateway.",
     "A team admin tried to add a model, and the gateway does not allow team models.",
     "Ask a gateway administrator to add the model, or to allow team models."),

    # Dashboard
    ("gateway_unreachable", "Dashboard", "502",
     "The dashboard cannot reach the gateway.",
     "Sent by the dashboard, not the gateway: its server could not connect to the gateway address it was given.",
     "Check that the gateway is running, and the dashboard's <code>LLMVEGA_API_URL</code> (see <a href=\"" + DOCS + "/dashboard.html\">the dashboard page</a>)."),
]

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://llmvega.com/problems/{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/blog/blog.css">
<script src="/consent.js" defer></script>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/"><img class="mark" src="/favicon.svg" alt="" width="30" height="30">LLMVega</a>
    <nav aria-label="Site">
      <a href="https://gateway.llmvega.com">Gateway</a>
      <a href="https://docs.gateway.llmvega.com">Docs</a>
      <a class="gh" href="https://github.com/llmvega/llmvega-gateway">GitHub</a>
    </nav>
  </div>
</header>
<main class="post">
"""

FOOT = """</main>
<footer>
  <div class="wrap">
    <span class="grow">LLMVega Gateway · Apache-2.0</span>
    <a href="/problems/">All error codes</a>
    <a href="https://docs.gateway.llmvega.com/reference/errors.html">Model API errors</a>
    <a href="/privacy.html">Privacy</a>
    <a href="#" onclick="return lvCookieSettings()">Cookie settings</a>
  </div>
</footer>
</body>
</html>
"""


def strip(s):
    import re
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def write(path, text):
    p = SITE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


codes = [p[0] for p in PROBLEMS]
assert len(codes) == len(set(codes)), "a code is listed twice"

for code, group, status, summary, when, todo in PROBLEMS:
    page = HEAD.format(title=f"{code} · LLMVega Gateway errors", desc=html.escape(strip(summary)), path=code)
    page += f"""<p class="meta"><a href="/problems/">Management API errors</a> · {html.escape(group)}</p>
<h1><code>{code}</code></h1>
<p class="dek">{summary}</p>
<p><b>HTTP status:</b> {status}</p>

<h2>When you see it</h2>
<p>{when}</p>

<h2>What to do</h2>
<p>{todo}</p>

<h2>The response</h2>
<pre>{{
  "type": "https://llmvega.com/problems/{code}",
  "title": "…",
  "status": …,
  "code": "{code}",
  "detail": "…"
}}</pre>
<p>Errors from the management API (<code>/admin/v1</code>, sign-in and the dashboard) use this shape, <a href="https://www.rfc-editor.org/rfc/rfc9457">RFC 9457</a> problem details, with the content type <code>application/problem+json</code>. Match on <code>code</code>; <code>detail</code> is for people and may change. Errors from the model APIs (<code>/v1/…</code>) use each API's own shape and are listed in the <a href="{DOCS}/reference/errors.html">error reference</a>.</p>
"""
    write(f"problems/{code}.html", page + FOOT)

groups = []
for p in PROBLEMS:
    if p[1] not in groups:
        groups.append(p[1])
body = ""
for g in groups:
    rows = "\n".join(f'<li><a href="/problems/{c}"><code>{c}</code></a> · {st}<br><span>{s}</span></li>'
                     for c, gg, st, s, *_ in PROBLEMS if gg == g)
    body += f"<h2>{html.escape(g)}</h2>\n<ul>\n{rows}\n</ul>\n"
index = HEAD.format(title="Management API errors · LLMVega Gateway",
                    desc="Every code the LLMVega Gateway management API returns, what it means and what to do.", path="")
index += f"""<h1>Management API errors</h1>
<p class="dek">Every <code>code</code> the LLMVega Gateway management API returns in a problem-details body, what it means and what to do. Each error's <code>type</code> links to its page here.</p>
<p>Errors from the model APIs (<code>/v1/chat/completions</code> and the rest) are in the <a href="{DOCS}/reference/errors.html">error reference</a>.</p>
{body}"""
write("problems/index.html", index + FOOT)
print("wrote", len(PROBLEMS), "problem pages")

# Add the problem pages to llmvega.com's sitemap, keeping its other entries.
sm = SITE / "sitemap.xml"
import re
kept = [u for u in re.findall(r"<loc>([^<]+)</loc>", sm.read_text()) if "/problems/" not in u]
urls = kept + ["https://llmvega.com/problems/"] + [f"https://llmvega.com/problems/{c}" for c in codes]
DAY = "2027-01-01"
sm.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
              + "".join(f"  <url><loc>{u}</loc><lastmod>{DAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
