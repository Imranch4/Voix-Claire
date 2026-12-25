-- Le compte de l'agent : il lit deux zones, et rien d'autre.
-- Le mot de passe est posé par src/construire_base.py.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'agent_lecture') THEN
        CREATE ROLE agent_lecture LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
    END IF;
END $$;

REVOKE ALL ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON SCHEMA brut, enquete FROM agent_lecture;
REVOKE TEMPORARY ON DATABASE :"base" FROM PUBLIC;

GRANT USAGE ON SCHEMA public TO agent_lecture;          -- pour les opérateurs de pgvector
GRANT USAGE ON SCHEMA propre, analyses TO agent_lecture;
GRANT SELECT ON ALL TABLES IN SCHEMA propre, analyses TO agent_lecture;
ALTER DEFAULT PRIVILEGES IN SCHEMA propre, analyses GRANT SELECT ON TABLES TO agent_lecture;

-- Garde-fous en plus des droits.
ALTER ROLE agent_lecture SET default_transaction_read_only = on;
ALTER ROLE agent_lecture SET statement_timeout = '10s';
ALTER ROLE agent_lecture CONNECTION LIMIT 5;
