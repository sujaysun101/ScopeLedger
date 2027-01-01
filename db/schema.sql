-- Boreal standalone PostgreSQL 17 schema for Scope 1/2/3 ESG ledger
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS emission_entries (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id UUID NOT NULL,
  scope TEXT NOT NULL CHECK (scope IN ('scope_1', 'scope_2', 'scope_3')),
  reporting_period TEXT NOT NULL,
  category TEXT NOT NULL,
  t_co2e NUMERIC(14, 4) NOT NULL CHECK (t_co2e >= 0),
  source_ref TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS export_manifests (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  org_id UUID NOT NULL,
  reporting_period TEXT NOT NULL,
  sha256_checksum CHAR(64) NOT NULL,
  entry_count INTEGER NOT NULL CHECK (entry_count >= 0),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_emission_entries_org_period ON emission_entries (org_id, reporting_period, scope);
