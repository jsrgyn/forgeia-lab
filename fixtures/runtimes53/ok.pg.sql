CREATE TABLE cliente(id integer PRIMARY KEY, nome text NOT NULL);
INSERT INTO cliente VALUES (1,'Lua Azul'),(2,'Sol Verde');
SELECT count(*) AS total FROM cliente WHERE nome ILIKE '%a%';
