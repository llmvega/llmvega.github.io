"""Builds the llmvega.com blog pages from the article bodies below. Usage: python3 build.py <site dir>"""
import html, json, pathlib, sys

SITE = pathlib.Path(sys.argv[1])
DATE = "29 December 2026"
ISO = "2026-12-29"

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://llmvega.com/blog/{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/blog/blog.css">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://llmvega.com/blog/{path}">
<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="LLMVega">
<meta property="og:image" content="https://llmvega.com/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3b4cca">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/atom+xml" title="LLMVega blog" href="/blog/feed.xml">
{extra}
<script src="/consent.js" defer></script>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="/"><span class="mark" aria-hidden="true">V</span>LLMVega</a>
    <nav aria-label="Site">
      <a href="/#features">Features</a>
      <a href="https://docs.llmvega.com">Docs</a>
      <a class="on" href="/blog/">Blog</a>
      <a class="gh" href="https://github.com/llmvega/llmvega">GitHub</a>
    </nav>
  </div>
</header>
<main>
"""

FOOT = """</main>
<footer>
  <div class="wrap">
    <span class="grow">LLMVega · Apache-2.0</span>
    <a href="/blog/">Blog</a>
    <a href="https://docs.llmvega.com">Docs</a>
    <a href="https://github.com/llmvega/llmvega">GitHub</a>
    <a href="https://github.com/llmvega/llmvega/releases">Releases</a>
    <a href="/privacy.html">Privacy</a>
    <a href="#" onclick="return lvCookieSettings()">Cookie settings</a>
    <a href="https://pypi.org/project/llmvega/">PyPI</a>
  </div>
</footer>
</body>
</html>
"""

POSTS = []

def post(slug, title, dek, body):
    POSTS.append((slug, title, dek, body))

post("introducing-llmvega", "Introducing LLMVega 0.1.0",
"LLMVega is an LLM gateway you run on your own servers: one API in front of 80+ model providers, with the keys, budgets, routing and logs a team needs. Today is its first release.", """
<p>Most teams that use large language models end up with the same problem. One application calls OpenAI, another calls Anthropic, a third uses a model on AWS Bedrock, and each has its own key, its own retry logic and its own idea of what a request cost. Nobody can say what the whole company spent last week, or switch a model without changing code.</p>
<p>A gateway fixes that by putting one address in front of every provider. LLMVega is that gateway, and 0.1.0 is its first public release.</p>

<h2>What it is</h2>
<p>LLMVega is a single Rust binary, <code>llmvega</code>, backed by PostgreSQL. Applications send it requests in the OpenAI API's format, Anthropic's Messages API or Google's Gemini API, so the official SDKs work unchanged: you change the base URL and the key, nothing else.</p>
<pre>from openai import OpenAI

client = OpenAI(base_url="https://llm.example.com/v1", api_key="sk-team-…")
reply = client.chat.completions.create(
    model="claude-sonnet",
    messages=[{"role": "user", "content": "Hello"}],
)</pre>
<p>Behind that address the gateway decides which provider answers, retries or falls back when one fails, counts what the call cost, and checks it against the caller's budget and rate limits. The same happens for every provider, whichever API the caller speaks.</p>

<h2>What is in 0.1.0</h2>
<ul>
<li><b>APIs.</b> Chat completions, the Responses API, embeddings, images, audio, files, batches, rerank, moderation, the Realtime API and an MCP gateway whose tool calls are priced, rate-limited and guarded like model calls.</li>
<li><b>Providers.</b> Native adapters for OpenAI, Anthropic, Azure OpenAI, AWS Bedrock, Gemini and Vertex AI, Cohere, Ollama and the enterprise clouds, plus about 55 OpenAI-compatible providers defined as data, and providers of your own: more than 80 in all.</li>
<li><b>Routing.</b> Load balancing by weight, latency, usage, load or price; retries, cooldowns and circuit breakers; fallbacks on errors, long prompts or content policy; aliases; and routing changes that apply on every instance without a restart.</li>
<li><b>Access.</b> Virtual keys stored only as hashes, with model lists, expiry and rotation; organizations, teams, projects and custom roles; sign-in with passwords or OpenID Connect; an audit log; tenant isolation enforced in the database with row-level security.</li>
<li><b>Spend.</b> The cost of every request from a reviewed price catalog, budgets and rate limits that hold across instances, usage reports, and FOCUS cost exports.</li>
<li><b>Operations.</b> Guardrails, an encrypted response cache, request logs to OpenTelemetry, S3, Datadog, Langfuse and others, Prometheus metrics, and alerts to email, Slack, Teams or Discord.</li>
<li><b>Tools.</b> An admin dashboard, a Python SDK (<code>pip install llmvega</code>) that can also route in your own process, and a command line with a command for every management operation.</li>
</ul>

