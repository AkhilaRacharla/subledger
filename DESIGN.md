# SubLedger: Low-Level Design

Backend for SaaS plans, customers, subscriptions, invoices, payments and an append-only ledger.

Stack: Python, FastAPI, SQLAlchemy, PostgreSQL.

Layers: `Route -> Service -> Repository -> Database`

## 1. Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMER ||--o{ SUBSCRIPTION : has
    PLAN ||--o{ SUBSCRIPTION : "is used by"
    SUBSCRIPTION ||--o{ INVOICE : generates
    CUSTOMER ||--o{ INVOICE : "is billed"
    INVOICE ||--o{ PAYMENT_ATTEMPT : receives
    INVOICE ||--o{ LEDGER_ENTRY : "is recorded in"
    CUSTOMER ||--o{ LEDGER_ENTRY : has

    PLAN {
        int id PK
        string name
        string description
        string billing_cycle "monthly, quarterly, yearly"
        numeric price "greater than 0"
        string currency
        string status "active, inactive"
        datetime created_at
        datetime updated_at
    }
    CUSTOMER {
        int id PK
        string name
        string email UK
        string company_name
        string status "active, inactive"
        datetime created_at
    }
    SUBSCRIPTION {
        int id PK
        int customer_id FK
        int plan_id FK
        string status "active, cancelled"
        date start_date
        date current_period_start
        date current_period_end
        datetime cancelled_at
    }
    INVOICE {
        int id PK
        int subscription_id FK
        int customer_id FK
        numeric amount_due
        numeric amount_paid
        string currency
        string status "draft, issued, partially_paid, paid, overdue, void"
        date period_start
        date period_end
        date due_date
        datetime created_at
    }
    PAYMENT_ATTEMPT {
        int id PK
        int invoice_id FK
        numeric amount
        string currency
        string status "success, failed"
        string provider_reference
        string failure_reason
        datetime created_at
    }
    LEDGER_ENTRY {
        int id PK
        int customer_id FK
        int invoice_id FK
        string entry_type "invoice_created, payment_success, payment_failure"
        numeric amount
        string currency
        string reference_id
        string description
        datetime created_at
    }
```

## 2. Service responsibilities

| Service | Owns | Should not do |
|---|---|---|
| PlanService | Price, billing cycle and plan status changes | Create subscriptions |
| CustomerService | Creating customers, email uniqueness, customer profile | Read or change invoices |
| SubscriptionService | Create and cancel, active-plan check, duplicate check | Generate invoices |
| InvoiceService | Generating invoices, `amount_due`, invoice status after payment | Record payment attempts |
| PaymentService | Recording attempts, validating the amount, triggering the invoice and ledger updates | Set invoice status directly |
| LedgerService | Adding entries, fetching customer ledger history | Update or delete entries |

## 3. Repository responsibilities

Repositories only read and write data. They contain no business decisions.

| Repository | Reads/writes | Common methods |
|---|---|---|
| PlanRepository | Plan | `create`, `get_by_id`, `list`, `update` |
| CustomerRepository | Customer | `create`, `get_by_id`, `get_by_email`, `list` |
| SubscriptionRepository | Subscription | `create`, `get_by_id`, `get_active(customer_id, plan_id)`, `list`, `update` |
| InvoiceRepository | Invoice | `create`, `get_by_id`, `get_for_update`, `update` |
| PaymentAttemptRepository | PaymentAttempt | `create` |
| LedgerRepository | LedgerEntry | `add`, `list_by_customer` (no update or delete) |

## 4. Business rule ownership

| Rule | Where it lives |
|---|---|
| Plan price is greater than 0 | Plan schema + PlanService + database check constraint |
| Customer email is unique | CustomerService + CustomerRepository + database unique constraint |
| No subscription to an inactive plan | SubscriptionService |
| No two active subscriptions to the same plan | SubscriptionService + SubscriptionRepository + partial unique index |
| `amount_due` comes from the plan price at generation time | InvoiceService |
| Successful payment cannot exceed the unpaid amount | PaymentService |
| Full payment sets `paid`, partial sets `partially_paid` | InvoiceService, called by PaymentService |
| Failed payment does not increase `amount_paid` | PaymentService |
| Ledger is append-only and traceable by `reference_id` | LedgerService + LedgerRepository |

## 5. Design pattern: Repository

All database access goes through repository classes, which are injected into services.

- Services hold business rules without SQL mixed in (single responsibility).
- Services can be tested with a test database or fake repositories.
- A query change is made in one place.
- LedgerRepository has no update or delete method, so the application code has no route to change an entry.

## 6. Invoice generation flow

1. The route receives `subscription_id` and an optional billing period.
2. InvoiceService fetches the subscription through SubscriptionRepository.
3. It checks that the subscription exists and is active.
4. It fetches the plan and reads the current price.
5. It sets `amount_due` to that price and works out the billing period.
6. InvoiceRepository creates the invoice as `issued` with `amount_paid = 0`.
7. LedgerService adds an `invoice_created` entry.
8. Everything is committed together, and the route returns the invoice.

## 7. Payment recording flow

1. The route receives `invoice_id`, `amount`, `currency`, `status` and `provider_reference`.
2. PaymentService fetches the invoice and locks the row, so two payments cannot both use the same balance.
3. It checks that the invoice can be paid, the currency matches and the amount is above 0.
4. For a successful payment, it checks `amount <= amount_due - amount_paid`.
5. PaymentAttemptRepository saves the attempt.
6. On success, InvoiceService increases `amount_paid` and sets `partially_paid` or `paid`.
7. On failure, `failure_reason` is stored and the invoice is unchanged.
8. LedgerService adds `payment_success` or `payment_failure`.
9. Everything is committed together, and the route returns the attempt and the invoice status.

## 8. Assumptions

- Money uses `Numeric(12, 2)`, never float.
- `amount_due` is the full invoice total. Unpaid amount is `amount_due - amount_paid`.
- `reference_id` is `invoice:{id}` for invoices and `payment:{id}` for payments.
- A `payment_failure` entry records the attempted amount for audit and does not change any balance.
- An overpayment request is rejected with an error and is not saved as an attempt.
- Out of scope: real payment gateway, frontend, tax, proration, authentication.
