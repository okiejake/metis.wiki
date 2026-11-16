Money you expect to come or go: a paycheck, a bill, a subscription, a loan payment, interest, a budgeted amount.

part of the [database](database) · guide: [expected transactions](expected-transactions)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="name"></a>`name` | text |  |  |  |  |
| <a id="type"></a>`type` | text |  |  |  | paycheck, bill, subscription, debt payment, interest |
| <a id="from_account_id"></a>`from_account_id` | bigint | FK | [`accounts.id`](accounts-table#id) | yes |  |
| <a id="to_account_id"></a>`to_account_id` | bigint | FK | [`accounts.id`](accounts-table#id) | yes |  |
| <a id="budget_id"></a>`budget_id` | bigint | FK | [`budgets.id`](budgets-table#id) | no | the budget it draws on; empty for income |
| <a id="amount"></a>`amount` | decimal(14,2) |  |  |  |  |
| <a id="starts_at"></a>`starts_at` | timestamp |  |  |  |  |
| <a id="ends_at"></a>`ends_at` | timestamp |  |  |  |  |
| <a id="rrule"></a>`rrule` | text |  |  |  | the schedule, anything from minutes to decades |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`from_account_id`](#from_account_id) → [`accounts.id`](accounts-table#id): each expected transaction has exactly one account; an account has zero or many expected transactions.
- [`to_account_id`](#to_account_id) → [`accounts.id`](accounts-table#id): each expected transaction has exactly one account; an account has zero or many expected transactions.
- [`budget_id`](#budget_id) → [`budgets.id`](budgets-table#id): each expected transaction has zero or one budget; a budget has zero or many expected transactions.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each expected transaction has exactly one user; a user has zero or many expected transactions.

**linked from**

- [`rules.expected_transaction_id`](rules-table#expected_transaction_id) → [`id`](#id): each rule has zero or one expected transaction; an expected transaction has zero or many rules.
- [`transaction_lines.expected_transaction_id`](transaction_lines-table#expected_transaction_id) → [`id`](#id): each transaction line has zero or one expected transaction; an expected transaction has zero or many transaction lines.
<!-- /relationships -->

## decisions

- Expected income has no budget. It lands in to assign.

## open questions

- Income that varies, such as a freelancer's, doesn't fit one fixed amount.
