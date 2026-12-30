# Usage guide

You use Trip Splitter by asking your assistant in plain language; it picks the
right tool. This guide follows one trip from start to finish. For installation,
see the [README](../README.md#quick-start).

## 1. Create a trip

> Create a trip called Goa with Asha, Ben and Chitra.

Include everyone, yourself too. The trip's currency is INR unless you name
another one, for example "in EUR". It can't be changed later.

Each trip gets an ID such as `trip_1a2b3c4d`. The assistant uses it behind the
scenes and can look it up with `list_trips`.

If someone joins later, say "Add Dev to the Goa trip." Earlier expenses keep
their original split.

## 2. Add expenses

| Split | Ask |
| --- | --- |
| Equally, everyone | Asha paid 9000 for the hotel. |
| Equally, some members | Ben paid 1500 for dinner, just for Asha and Ben. |
| Exact amounts | Chitra paid 1200 for scooters: 500 for Asha, 300 for Ben, 400 for Chitra. |

Exact amounts must add up to the total. You can also mention the date, a note,
or a category: `food`, `stay`, `travel`, `activities`, `shopping` or `other`.

### Other currencies

> Ben paid 30 EUR for the museum on 9 November 2026.

The expense is converted to the trip's currency at that day's rate, or the
closest earlier one. The original amount and the rate are kept with it. If rates
are unavailable, you are asked what the amount was in the trip's currency.

### Duplicates

If the same person, amount and description were added in the last 10 minutes, you
are asked before it is saved again.

## 3. Check balances

> How does everyone stand on the Goa trip?

| Member | Paid | Share | Balance |
| --- | --- | --- | --- |
| Asha | 9000.00 | 4250.00 | 4750.00 |
| Ben | 1500.00 | 4050.00 | -2550.00 |
| Chitra | 1200.00 | 3400.00 | -2200.00 |

These are the three expenses from the table in step 2. A positive balance means
the member is owed money; a negative one means they owe it. The tool returns the
balances; the other columns show where they come from.

## 4. Settle up

> Who owes whom for Goa?

- Ben pays Asha 2550.00 INR
- Chitra pays Asha 2200.00 INR

Trip Splitter calculates these payments but doesn't send money or record that
they were made, so the balances stay the same afterwards.

## 5. Fix a mistake

> Delete the scooters expense from Goa.

You are asked to confirm first. There is no edit tool: to change an expense,
delete it and add it again.

## Prompts and resources

Clients that support them can also use:

| Name | Type | Gives you |
| --- | --- | --- |
| Trip summary | Prompt | A short trip summary for the group chat. |
| Settle-up message | Prompt | A friendly WhatsApp message listing who pays whom. |
| `trip://{trip_id}/ledger` | Resource | Members, totals, balances and up to 200 recent expenses. |
| `trip://{trip_id}/members` | Resource | The trip's members, in the order they joined. |

Both prompts need the trip's ID.

## Limits

- 20 members per trip
- 1,000,000,000 per expense, in the currency it was paid in
- Expense dates can't be in the future
