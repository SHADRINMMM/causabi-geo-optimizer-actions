<p align="center">
  <a href="https://github.com/SHADRINMMM/causabi-geo-optimizer-actions/actions/workflows/self-test.yml"><img src="https://github.com/SHADRINMMM/causabi-geo-optimizer-actions/actions/workflows/self-test.yml/badge.svg" alt="Self-test" /></a>
  <a href="https://pypi.org/project/causabi-geo/"><img src="https://img.shields.io/pypi/v/causabi-geo?style=flat-square&color=blue" alt="PyPI" /></a>
  <img src="https://img.shields.io/github/license/SHADRINMMM/causabi-geo-optimizer-actions?style=flat-square" alt="MIT" />
</p>

<h1 align="center">Causabi GEO Optimizer — GitHub Action</h1>
<p align="center"><b>Check AI-crawler readiness of a site in CI</b></p>

---

**What this does.** Runs the open-source [`causabi-geo`](https://pypi.org/project/causabi-geo/) CLI against a URL as a CI step and reports an AI Readiness Score (0-100) in the job summary and as annotations. It checks the concrete, deterministic things AI crawlers look at: robots.txt rules for GPTBot/ClaudeBot/PerplexityBot and others, Schema.org markup, FAQ schema, content depth, brand/NAP signals, and freshness signals.

**What this does not do.** It does not claim to get a site "into ChatGPT's answers" — no CI check can promise that, since AI engines pick citations dynamically. It reports the crawlability/machine-readability signals that research has correlated with higher citation rates.

No API key or account required — it installs the free, MIT-licensed `causabi-geo` PyPI package and runs it locally on the runner.

## Usage

```yaml
name: GEO check

on: [pull_request]

jobs:
  geo-check:
    runs-on: ubuntu-latest
    steps:
      - uses: SHADRINMMM/causabi-geo-optimizer-actions@v1
        with:
          url: https://example.com
```

### Fail the build below a threshold (opt-in)

By default the action never fails the job — it only reports. Set `min-score` to make it a required check:

```yaml
      - uses: SHADRINMMM/causabi-geo-optimizer-actions@v1
        with:
          url: https://example.com
          min-score: 70
```

## Inputs

| Input | Required | Default | Description |
|---|---|---|---|
| `url` | yes | — | URL to check, e.g. `https://example.com` |
| `min-score` | no | `0` | Fail the job if the score is below this (0-100). `0` = never fail, report only. |
| `causabi-geo-version` | no | `0.2.1` | Pinned version of the `causabi-geo` PyPI package |
| `api-url` | no | — | Reserved for future authenticated checks against causabi.com. Not used in v1. |

## Outputs

| Output | Description |
|---|---|
| `score` | AI Readiness Score, 0-100 |
| `grade` | Letter grade, A-F |

```yaml
      - uses: SHADRINMMM/causabi-geo-optimizer-actions@v1
        id: geo
        with:
          url: https://example.com
      - run: echo "Score was ${{ steps.geo.outputs.score }}"
```

## What's checked

| Category | Max | Signal |
|---|---|---|
| robots.txt | 20 | AI crawlers blocked? (GPTBot, ClaudeBot, PerplexityBot, CCBot, Google-Extended, and more) |
| Schema.org | 25 | Organization / LocalBusiness / SoftwareApplication JSON-LD completeness |
| FAQ Schema | 20 | FAQPage JSON-LD present, 3+ Q&A pairs |
| Content depth | 15 | Word count across crawled pages |
| Brand / NAP | 10 | Business name, phone, address, email, social links |
| Freshness | 10 | dateModified/datePublished in schema, or current-year mentions |

Full methodology: [causabi-geo README](https://github.com/SHADRINMMM/causabi-geo#scoring).

## Want the fixes, not just the score?

`causabi-geo` (the CLI this action wraps) can also generate ready-to-deploy fix files locally:

```bash
pip install causabi-geo
geo-optimizer fix https://yoursite.com --output ./geo-fixes
```

For continuous monitoring of actual AI mention rates across ChatGPT, Claude, Gemini, and Grok (not just crawlability), see [causabi.com](https://causabi.com).

## License

MIT — see [LICENSE](LICENSE)
