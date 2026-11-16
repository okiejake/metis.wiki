What the bank recorded: the date, the amount, the account it posted to, and who was on the other side.

part of the [database](database) · guide: [transactions](transactions)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="account_id"></a>`account_id` | bigint | FK | [`accounts.id`](accounts-table#id) | yes | the account it posted to |
| <a id="counterparty_account_id"></a>`counterparty_account_id` | bigint | FK | [`accounts.id`](accounts-table#id) | no | the other side: a store, an employer, or another of your own accounts |
| <a id="posted_on"></a>`posted_on` | date |  |  |  |  |
| <a id="amount"></a>`amount` | decimal(14,2) |  |  |  | negative is money out of the account |
| <a id="description"></a>`description` | text |  |  |  | as the bank wrote it |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`account_id`](#account_id) → [`accounts.id`](accounts-table#id): each transaction has exactly one account; an account has zero or many transactions.
- [`counterparty_account_id`](#counterparty_account_id) → [`accounts.id`](accounts-table#id): each transaction has zero or one account; an account has zero or many transactions.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each transaction has exactly one user; a user has zero or many transactions.

**linked from**

- [`transaction_lines.transaction_id`](transaction_lines-table#transaction_id) → [`id`](#id): each transaction line has exactly one transaction; a transaction has zero or many transaction lines.
<!-- /relationships -->

## decisions

- A transaction's [lines](transaction_lines-table) add up to its amount, without its sign. Nothing is left over on the transaction itself.
- Money moving between two of your own accounts, such as a card payment, has no lines. It touches no budget.
