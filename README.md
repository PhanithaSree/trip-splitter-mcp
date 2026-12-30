# Trip Splitter MCP Server

Track shared trip expenses by chatting with your AI assistant. Trip Splitter is
a Python [MCP](https://modelcontextprotocol.io/) server that records who paid
for what, works out balances, and tells the group who should pay whom.

- Split a cost equally, between some members, or by exact amounts.
- Record expenses in other currencies, converted at that day's exchange rate.
- Get a short list of payments that settles the whole trip.
- Get asked before a likely duplicate is saved or an expense is deleted.
- Store data in a local SQLite file, or in PostgreSQL.

```mermaid
flowchart LR
    User([You]) -->|chat| Client[MCP client<br/>VS Code Copilot Chat]
    Client <-->|MCP over stdio| Server[Trip Splitter server]
    Server <--> DB[(SQLite or<br/>PostgreSQL)]
    Server -->|exchange rates| FX[Frankfurter API]
```

**More documentation:** [Usage guide](docs/USAGE.md) ·
[Architecture](docs/ARCHITECTURE.md)

## Quick start

You need Python 3.11 or newer, [uv](https://docs.astral.sh/uv/), and VS Code with
Copilot Chat.

1. Clone the repository and install the dependencies:

   ```shell
   git clone https://github.com/PhanithaSree/trip-splitter-mcp.git
   cd trip-splitter-mcp
   uv sync
   ```

2. Open the `trip-splitter-mcp` folder in VS Code. The included
   [`.vscode/mcp.json`](.vscode/mcp.json) registers the server.
3. Open Copilot Chat in agent mode and ask:

   > Create a trip called Goa with Asha, Ben and Chitra.

Copilot starts the server when it needs it, so you don't have to run it yourself.

## Example

> **You:** Asha paid 9000 for the hotel, split between everyone.
>
> **You:** Ben paid 1500 for dinner, just for Asha and Ben.
>
> **You:** Chitra paid 1200 for scooters: 500 for Asha, 300 for Ben, 400 for Chitra.
>
> **You:** Who owes whom?

| From | To | Amount |
| --- | --- | --- |
| Ben | Asha | 2550.00 INR |
| Chitra | Asha | 2200.00 INR |

The [usage guide](docs/USAGE.md) works through this trip step by step.

## Tools

| Tool | What it does |
| --- | --- |
| `create_trip` | Creates a trip with its members and currency (INR by default). |
| `list_trips` | Lists the 50 most recent trips and their IDs. |
| `add_member` | Adds a person to a trip. |
| `add_expense` | Records an expense, who paid, and how it is split. |
| `list_expenses` | Shows recent expenses and the trip's total spending. |
| `get_balances` | Shows who is owed money and who owes it. |
| `settle_up` | Works out the payments that settle the trip. |
| `delete_expense` | Removes an expense after confirmation. |

The server also offers two resources (`trip://{trip_id}/ledger` and
`trip://{trip_id}/members`) and two prompts (**Trip summary** and
**Settle-up message**).

## Configuration

Everything is optional. By default, data is stored in `data/trips.db`, which Git
ignores.

| Environment variable | Purpose |
| --- | --- |
| `TRIP_SPLITTER_DB` | Path of the SQLite database file. |
| `DATABASE_URL` | Uses PostgreSQL instead of SQLite. TLS is required unless the connection string sets `sslmode`. |
| `TRIP_SPLITTER_STATE_KEY` | A fixed key for sealing request state, so pending questions survive a restart. |

## Development

Run the tests:

```shell
uv run pytest
```

Open the server in the MCP Inspector to try the tools by hand:

```shell
uv run fastmcp dev inspector src/trip_splitter/server.py
```

`uv run trip-splitter` starts the server over stdio, where it waits for an MCP
client.

## Troubleshooting

- **The server does not start:** check that `uv --version` works in a terminal,
  that you opened the repository folder itself in VS Code, and that `uv sync`
  succeeded. If `uv` isn't on your `PATH`, set `command` in `.vscode/mcp.json` to
  its full path.
- **"Cannot start an MCP server before the session runtime has been created":**
  send a message in Copilot Chat first, then start the server again.
- **Trips or expenses are missing:** check that `TRIP_SPLITTER_DB` or
  `DATABASE_URL` hasn't changed since you added them.

## License

[MIT](LICENSE)
