Files that belong to an account, such as loan terms or a written agreement with a service provider.

part of the [database](database) · guide: [accounts](accounts#links-and-agreements)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="account_id"></a>`account_id` | bigint | FK | [`accounts.id`](accounts-table#id) | yes |  |
| <a id="kind"></a>`kind` | text |  |  |  | what the file is, such as an agreement or loan terms |
| <a id="filename"></a>`filename` | text |  |  |  |  |
| <a id="storage_key"></a>`storage_key` | text |  |  |  | where the file is stored |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`account_id`](#account_id) → [`accounts.id`](accounts-table#id): each document has exactly one account; an account has zero or many documents.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each document has exactly one user; a user has zero or many documents.
<!-- /relationships -->
