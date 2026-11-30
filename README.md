# Clasp agent plugin

This package bundles a field-service skill and the remote Clasp MCP connector.
It uses the existing Clasp service rather than running a second backend. Each
person signs in to Clasp and grants access to their own workspace. Connection
files contain no credentials. The shared service defines 33 tools; discovery
and execution remain limited by each connection's current permissions.

## Package layout

The root `plugin.json` and `mcp.json` follow Agent Plugins 1.0.0 for the
Grok marketplace submission path. `.claude-plugin/plugin.json` and `.mcp.json`
retain the Claude and Perplexity package format. Both configurations point to
the same Clasp service; their transport names follow their respective formats.
The field-service skill is in `skills/field-service/SKILL.md`.

This repository contains connector configuration, instructions, documentation,
branding and its packaging script. Clasp's hosted MCP implementation,
application, database and credentials are not included. Clasp authentication
and workspace permissions still apply. See `LICENSE` for this package's license.

## Grok and Grok Bot setup and reviewer testing

The marketplace submission form is
https://x.ai/bot/marketplace/submit-a-plugin. It accepts this repository or the
MCP endpoint. Marketplace submission and approval are separate from adding a
custom connector. Grok is currently labeled "coming soon" on that form;
packaging support does not establish a live listing or Grok Bot acceptance.

For custom-connector testing on grok.com, open the connector settings, add
`https://mcp.clasp.pro/mcp`, and complete Clasp's OAuth sign-in and consent.
Confirm the intended Clasp workspace before using tools. The plugin contains
no OAuth client secret; any platform-specific client setup is coordinated
separately with Clasp.

Reviewers can request a dedicated authorized QA account from team@clasp.pro.
Provide any agreed test credentials privately in the submission form, never in
this repository, a public issue, or a chat prompt.

1. Call `get_actor_profile` and verify the intended workspace and granted
   capabilities. A Connected badge alone is not a successful tool test.
2. Call `find_customers` for `Clasp marketplace no-match verification` and
   confirm a real tool response. Do not assume a particular result count.
3. Capture the actual discovered tool names and check them against the tools
   authorized for that connection. The service catalog size is not a promise
   that every account or provider exposes all tools.
4. Test additional workflows only in the authorized QA workspace. Customer,
   job, estimate and invoice creation tests must remain synthetic and unsent.
   Do not send messages, issue invoices or collect payments as setup checks.
5. Repeat discovery and tool execution separately in Grok Bot before claiming
   Grok Bot support or confirming in-app acceptance for that platform.

If tools disappear, report the time and time zone, grok.com versus Grok Bot,
and the affected Grok account email privately to support. Never include tokens.

The existing square PNG has an opaque background plate:
[Clasp logo](https://raw.githubusercontent.com/giveablu/clasp-ai-plugin/main/assets/icon.png).
Privacy: https://clasp.pro/privacy. Terms: https://clasp.pro/terms.

The package layouts follow the
[marketplace plugin reference](https://cursor.com/docs/reference/plugins) and
[Agent Plugins MCP format](https://agent-plugins.org/plugin-authors/mcp-servers).

## Install in Claude

Upload the ZIP through **Customize → Plugins → Add → Upload plugin**. Open its
Connectors tab and connect Clasp. For a private test connection, choose
**Use your own OAuth client** and enter the Clasp client registered for Claude.
For a public directory release, Clasp supplies that client securely through
Anthropic's developer portal instead.

Uploading this package does not create the connection. For public release,
Clasp must submit the plugin bundle and its remote MCP server as two separate
items in Anthropic's developer portal. The repository can remain private during
validation and review, but Anthropic requires it to be public before the
listing goes live.

The same package layout loads in Claude Code with
`claude --plugin-dir /absolute/path/to/clasp-ai-plugin`. The skill is
`/clasp:field-service`. Claude Code's loopback OAuth flow needs its own approved
registration; the hosted Claude callback is not a loopback callback. This
package does not establish Claude Code OAuth compatibility.

## Install in Perplexity

Open **Plugins → Add custom → Upload plugin or skill**, then upload the same
ZIP. Perplexity explicitly supports the Claude manifest location and
`.mcp.json`, so no second copy of the plugin is needed. Confirm that both the
field-service skill and Clasp connector appear, then open the connector to
authenticate. If Perplexity asks for OAuth client credentials, enter the Clasp
client registered for Perplexity in its secure connector form. Never paste
credentials into a chat or put them in this ZIP.

This release targets a personal Perplexity installation, not an organization
or Enterprise connector. If Plugins is unavailable, add the remote connector
through **Customize → Connectors** using `https://mcp.clasp.pro/mcp`, OAuth and
Streamable HTTP; the bundled skill is then a separate installation.

## Verify and disconnect

Ask Clasp for the connection profile, then search for a synthetic no-match
customer. Confirm the intended company and the actual tool call. A Connected
badge is insufficient. Use only an authorized QA workspace for mutation tests;
real customer sends and payments are not installation checks.

Disconnect in the provider and revoke the matching grant in Clasp. Removing a
plugin can leave its connector connected, so verify both independently.

Privacy: https://clasp.pro/privacy. Terms: https://clasp.pro/terms.
Support: https://clasp.pro/support.

## Build

From this repository, run:

```sh
python3 scripts/build-plugin.py --output /absolute/path/outside-this-repository
```

The build includes only the eight named runtime/documentation/asset files;
it excludes Git history, the build script, local configuration and credentials.
It writes a ZIP and SHA-256 checksum. The builder checks the endpoint, both
transport formats, matching manifest versions and archive integrity. Validate
the root manifests against the official Agent Plugins schemas as part of release
review, and test authentication and tools in each target platform separately.

This package is proprietary Clasp software; see `LICENSE`.
