CREATE TABLE cliente(id INTEGER PRIMARY KEY, nome TEXT NOT NULL);
INSERT INTO cliente VALUES (1,'Lua Azul'),(2,'Sol Verde');
SELECT count(*) FROM cliente WHERE nome LIKE '%a%';
