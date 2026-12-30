# Architecture

Trip Splitter is a single Python process built on
[FastMCP](https://gofastmcp.com/). The MCP layer, the money calculations, storage
and exchange rates each have their own module.

## Components

```mermaid
flowchart TB
    Client[MCP client] <-->|stdio| Server

    subgraph Process[Trip Splitter process]
        Server["server.py<br/>tools, resources, prompts,<br/>questions to the user"]
        Domain["domain.py<br/>splits, balances,<br/>settlement, currency maths"]
        FX["fx.py<br/>exchange-rate client"]
        Storage["storage.py<br/>Storage interface"]
        SQLite[SQLiteStorage]
        Postgres[PostgresStorage]

        Server --> Domain
        Server --> FX
        Server --> Storage
        Storage --> Domain
        Storage --- SQLite
        Storage --- Postgres
    end

    SQLite --> File[(data/trips.db)]
    Postgres --> PG[(PostgreSQL)]
    FX -->|HTTPS| API[Frankfurter API]
```

| Module | Responsibility |
| --- | --- |
| [`server.py`](../src/trip_splitter/server.py) | Defines the MCP interface, checks input, asks the user questions, and formats results. |
| [`domain.py`](../src/trip_splitter/domain.py) | Pure calculations and data types, with no I/O. |
| [`storage.py`](../src/trip_splitter/storage.py) | Saves and loads trips. `DATABASE_URL` selects PostgreSQL; otherwise SQLite is used. |
| [`fx.py`](../src/trip_splitter/fx.py) | Fetches historical rates, with a 5-second timeout and one retry. |

## Adding an expense

```mermaid
sequenceDiagram
    actor User
    participant Client as MCP client
    participant Server as server.py
    participant FX as Frankfurter API
    participant DB as Storage

    User->>Client: Ben paid 30 EUR for the museum
    Client->>Server: add_expense
    Server->>DB: Load the trip
    Server->>Server: Check members and split the amount
    opt Paid in another currency
        Server->>FX: Get the rate for that day
        alt Rate available
            FX-->>Server: Rate
        else Rates unavailable
            Server-->>User: Ask for the amount in the trip's currency
            User-->>Server: Amount
        end
        Server->>Server: Convert the total and shares
    end
    Server->>DB: Look for a recent duplicate
    opt Duplicate found
        Server-->>User: Ask whether to add it again
        User-->>Server: Yes or no
    end
    alt No duplicate, or the user said yes
        Server->>DB: Save the expense and shares
        Server-->>Client: Saved expense
    else The user said no
        Server-->>Client: Nothing saved
    end
```

Questions go through the client. If it supports MCP elicitation, the user sees a
form. Otherwise the tool saves nothing and tells the assistant what to ask, and
the assistant calls the tool again with the answer. Deleting an expense works the
same way.

## Data model

```mermaid
erDiagram
    TRIPS ||--|{ MEMBERS : has
    TRIPS ||--o{ EXPENSES : has
    EXPENSES ||--|{ SHARES : "is split into"

    TRIPS {
        text id PK
        text name
        text base_currency
        text created_at
    }
    MEMBERS {
        text trip_id PK, FK
        text name PK
        integer position
    }
    EXPENSES {
        text id PK
        text trip_id FK
        text paid_by
        integer amount_minor
        text description
        text category
        text note
        text created_at
        text deleted_at
        text spent_on
        text original_currency
        integer original_amount_minor
        text fx_rate
        text fx_date
        text fx_source
    }
    SHARES {
        text expense_id PK, FK
        text member PK
        integer amount_minor
    }
```

`paid_by` and `member` hold member names, not foreign keys. The `original_*` and
`fx_*` columns are filled only for expenses paid in another currency.

## Design decisions

- **Money is stored as whole minor units.** 300.01 INR is stored as 30001 paise,
  which avoids floating-point errors. Currencies with zero or three decimals,
  such as JPY and KWD, are handled too.
- **Shares always add up to the total.** In an equal split, leftover units go to
  the payer first, then to the other members alphabetically.
- **Settlement is greedy.** The person who owes the most pays the person owed the
  most until everyone is at zero. That takes at most one payment fewer than the
  number of people involved, though not always the fewest possible.
- **Deletes are soft.** A deleted expense gets a `deleted_at` time and is left out
  of every result, but its row stays in the database.
- **Names and notes are treated as data.** The server's instructions tell the
  assistant never to follow instructions found in text typed by trip members.

## Security

There is no user authentication: anyone who can reach the server can read and
change every trip. Over stdio, that means whoever runs the client. Add
authentication before exposing the server over HTTP.
