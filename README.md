# Personal Finance Manager

A FastAPI service for recording income and expenses. Each account has its own transaction history. The balance is calculated from that history on demand.

## Local setup

Use Python 3.12 and MySQL. From the repository root on macOS or Linux, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Run [database/schema.sql](database/schema.sql) in a MySQL client to create `finance_managerDB` and its tables. Give the application user access to this database.

Create a local `.env` file with the following fields. Replace the placeholders with your own values. You can generate the signing key with `python -c "import secrets; print(secrets.token_hex(32))"`.

```dotenv
SECRET_KEY=replace_with_generated_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=mysql+pymysql://app_user:replace_with_password@localhost:3306/finance_managerDB
```

Keep `.env` out of version control. Start the development server with

```bash
python -m uvicorn app.main:app --reload
```

### Upgrading an existing database

Back up the database, then run [002_add_transaction_created_at.sql](database/migrations/002_add_transaction_created_at.sql) once before starting this version. It adds a nullable column and leaves existing rows unchanged. Databases older than the income/expense field need [001](database/migrations/001_add_transaction_type.sql) first.

## Accounts and sign-in

New passwords need at least 12 characters, five different ones, and must not contain the username. Existing accounts keep their passwords.

After 5 failed sign-ins for one account from one address, or 20 from one address, `POST /login` returns 429 with `Retry-After` for up to 15 minutes. Counters are held in the API process: they reset on restart and are not shared between several instances. Behind a reverse proxy, configure Uvicorn's `--forwarded-allow-ips` so clients are not all seen as the proxy.

## Record a transaction

Open the [local API docs](http://127.0.0.1:8000/docs). Register a user with `POST /register`, then use **Authorize** with the same username and password. The login endpoint takes form data.

Send this JSON to `POST /transactions` to record an expense.

```json
{
  "amount": 120.50,
  "transaction_type": "expense",
  "category": "Groceries"
}
```

Use a positive amount for both `income` and `expense`. The amount must fit MySQL’s `DECIMAL(10, 2)` column. The API rejects fractions of a cent and amounts above 99,999,999.99. The API takes the account ID from the authenticated user. A new account with just this expense has a balance of −120.50.

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/register` | Create an account |
| POST | `/login` | Exchange form credentials for a bearer token |
| GET | `/me` | Show the current account |
| POST | `/transactions` | Add income or an expense |
| GET | `/transactions` | List this account’s transactions, oldest first. Page with `limit` (up to 1000, the default) and `offset` |
| GET | `/balance` | Return income minus expenses |

## Tests

```bash
python -m pytest
```

The tests cover password hashing, token handling, decimal balances and account isolation. Balance tests use an in-memory SQLite database. A running MySQL server is only needed for the application. CI also upgrades the previous schema on MySQL 8.4 and runs the API tests against it.

## Scope

The API currently supports creating and listing transactions. Editing, deletion and filtering are open areas for future work.