<h2>Why Rust, and why one binary</h2>
<p>A gateway sits in the path of every model call, so it should add as little as possible: little delay, little memory, little to operate. On a laptop benchmark LLMVega adds 0.09 ms to a call at the median and serves about 25,000 requests a second from one process, using 13 to 36 MB of memory. <a href="/blog/gateway-overhead.html">How we measured that</a>, and what those numbers do not tell you, has its own post.</p>
<p>One binary also means one thing to deploy. It serves the gateway, applies database migrations, checks a configuration without changing anything, and doubles as the command line. Add Redis when you run more than one instance, so that budgets, rate limits and routing state are shared.</p>

<h2>What has been tested, and what has not</h2>
<p>A gateway sees every prompt and holds every key, so we would rather be exact about this than impressive:</p>
<ul>
<li>The OpenAI, Anthropic and Google SDKs run against the real binary in CI, alongside the Rust tests with PostgreSQL and Redis and browser tests of the dashboard.</li>
<li>OpenAI and Anthropic have been verified against their live APIs. Every other provider is tested against recorded and mocked responses. The <a href="https://github.com/llmvega/llmvega/blob/main/docs/provider-verification.md">provider verification page</a> says which is which.</li>
<li><a href="https://github.com/llmvega/llmvega/blob/main/FEATURES.md">FEATURES.md</a> lists what is built, area by area, and what is not built yet.</li>
</ul>
<p>If you run LLMVega against a provider we have only tested with recordings, we would like to hear how it went, good or bad.</p>

<h2>Getting it</h2>
<pre>docker pull ghcr.io/llmvega/llmvega:0.1.0
helm install llmvega oci://ghcr.io/llmvega/llmvega/charts/llmvega --version 0.1.0
pip install llmvega==0.1.0</pre>
<p>Linux binaries for x86_64 and arm64 are on the <a href="https://github.com/llmvega/llmvega/releases/tag/v0.1.0">release page</a>. Images, the chart and the checksums are signed; <a href="/blog/verifying-a-release.html">checking a release</a> shows how to confirm that before you run it. The <a href="https://docs.llmvega.com/getting-started.html">getting-started guide</a> goes from download to the first routed call.</p>
<p>LLMVega is Apache-2.0. Issues and pull requests are welcome on <a href="https://github.com/llmvega/llmvega">GitHub</a>; security reports go through GitHub's private vulnerability reporting.</p>
""")

post("gateway-overhead", "What a gateway costs you: measuring 0.09 ms",
"Putting a gateway in front of your models adds a hop to every call. Here is how we measured what LLMVega adds, the numbers, and the limits of a laptop benchmark.", """
<p>Every request that goes through a gateway pays for it twice: once in the extra network hop, and once in the work the gateway does, such as checking the key, picking a deployment, counting the cost and writing the log. Model calls take hundreds of milliseconds or more, so a few milliseconds is usually fine. Tens of milliseconds, or a gateway that falls over under load, is not.</p>
<p>We wanted to know exactly what LLMVega adds, so we measured it, and put the test in the repository so you can run it yourself.</p>

<h2>The results</h2>
<table>
<tr><th>What</th><th>Result</th></tr>
<tr><td>Time added to a call, median</td><td class="n">0.09 ms</td></tr>
<tr><td>Requests a second, one process</td><td class="n">about 25,000</td></tr>
<tr><td>Memory while serving</td><td class="n">13–36 MB</td></tr>
</table>
<p>Measured on an 8-core Apple M1 laptop, with 64 requests in flight at once, against a mock provider.</p>

