What money is for: groceries, gas, fun money, the kids' fund, college. Budgets are also the categories.

part of the [database](database) · guide: [budgets](budgets)

## columns

| column | type | key | links to | required | notes |
| --- | --- | --- | --- | --- | --- |
| <a id="id"></a>`id` | bigint | PK |  | yes |  |
| <a id="parent_id"></a>`parent_id` | bigint | FK | [`budgets.id`](budgets-table#id) | no | the budget this one sits under |
| <a id="name"></a>`name` | text |  |  |  |  |
| <a id="priority"></a>`priority` | integer |  |  |  | the order budgets fill in, 1 first; empty for a spending budget |
| <a id="fill_basis"></a>`fill_basis` | text |  |  |  | `amount` or `income_percent` |
| <a id="fill_value"></a>`fill_value` | decimal(14,2) |  |  |  | the amount, or the percent of income |
| <a id="fill_rrule"></a>`fill_rrule` | text |  |  |  | how often it fills |
| <a id="target_amount"></a>`target_amount` | decimal(14,2) |  |  |  | what it fills up to |
| <a id="target_date"></a>`target_date` | date |  |  |  | when it should be full |
| <a id="rolls_over"></a>`rolls_over` | boolean |  |  |  | keeps its leftover into the next period |
| <a id="backing_account_id"></a>`backing_account_id` | bigint | FK | [`accounts.id`](accounts-table#id) | no | the real account the money is kept in, if any |
| <a id="user_id"></a>`user_id` | bigint | FK | [`users.id`](users-table#id) | yes |  |
| <a id="created_at"></a>`created_at` | timestamp |  |  |  |  |

## relationships

<!-- relationships -->
<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->
**links to**

- [`parent_id`](#parent_id) → [`id`](#id): each budget sits under zero or one other budget, which can hold zero or many.
- [`backing_account_id`](#backing_account_id) → [`accounts.id`](accounts-table#id): each budget has zero or one account; an account has zero or many budgets.
- [`user_id`](#user_id) → [`users.id`](users-table#id): each budget has exactly one user; a user has zero or many budgets.

**linked from**

- [`accounts.default_budget_id`](accounts-table#default_budget_id) → [`id`](#id): each account has zero or one budget; a budget has zero or many accounts.
- [`assignments.from_budget_id`](assignments-table#from_budget_id) → [`id`](#id): each assignment has exactly one budget; a budget has zero or many assignments.
- [`assignments.to_budget_id`](assignments-table#to_budget_id) → [`id`](#id): each assignment has exactly one budget; a budget has zero or many assignments.
- [`expected_transactions.budget_id`](expected_transactions-table#budget_id) → [`id`](#id): each expected transaction has zero or one budget; a budget has zero or many expected transactions.
- [`rules.budget_id`](rules-table#budget_id) → [`id`](#id): each rule has zero or one budget; a budget has zero or many rules.
- [`transaction_lines.budget_id`](transaction_lines-table#budget_id) → [`id`](#id): each transaction line has zero or one budget; a budget has zero or many transaction lines.
<!-- /relationships -->

## decisions

- **To assign** is a real budget row, one per user. Income with no plan lands there, so every assignment and every line names a budget.
- Spending, fund and goal are starting presets for the fill settings, not a stored kind.
- A spending budget starts fresh each period unless `rolls_over` is set. Its leftover goes back to to assign.
- A budget can name a backing account but never depends on one. Where saved money lives is a separate investment decision.

## open questions

- A percent of income: gross or net? Net is assumed.
- When money is spent from a full fund, does it refill on the same rule by itself?
- How Metis finds the to assign row: a flag, or a fixed key.
