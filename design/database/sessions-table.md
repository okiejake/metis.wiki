A signed-in browser.

part of the [database](database)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="token_hash"></a>`token_hash` | text | UQ |  |  |  |
| <a id="expires_at"></a>`expires_at` | timestamp |  |  |  |  |
| <a id="last_seen_at"></a>`last_seen_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`user_id`](#user_id) → [`users.id`](users-table#id): each session has exactly one user; a user has zero or many sessions.
<!-- /relationships -->
