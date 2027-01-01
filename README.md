# Boreal *(formerly `ScopeLedger`)*

ESG Scope 1, 2, and 3 emissions ledger with SHA-256 export-gate manifest verification and period comparisons.

## Architecture (V2)

| Layer | Technology | Location |
|---|---|---|
| **Checksum Verifier** | Java 17 (canonicalized SHA-256 manifest verification) | `services/checksum/` |
| **Database** | Standalone PostgreSQL 17 | `db/schema.sql` |
| **ESG Utilities** | Python 3.13 (`export_gate`, `intensity`, `ledger`, `materiality`, `period_compare`) & SQL | `tools/` |
| **Backend & Web UI** | Backend service + Next.js frontend | `backend/`, `app/` |
| **Infra & Monitoring** | Terraform, Prometheus config, k6 smoke test | `infra/`, `monitoring/`, `loadtest/` |

## Verification

```bash
javac services/checksum/src/ScopeChecksum.java services/checksum/src/ScopeChecksumTest.java && java -cp services/checksum/src ScopeChecksumTest
```
