-- Run this in your Supabase SQL editor at:
-- https://supabase.com/dashboard/project/<project>/sql/new

CREATE TABLE IF NOT EXISTS hype_data (
  id          BIGSERIAL PRIMARY KEY,
  created_at  TIMESTAMPTZ DEFAULT NOW() NOT NULL,
  cashtag     TEXT        NOT NULL,
  impact_score FLOAT,
  price       FLOAT,
  volume_24h  FLOAT
);

-- Enable Realtime so the Next.js client receives INSERT events live
ALTER PUBLICATION supabase_realtime ADD TABLE hype_data;

-- Row Level Security
ALTER TABLE hype_data ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow anon select"
  ON hype_data FOR SELECT USING (true);

CREATE POLICY "Allow service insert"
  ON hype_data FOR INSERT WITH CHECK (true);

-- Optional: auto-prune rows older than 24h to keep the table lean
-- CREATE OR REPLACE FUNCTION prune_hype_data() RETURNS void LANGUAGE sql AS $$
--   DELETE FROM hype_data WHERE created_at < NOW() - INTERVAL '24 hours';
-- $$;