<h2>How the test works</h2>
<p><code>scripts/bench-overhead.sh</code> builds release binaries of the gateway and of <code>lv-mock-provider</code>, a small server that answers in OpenAI's format straight away. It starts both as separate processes, points one model group at the mock, and then runs a load generator twice: once straight at the mock, and once through the gateway. The difference between the two is what the gateway adds.</p>
<p>Taking the difference matters. It removes the mock's own time and the cost of the HTTP client, so what is left is the hop and the gateway's work, not the model.</p>
<pre>git clone https://github.com/llmvega/llmvega
cd llmvega
scripts/bench-overhead.sh</pre>
<p><code>BENCH_N</code> and <code>BENCH_CONCURRENCY</code> change the number of requests and how many are in flight.</p>

<h2>Turning the features on</h2>
<p>A gateway doing nothing is fast; the question is what each feature costs. The script can switch them on one at a time:</p>
<ul>
<li><code>BENCH_DATABASE_URL=postgres://…</code> uses a real virtual key from an empty database, instead of the master key.</li>
<li><code>BENCH_LIMITS=1</code>, with a database, also gives that key a budget and a rate limit. Neither is reached, but both are checked and counted on every request.</li>
<li><code>BENCH_REDIS_URL=redis://…</code> shares routing state through Redis, as several instances would.</li>
<li><code>BENCH_TELEMETRY=1</code> turns on metrics and traces every request.</li>
<li><code>BENCH_CACHE=memory|disk|redis</code> turns on the response cache, which then answers every repeated request.</li>
<li><code>BENCH_GUARDRAILS=builtin|webhook</code> puts a guardrail on every request: the built-in check for personal data and secrets, or a webhook call that is never cached.</li>
</ul>
<p>Run it with your own mix to see what your configuration costs.</p>

<h2>What these numbers do not tell you</h2>
<ul>
<li><b>It is a laptop.</b> The load generator, the gateway and the mock share one machine, competing for the same cores. A server with more cores will do better on throughput; we have not yet measured one, and will publish those numbers when we have.</li>
<li><b>The mock answers instantly.</b> Real providers take far longer, so in practice the gateway is waiting, not working. The test measures the gateway's own cost, which is the part you can choose.</li>
<li><b>Streaming, large bodies and long conversations</b> are not what this test sends. They cost more per request, mostly in copying bytes.</li>
<li><b>Your network is extra.</b> A gateway in another region adds its round trip on top of everything here.</li>
</ul>
<p>The honest summary: in front of a real model, LLMVega's own work is a rounding error next to the model's time. If you find a configuration where it is not, open an issue with the script's output and we will look at it.</p>
""")

post("verifying-a-release", "Checking an LLMVega release before you run it",
"Every image, chart and binary in an LLMVega release is signed in CI with Sigstore. Here is how to verify each one in a few commands.", """
<p>A gateway holds your provider keys and sees every prompt, so it is fair to ask whether the image you pull is the one built from the public source. Every LLMVega release answers that with signatures you can check yourself, without trusting us or a key we hold.</p>

<h2>How releases are signed</h2>
<p>Releases are built by a GitHub Actions workflow from a tag in <a href="https://github.com/llmvega/llmvega">llmvega/llmvega</a>. The workflow signs what it builds with <a href="https://www.sigstore.dev">Sigstore</a>'s cosign, in keyless mode: instead of a long-lived signing key, each signature carries a short-lived certificate stating which repository's workflow made it, and the signature is recorded in a public transparency log.</p>
<p>So verifying a release means asking one question: was this signed by a workflow in <code>github.com/llmvega/llmvega</code>? You need <a href="https://docs.sigstore.dev/cosign/system_config/installation/">cosign</a> installed.</p>

<h2>The Docker images</h2>
<pre>cosign verify ghcr.io/llmvega/llmvega:0.1.0 \\
  --certificate-identity-regexp '^https://github.com/llmvega/llmvega/' \\
  --certificate-oidc-issuer https://token.actions.githubusercontent.com</pre>
<p>The same command with <code>ghcr.io/llmvega/llmvega-dashboard:0.1.0</code> checks the dashboard. Each image is built for linux/amd64 and linux/arm64 and carries a software bill of materials and build provenance, which you can read with Docker:</p>
<pre>docker buildx imagetools inspect ghcr.io/llmvega/llmvega:0.1.0 --format '{{ json .SBOM }}'</pre>
<p>In production, pin the digest that cosign printed rather than the tag, so the image cannot change under you.</p>

