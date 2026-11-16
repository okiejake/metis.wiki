A person who signs in to Metis.

part of the [database](database)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="slug"></a>`slug` | text | UQ |  |  |  |
| <a id="display_name"></a>`display_name` | text |  |  |  |  |
| <a id="email"></a>`email` | text |  |  |  |  |
| <a id="password_hash"></a>`password_hash` | text |  |  |  |  |
| <a id="failed_attempts"></a>`failed_attempts` | integer |  |  |  |  |
| <a id="locked_until"></a>`locked_until` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**linked from**

- [`accounts.user_id`](accounts-table#user_id) → [`id`](#id): each account has exactly one user; a user has zero or many accounts.
- [`budgets.user_id`](budgets-table#user_id) → [`id`](#id): each budget has exactly one user; a user has zero or many budgets.
- [`documents.user_id`](documents-table#user_id) → [`id`](#id): each document has exactly one user; a user has zero or many documents.
- [`assignments.user_id`](assignments-table#user_id) → [`id`](#id): each assignment has exactly one user; a user has zero or many assignments.
- [`expected_transactions.user_id`](expected_transactions-table#user_id) → [`id`](#id): each expected transaction has exactly one user; a user has zero or many expected transactions.
- [`rules.user_id`](rules-table#user_id) → [`id`](#id): each rule has exactly one user; a user has zero or many rules.
- [`transactions.user_id`](transactions-table#user_id) → [`id`](#id): each transaction has exactly one user; a user has zero or many transactions.
- [`transaction_lines.user_id`](transaction_lines-table#user_id) → [`id`](#id): each transaction line has exactly one user; a user has zero or many transaction lines.
- [`sessions.user_id`](sessions-table#user_id) → [`id`](#id): each session has exactly one user; a user has zero or many sessions.
<!-- /relationships -->
