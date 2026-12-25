# BotProxy MCP server

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-botproxy-botproxy-mcp-5329e427/badge.svg)](https://www.tensorblock.co/mcp/servers/github-botproxy-botproxy-mcp-5329e427)

Web access for AI agents over the [Model Context Protocol](https://modelcontextprotocol.io).
Your agent can read a page as Markdown from a country you choose, run its
JavaScript, drive a cloud Chrome, and find out why a page failed.

The server is hosted, so there is nothing to install or run:

```
https://api.botproxy.net/mcp
```

This repository holds the setup guide, the examples and the
[`server.json`](server.json) for the MCP Registry. The server code is not here.

## Connect

You need an API key: create one in [Account, API Tokens](https://botproxy.com/app/api-tokens/)
and put it in the `BOTPROXY_API_KEY` environment variable. Keys come with a
[BotProxy plan](https://botproxy.com/pricing).

### Claude Code

```bash
claude mcp add --transport http botproxy https://api.botproxy.net/mcp --header "X-Api-Key: $BOTPROXY_API_KEY"
claude mcp list
```

To share the server with a team, copy [`examples/mcp.json`](examples/mcp.json)
to `.mcp.json` in your project. It reads the key from the environment, so
everyone uses their own.

### Codex

In `~/.codex/config.toml`:

```toml
[mcp_servers.botproxy]
url = "https://api.botproxy.net/mcp"
env_http_headers = { "X-Api-Key" = "BOTPROXY_API_KEY" }
```

### Cursor, VS Code and other clients

Use the same address and the `X-Api-Key` header. Cursor reads `mcpServers` from
`.cursor/mcp.json`, VS Code reads `servers` from `.vscode/mcp.json`. See the
[Cursor](https://cursor.com/docs/mcp) and
[VS Code](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)
documentation for the current format.

### Claude apps, and clients that accept only an address

Put the key in the address, and treat that address as a password:

```
https://api.botproxy.net/mcp?key=YOUR_API_KEY
```

## Try it

Ask your agent:

```text
Open https://quotes.toscrape.com/js/ with botproxy and list the authors on it.
```

The quotes on that page appear only after JavaScript runs, so a plain fetch
returns almost no text.

## Tools

| Tool | What it does |
|---|---|
| `fetch_url` | Fetches a URL through the proxy network with a browser TLS fingerprint. HTML comes back as Markdown, JSON as it is. GET and POST, custom headers, choice of country. `render: true` runs the page's JavaScript first |
| `diagnose_url` | Finds out why a page could not be read and returns the next tool call to make |
| `browser_session` | Starts or stops a cloud Chrome session: viewport, country, user agent, ad and resource blocking |
| `browser_navigate` | Opens a URL, performs actions and extracts data in one call |
| `browser_interact` | Clicks, types, hovers, waits, runs JavaScript or solves a CAPTCHA on the current page |
| `browser_extract_data` | Returns the elements that match your CSS selectors, tables included |
| `browser_screenshot` | PNG of the viewport, the full page or one element |
| `browser_pdf` | PDF of the current page |

Start with `fetch_url`: it is the fastest and uses no browser session. Use the
`browser_*` tools for pages that need clicks, forms or a full Chrome.

**Countries.** `country` in `fetch_url` and `proxy_country` in `browser_session`
take a two-letter code such as `US` or `DE`. `RS-US` asks for a residential
address, which uses your
[residential balance](https://botproxy.com/docs#residential).

## When a page fails

Agents tend to repeat the call that failed, or answer from memory.
`diagnose_url` gives them something better to do. It loads the page with and
without JavaScript and, if the site refuses, from other addresses and
countries. Then it names the cause and the call to make next:

```json
{
  "url": "https://quotes.toscrape.com/js/",
  "verdict": "needs_javascript",
  "confidence": "high",
  "explanation": "Without JavaScript the page has 172 characters, with JavaScript 1723.",
  "next_call": {
    "tool": "fetch_url",
    "arguments": {"country": "US", "render": true, "url": "https://quotes.toscrape.com/js/"}
  }
}
```

(The full answer also lists every attempt.) When no call would help, `next_call`
is `null` and the explanation says why.
[All verdicts and arguments](https://botproxy.com/tools/mcp-diagnose-url/).

The agent has to know about it. Add the rules from
[`examples/AGENTS.md`](examples/AGENTS.md) to your `AGENTS.md`, `CLAUDE.md` or
system prompt.

[`examples/agent_fetch.py`](examples/agent_fetch.py) does the same from Python
with the official MCP SDK:

```bash
pip install mcp
python examples/agent_fetch.py https://quotes.toscrape.com/js/ "Albert Einstein"
```

## Cost

Each tool call counts as one API request from your plan. The exception is
`diagnose_url`, which counts every page load: two for most pages, up to six when
the site refuses.

## Limits

- `fetch_url` returns up to 5 MB and refuses binary files.
- Some sites refuse every address we have. `diagnose_url` says so when it
  happens.
- Check the terms and `robots.txt` of a site before you collect data from it.
  Our [Acceptable Use Policy](https://botproxy.com/terms#aup) applies.
- Web pages can contain text written to mislead agents. Do not give one agent
  both open web access and tools that can do damage without your approval.

## Links

- [Documentation](https://botproxy.com/docs#mcp-server)
- [How to give an AI agent web access over MCP](https://botproxy.com/docs/how-to/ai-agent-web-access-mcp/)
- [Can an AI agent read this page?](https://botproxy.com/tools/ai-agent-page-test/), a free test for one URL
- Support: support@botproxy.net, or open an issue here

## License

MIT, for the contents of this repository.