<h2>The Helm chart</h2>
<p>The chart is an OCI artifact, signed the same way:</p>
<pre>cosign verify ghcr.io/llmvega/llmvega/charts/llmvega:0.1.0 \\
  --certificate-identity-regexp '^https://github.com/llmvega/llmvega/' \\
  --certificate-oidc-issuer https://token.actions.githubusercontent.com</pre>

<h2>The binaries</h2>
<p>The release page has the Linux binaries, a <code>SHA256SUMS</code> file and its signature bundle, <code>SHA256SUMS.sigstore.json</code>. Check the signature on the sums, then check the files against the sums:</p>
<pre>cosign verify-blob SHA256SUMS --bundle SHA256SUMS.sigstore.json \\
  --certificate-identity-regexp '^https://github.com/llmvega/llmvega/' \\
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
sha256sum --check --ignore-missing SHA256SUMS</pre>
<p>The release also has <code>llmvega-0.1.0.spdx.json</code>, the bill of materials for the binaries.</p>

<h2>The Python package</h2>
<p>The <code>llmvega</code> package is published to PyPI by the same release workflow, through PyPI's trusted publishing: PyPI accepts it only from that workflow in that repository, and no upload token exists to leak. Pin the version, and use pip's hash checking in production:</p>
<pre>pip install llmvega==0.1.0</pre>

<div class="note"><p>If a check fails, do not run the artifact. Report it privately through <a href="https://github.com/llmvega/llmvega/security">the repository's security page</a>.</p></div>
""")

post("moving-from-another-gateway", "Moving to LLMVega from another gateway",
"Already running a gateway with the common model_list configuration? One command converts the configuration, applications keep their SDKs, and old keys can keep working while you switch.", """
<p>Changing gateways sounds like a migration project. Most of it does not have to be: the configuration converts with one command, applications keep the SDK they use, and a small plugin keeps old keys working until every application has moved. This post walks through it; the <a href="https://docs.llmvega.com/migrating.html">migration guide</a> has every detail.</p>

<h2>1. Convert the configuration</h2>
<p>Set LLMVega up as in the <a href="https://docs.llmvega.com/getting-started.html">getting-started guide</a>, then convert the old configuration:</p>
<pre>llmvega import old-config.yaml -o models.yaml</pre>
<p>It prints what it could not convert and what to do instead, or <code>everything was converted</code>. What it carries over:</p>
<ul>
<li>Each <code>model_list</code> entry becomes a deployment in the model group its <code>model_name</code> names, with the provider taken from the front of its <code>model</code>, as in <code>openai/gpt-4o</code>. Keys, addresses, API versions, regions, <code>rpm</code> and <code>tpm</code>, weights, tags, headers, timeouts and cloud credentials are kept.</li>
<li><code>router_settings</code> becomes <code>routing</code>: the strategy, retries, timeouts, cooldowns, fallbacks and tag filtering.</li>
<li>Values written <code>os.environ/NAME</code> become <code>${env:NAME}</code>. Environment variables themselves are not copied, since they may be secrets; their names are listed for you to set.</li>
<li>Logging callbacks and caching are listed for you to set by hand, as <code>exports</code> and <code>cache</code>.</li>
</ul>
<p>Copy the model groups and routing into your <code>llmvega.yaml</code>, and check it without starting anything:</p>
<pre>llmvega check</pre>

<h2>2. Point applications at it</h2>
<p>LLMVega speaks the OpenAI API, Anthropic's Messages API and the Gemini API. An application changes its base URL and its key, nothing else. Model names stay the same, because the model groups kept their names.</p>

<h2>3. Keys, without a flag day</h2>
<p>Keys cannot be copied across. LLMVega stores only a peppered hash of each key, so it never holds a usable secret, and it accepts keys only in its own format. Each application gets a new key, with the models, budget and limits it needs:</p>
<pre>llmvega keys create --name my-app</pre>
<p>Moving every application on the same day is rarely possible. So the repository includes <a href="https://github.com/llmvega/llmvega/blob/main/examples/key_bridge.py"><code>examples/key_bridge.py</code></a>, an authentication plugin that lets each old key act as the new key that replaces it, with that key's models, budget and limits. Its map holds only the SHA-256 digest of each old key, not the key itself, so the map is not a secret worth stealing. When the last application has moved, remove the plugin.</p>

