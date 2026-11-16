Where money is, and the people and businesses it moves between: checking, a credit card, a 401k, an auto loan, an employer, a grocery store, a lawyer.

part of the [database](database) · guide: [accounts](accounts)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="parent_id"></a>`parent_id` | bigint | FK | [`accounts.id`](accounts-table#id) | no | the account this one sits under |
| <a id="name"></a>`name` | text |  |  |  |  |
| <a id="class"></a>`class` | text |  |  |  | `asset`, `liability`, `income` or `expense` |
| <a id="type"></a>`type` | text |  |  |  | checking, credit card, 401k, auto loan, employer, store, service provider |
| <a id="on_budget"></a>`on_budget` | boolean |  |  |  | whether this account's money is routed through budgets: checking and cards yes, a 401k no |
| <a id="default_budget_id"></a>`default_budget_id` | bigint | FK | [`budgets.id`](budgets-table#id) | no | where a purchase here lands, unless a rule or you say otherwise |
| <a id="url"></a>`url` | text |  |  |  | the institution's site, most useful for an account that will see more transactions |
| <a id="opening_balance"></a>`opening_balance` | decimal(14,2) |  |  |  | a loan's starting balance, or checking's starting cash |
| <a id="opening_date"></a>`opening_date` | date |  |  |  | the day the opening balance is from |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`parent_id`](#parent_id) → [`id`](#id): each account sits under zero or one other account, which can hold zero or many.
- [`default_budget_id`](#default_budget_id) → [`budgets.id`](budgets-table#id): each account has zero or one budget; a budget has zero or many accounts.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each account has exactly one user; a user has zero or many accounts.

**linked from**

- [`budgets.backing_account_id`](budgets-table#backing_account_id) → [`id`](#id): each budget has zero or one account; an account has zero or many budgets.
- [`documents.account_id`](documents-table#account_id) → [`id`](#id): each document has exactly one account; an account has zero or many documents.
- [`expected_transactions.from_account_id`](expected_transactions-table#from_account_id) → [`id`](#id): each expected transaction has exactly one account; an account has zero or many expected transactions.
- [`expected_transactions.to_account_id`](expected_transactions-table#to_account_id) → [`id`](#id): each expected transaction has exactly one account; an account has zero or many expected transactions.
- [`rules.counterparty_account_id`](rules-table#counterparty_account_id) → [`id`](#id): each rule has zero or one account; an account has zero or many rules.
- [`transactions.account_id`](transactions-table#account_id) → [`id`](#id): each transaction has exactly one account; an account has zero or many transactions.
- [`transactions.counterparty_account_id`](transactions-table#counterparty_account_id) → [`id`](#id): each transaction has zero or one account; an account has zero or many transactions.
<!-- /relationships -->

## decisions

- Accounts form a tree through `parent_id`.
- `asset` and `liability` accounts are your own. `income` and `expense` accounts are the parties money comes from and goes to.
- Agreements, such as loan terms, are kept in [documents](documents-table).
