# MCP adapter

This adapter normalizes tool metadata and schemas before they enter ScopeGuard.

The default project never connects to a live MCP server. A production integration should provide authentication, transport isolation, retries, and an explicit ToolPolicy for every exposed tool.

