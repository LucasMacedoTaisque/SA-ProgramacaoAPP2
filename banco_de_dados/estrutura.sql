
-- =========================================
-- BANCO DE DADOS: NOVATECH DELIVERY
-- =========================================

PRAGMA foreign_keys = ON;

-- =========================================
-- 1. TABELA DE CLIENTES
-- =========================================

CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    telefone TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL
);

-- =========================================
-- 2. TABELA DE ENDERECOS
-- =========================================

CREATE TABLE IF NOT EXISTS enderecos (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    rua TEXT NOT NULL,
    numero TEXT NOT NULL,
    bairro TEXT NOT NULL,

    FOREIGN KEY (cliente_id)
        REFERENCES clientes(id)
        ON DELETE CASCADE
);

-- =========================================
-- 3. TABELA DE RESTAURANTES
-- =========================================

CREATE TABLE IF NOT EXISTS restaurantes (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    descricao TEXT,
    horario_abertura TEXT NOT NULL,
    horario_fechamento TEXT NOT NULL
);

-- =========================================
-- 4. TABELA DE PRODUTOS
-- =========================================

CREATE TABLE IF NOT EXISTS produtos (
    id INTEGER PRIMARY KEY,
    restaurante_id INTEGER NOT NULL,
    nome TEXT NOT NULL,
    descricao TEXT,
    preco REAL NOT NULL CHECK (preco >= 0),

    FOREIGN KEY (restaurante_id)
        REFERENCES restaurantes(id)
        ON DELETE CASCADE
);

-- =========================================
-- 5. TABELA DE PEDIDOS
-- =========================================

CREATE TABLE IF NOT EXISTS pedidos (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL,
    restaurante_id INTEGER NOT NULL,
    endereco_id INTEGER NOT NULL,
    data_pedido TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL DEFAULT 'Em preparação',

    CHECK (
        status IN (
            'Em preparação',
            'A caminho',
            'Entregue'
        )
    ),

    FOREIGN KEY (cliente_id)
        REFERENCES clientes(id)
        ON DELETE RESTRICT,

    FOREIGN KEY (restaurante_id)
        REFERENCES restaurantes(id)
        ON DELETE RESTRICT,

    FOREIGN KEY (endereco_id)
        REFERENCES enderecos(id)
        ON DELETE RESTRICT
);

-- =========================================
-- 6. TABELA DE ITENS DO PEDIDO
-- =========================================

CREATE TABLE IF NOT EXISTS itens_pedido (
    id INTEGER PRIMARY KEY,
    pedido_id INTEGER NOT NULL,
    produto_id INTEGER NOT NULL,
    quantidade INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario REAL NOT NULL CHECK (preco_unitario >= 0),

    FOREIGN KEY (pedido_id)
        REFERENCES pedidos(id)
        ON DELETE CASCADE,

    FOREIGN KEY (produto_id)
        REFERENCES produtos(id)
        ON DELETE RESTRICT
);
