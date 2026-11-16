Two tables sit at the center: [accounts](accounts-table) are where money is, and [budgets](budgets-table) are what it's for.

part of [design](design)

## the map

[![database map](images/database-map.png)](images/database-map.svg)

Teal: the two centers. Blue: core. Grey: foundation. Purple and dashed: designed next. Each line runs from the column holding the link to the column it points at. Crow's foot: many. Two bars: exactly one. Bar and circle: zero or one. Not drawn: `user_id` and `created_at` on every core table.

## tables

| table | what it holds |
| --- | --- |
| [accounts](accounts-table) | where money is, and the parties it moves between |
| [budgets](budgets-table) | what money is for; also the categories |
| [assignments](assignments-table) | money set aside, or moved between budgets |
| [transactions](transactions-table) | what the bank recorded |
| [transaction_lines](transaction_lines-table) | where a transaction's money went |
| [expected_transactions](expected_transactions-table) | money you expect to come or go |
| [rules](rules-table) | how transactions get assigned (designed next) |
| [documents](documents-table) | files that belong to an account |
| [users](users-table) | people who sign in |
| [sessions](sessions-table) | signed-in browsers |
| [applied_migrations](applied_migrations-table) | changes applied to the database |

## conventions

- Every link is a foreign key the database enforces.
- Money is `decimal(14,2)`.
- Schedules are repeat rules (`rrule`).
- Every core table has `user_id` and `created_at`.
- In a columns table, `required` is `yes` when a value must always be set, and `no` when it may be empty. Blank means not decided yet.

## decisions

- Budgets are the categories. An account's default budget keeps categories on accounts: a purchase at the grocery store lands in groceries, unless a rule or you say otherwise.
- Money stays in your accounts. Budgets set parts of it aside.
- Planned money isn't stored. Expected transactions are expanded from their schedules, and planned assignments from each budget's fill rule.

## left out for now

Imports and templates, card statements, suggestions, and amounts that change over time.

## redrawing the map

Edit a table's columns on its page, then run `python3 design/database/build_map.py` from a clone of the wiki. It rewrites each page's relationships and redraws the map. It needs Graphviz and librsvg.
