DO $$
BEGIN
  EXECUTE format('CREATE ROLE app LOGIN PASSWORD %L', trim(pg_read_file('/run/secrets/app')));
END $$;
ALTER DATABASE lab OWNER TO app;
ALTER SCHEMA public OWNER TO app;
