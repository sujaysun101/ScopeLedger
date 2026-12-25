-- Scope 3 category mapper (GHG Protocol, 15 categories: 1-8 upstream, 9-15 downstream)
CREATE TABLE IF NOT EXISTS scope3_categories (
  category INTEGER PRIMARY KEY CHECK (category BETWEEN 1 AND 15),
  name TEXT NOT NULL,
  stream TEXT NOT NULL CHECK (stream IN ('upstream','downstream'))
);
INSERT OR IGNORE INTO scope3_categories VALUES
 (1,'Purchased goods and services','upstream'),(2,'Capital goods','upstream'),
 (3,'Fuel- and energy-related activities','upstream'),(4,'Upstream transportation and distribution','upstream'),
 (5,'Waste generated in operations','upstream'),(6,'Business travel','upstream'),
 (7,'Employee commuting','upstream'),(8,'Upstream leased assets','upstream'),
 (9,'Downstream transportation and distribution','downstream'),(10,'Processing of sold products','downstream'),
 (11,'Use of sold products','downstream'),(12,'End-of-life treatment of sold products','downstream'),
 (13,'Downstream leased assets','downstream'),(14,'Franchises','downstream'),(15,'Investments','downstream');
CREATE TABLE IF NOT EXISTS spend_lines (
  id INTEGER PRIMARY KEY, description TEXT NOT NULL, amount REAL NOT NULL,
  hint TEXT, category INTEGER REFERENCES scope3_categories(category)
);
-- Keyword mapping view: first matching rule wins, unmatched lines stay NULL for review.
CREATE VIEW IF NOT EXISTS mapped_spend AS
SELECT s.id, s.description, s.amount,
  CASE
    WHEN lower(s.description) LIKE '%flight%' OR lower(s.description) LIKE '%hotel%' THEN 6
    WHEN lower(s.description) LIKE '%commut%' OR lower(s.description) LIKE '%transit pass%' THEN 7
    WHEN lower(s.description) LIKE '%waste%' OR lower(s.description) LIKE '%landfill%' THEN 5
    WHEN lower(s.description) LIKE '%freight%' OR lower(s.description) LIKE '%shipping in%' THEN 4
    WHEN lower(s.description) LIKE '%server%' OR lower(s.description) LIKE '%machinery%' THEN 2
    WHEN lower(s.description) LIKE '%franchise%' THEN 14
    WHEN lower(s.description) LIKE '%investment%' OR lower(s.description) LIKE '%loan book%' THEN 15
    WHEN s.category IS NOT NULL THEN s.category
    ELSE NULL END AS mapped_category
FROM spend_lines s;
CREATE VIEW IF NOT EXISTS scope3_coverage AS
SELECT c.stream, COUNT(*) AS lines, SUM(CASE WHEN m.mapped_category IS NULL THEN 1 ELSE 0 END) AS unmapped
FROM mapped_spend m LEFT JOIN scope3_categories c ON c.category=m.mapped_category
GROUP BY c.stream;
