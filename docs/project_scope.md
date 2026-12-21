# Project scope

An authenticated user can add income and expenses, list their own transactions and check their balance. The API derives the account from the bearer token. MySQL stores each amount as a positive decimal. A SQL aggregate subtracts expenses from income when the user requests the balance.

The [README](../README.md) covers local setup and tests. Run `database/schema.sql` for a new database. The optional `database/seed.sql` script truncates both tables and inserts sample rows with dummy password hashes. Use it only on a disposable database. To test login, create an account through `POST /register`.

## Future work

- Add transaction dates, filtering and pagination.
- Support editing and deleting transactions.
- Manage categories and report monthly totals.
- Manage schema changes with Alembic.
- Provide a Docker setup and a web client.
