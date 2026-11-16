How Metis assigns transactions for you. Designed next, so it's drawn dashed on the map.

part of the [database](database) · guide: [rules](rules)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="priority"></a>`priority` | integer |  |  |  | the order rules are tried in |
| <a id="conditions"></a>`conditions` | json |  |  |  | what a transaction must match: account, counterparty, description, amount, date |
| <a id="counterparty_account_id"></a>`counterparty_account_id` | bigint | FK | [`accounts.id`](accounts-table#id) | no | sets the transaction's counterparty |
| <a id="budget_id"></a>`budget_id` | bigint | FK | [`budgets.id`](budgets-table#id) | no | writes a line to this budget |
| <a id="expected_transaction_id"></a>`expected_transaction_id` | bigint | FK | [`expected_transactions.id`](expected_transactions-table#id) | no | writes a line that pays this expected transaction |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`counterparty_account_id`](#counterparty_account_id) → [`accounts.id`](accounts-table#id): each rule has zero or one account; an account has zero or many rules.
- [`budget_id`](#budget_id) → [`budgets.id`](budgets-table#id): each rule has zero or one budget; a budget has zero or many rules.
- [`expected_transaction_id`](#expected_transaction_id) → [`expected_transactions.id`](expected_transactions-table#id): each rule has zero or one expected transaction; an expected transaction has zero or many rules.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each rule has exactly one user; a user has zero or many rules.
<!-- /relationships -->

## decisions

- Rules are part of [assigning money](assigning-money).

## open questions

- The whole table is a first sketch.
