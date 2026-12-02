
-- =========================================
-- NOVATECH DELIVERY
-- CRUD DA TABELA CLIENTES
-- Banco de dados: SQLite
-- =========================================


-- =========================================
-- 1. CREATE - CADASTRAR CLIENTE
-- =========================================

INSERT INTO clientes (nome, telefone, senha_hash)
VALUES (:nome, :telefone, :senha_hash);


-- =========================================
-- 2. READ - CONSULTAR TODOS OS CLIENTES
-- =========================================

SELECT
    id,
    nome,
    telefone
FROM clientes;


-- =========================================
-- 3. READ - CONSULTAR CLIENTE POR ID
-- =========================================

SELECT
    id,
    nome,
    telefone
FROM clientes
WHERE id = :id;


-- =========================================
-- 4. UPDATE - EDITAR CLIENTE
-- =========================================

UPDATE clientes
SET
    nome = :nome,
    telefone = :telefone,
    senha_hash = :senha_hash
WHERE id = :id;


-- =========================================
-- 5. DELETE - EXCLUIR CLIENTE
-- =========================================

DELETE FROM clientes
WHERE id = :id;
