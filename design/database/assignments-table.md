Money set aside, or moved between budgets. Income lands in to assign, and assignments move it to where it's needed.

part of the [database](database) · guide: [assigning money](assigning-money)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="from_budget_id"></a>`from_budget_id` | bigint | FK | [`budgets.id`](budgets-table#id) | yes | where the money comes from, often to assign |
| <a id="to_budget_id"></a>`to_budget_id` | bigint | FK | [`budgets.id`](budgets-table#id) | yes |  |
| <a id="amount"></a>`amount` | decimal(14,2) |  |  |  |  |
| <a id="assigned_on"></a>`assigned_on` | date |  |  |  |  |
| <a id="note"></a>`note` | text |  |  |  |  |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`from_budget_id`](#from_budget_id) → [`budgets.id`](budgets-table#id): each assignment has exactly one budget; a budget has zero or many assignments.
- [`to_budget_id`](#to_budget_id) → [`budgets.id`](budgets-table#id): each assignment has exactly one budget; a budget has zero or many assignments.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each assignment has exactly one user; a user has zero or many assignments.
<!-- /relationships -->

## decisions

- Both ends always name a budget, since to assign is a real row.
- When income lands, Metis proposes assignments that follow priority, and you confirm them.
