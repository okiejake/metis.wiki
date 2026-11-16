Where a transaction's money went. A plain purchase has one line, and a split has several.

part of the [database](database) · guide: [transactions](transactions#lines)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="transaction_id"></a>`transaction_id` | bigint | FK | [`transactions.id`](transactions-table#id) | yes |  |
| <a id="amount"></a>`amount` | decimal(14,2) |  |  |  | always positive |
| <a id="budget_id"></a>`budget_id` | bigint | FK | [`budgets.id`](budgets-table#id) | no |  |
| <a id="expected_transaction_id"></a>`expected_transaction_id` | bigint | FK | [`expected_transactions.id`](expected_transactions-table#id) | no |  |
| <a id="note"></a>`note` | text |  |  |  |  |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`transaction_id`](#transaction_id) → [`transactions.id`](transactions-table#id): each transaction line has exactly one transaction; a transaction has zero or many transaction lines.
- [`budget_id`](#budget_id) → [`budgets.id`](budgets-table#id): each transaction line has zero or one budget; a budget has zero or many transaction lines.
- [`expected_transaction_id`](#expected_transaction_id) → [`expected_transactions.id`](expected_transactions-table#id): each transaction line has zero or one expected transaction; an expected transaction has zero or many transaction lines.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each transaction line has exactly one user; a user has zero or many transaction lines.
<!-- /relationships -->

## decisions

- Each line points at exactly one of a budget or an expected transaction.
- A line that pays an expected transaction counts against that expected transaction's budget, so the two can't disagree.
- Paying a bill out of a different budget is an [assignment](assignments-table): move the money first, and the move shows on both budgets.
- Income with no plan gets a line pointing at to assign.