<h2>What stays behind</h2>
<p>What the old gateway kept in its database does not move: teams, users, budgets and the history of spend. Make teams and budgets again in LLMVega, from the dashboard or the command line, and keep the old gateway's history where it is for reporting.</p>

<h2>Run both for a while</h2>
<p>Nothing stops you running the two side by side. Move one application, watch its requests and costs in LLMVega's dashboard, and move the next. <code>scripts/guide-test.sh</code> in the repository runs every command on the migration page, so you can try the whole path on a test machine first.</p>
""")

def write(path, text):
    p = SITE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)

for i, (slug, title, dek, body) in enumerate(POSTS):
    nxt = POSTS[(i + 1) % len(POSTS)]
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": title, "description": dek,
          "datePublished": ISO, "dateModified": ISO, "image": "https://llmvega.com/og.png",
          "url": f"https://llmvega.com/blog/{slug}.html", "mainEntityOfPage": f"https://llmvega.com/blog/{slug}.html",
          "author": {"@type": "Organization", "name": "LLMVega", "url": "https://llmvega.com/"},
          "publisher": {"@type": "Organization", "name": "LLMVega", "url": "https://llmvega.com/",
                        "logo": {"@type": "ImageObject", "url": "https://llmvega.com/apple-touch-icon.png"}}}
    extra = (f'<meta property="article:published_time" content="{ISO}">\n'
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>')
    page = HEAD.format(title=html.escape(title) + " · LLMVega blog", desc=html.escape(dek), path=f"{slug}.html", ogtype="article", extra=extra)
    page += f"""<article class="post">
<p class="meta"><a href="/blog/">Blog</a> · <time datetime="{ISO}">{DATE}</time></p>
<h1>{html.escape(title)}</h1>
<p class="dek">{html.escape(dek)}</p>
{body.strip()}
<p class="next">Next: <a href="/blog/{nxt[0]}.html">{html.escape(nxt[1])}</a></p>
</article>
"""
    write(f"blog/{slug}.html", page + FOOT)

items = "\n".join(
    f"""<li><p class="meta"><time datetime="{ISO}">{DATE}</time></p>
<h2><a href="/blog/{s}.html">{html.escape(t)}</a></h2>
<p>{html.escape(d)}</p></li>""" for s, t, d, _ in POSTS)
index = HEAD.format(title="LLMVega blog", desc="News, guides and measurements from the LLMVega project.", path="", ogtype="website", extra="")
index += f"""<div class="index">
<h1>Blog</h1>
<p class="dek">News, guides and measurements from the LLMVega project.</p>
<ul class="list">
{items}
</ul>
</div>
"""
write("blog/index.html", index + FOOT)

feed = "\n".join(
    f"""  <entry><title>{html.escape(t)}</title><link href="https://llmvega.com/blog/{s}.html"/><id>https://llmvega.com/blog/{s}.html</id><updated>{ISO}T00:00:00Z</updated><summary>{html.escape(d)}</summary></entry>"""
    for s, t, d, _ in POSTS)
write("blog/feed.xml", f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>LLMVega blog</title>
  <link href="https://llmvega.com/blog/"/>
  <link rel="self" href="https://llmvega.com/blog/feed.xml"/>
  <id>https://llmvega.com/blog/</id>
  <updated>{ISO}T00:00:00Z</updated>
  <author><name>LLMVega</name></author>
{feed}
</feed>
""")
print("wrote", len(POSTS), "posts")

# The sitemap for llmvega.com: the landing page, the blog and its posts.
pages = ["https://llmvega.com/", "https://llmvega.com/blog/", "https://llmvega.com/privacy.html"] + [f"https://llmvega.com/blog/{s}.html" for s, *_ in POSTS]
urls = "".join(f"  <url><loc>{u}</loc><lastmod>{ISO}</lastmod></url>\n" for u in pages)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: https://llmvega.com/sitemap.xml\n")
