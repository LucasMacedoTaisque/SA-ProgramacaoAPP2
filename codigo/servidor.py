
import os
import sqlite3
import hashlib
import hmac
import secrets

from pathlib import Path
from datetime import datetime

from flask import (
    Flask,
    jsonify,
    request,
    session,
    send_from_directory
)


# ==========================================
# CONFIGURAÇÕES DO PROJETO
# ==========================================

PASTA_PROJETO = Path(__file__).resolve().parent.parent
PASTA_INTERFACE = PASTA_PROJETO / "interface"
CAMINHO_BANCO = PASTA_PROJETO / "banco_de_dados" / "sistema.db"

app = Flask(
    __name__,
    static_folder=str(PASTA_INTERFACE),
    static_url_path=""
)

app.secret_key = os.environ.get(
    "NOVATECH_SECRET_KEY",
    "novatech_delivery_chave_local_2026"
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

STATUS = [
    "Em preparação",
    "A caminho",
    "Entregue"
]

ITERACOES_SENHA = 100000


# ==========================================
# CONEXÃO COM O BANCO DE DADOS
# ==========================================

def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def cliente_logado():
    return session.get("cliente_id")


def resposta_erro(mensagem, codigo=400):
    return jsonify({"erro": mensagem}), codigo


def gerar_hash_senha(senha):
    sal = secrets.token_hex(16)

    hash_senha = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        sal.encode("utf-8"),
        ITERACOES_SENHA
    ).hex()

    return f"{sal}:{hash_senha}"


def verificar_senha(senha, senha_armazenada):
    try:
        separador = ":" if ":" in senha_armazenada else "$"
        sal, hash_original = senha_armazenada.split(separador, 1)

        possibilidades = [sal.encode("utf-8")]

        try:
            possibilidades.append(bytes.fromhex(sal))
        except ValueError:
            pass

        for sal_bytes in possibilidades:
            hash_teste = hashlib.pbkdf2_hmac(
                "sha256",
                senha.encode("utf-8"),
                sal_bytes,
                ITERACOES_SENHA
            ).hex()

            if hmac.compare_digest(hash_teste, hash_original):
                return True

        return False

    except (ValueError, AttributeError):
        return False


def esta_aberto(abertura, fechamento):
    horario_atual = datetime.now().strftime("%H:%M")

    if not abertura or not fechamento:
        return False

    if abertura <= fechamento:
        return abertura <= horario_atual <= fechamento

    return horario_atual >= abertura or horario_atual <= fechamento


def verificar_login():
    return cliente_logado() is not None


# ==========================================
# DADOS INICIAIS
# ==========================================

def cadastrar_dados_iniciais():

    restaurantes = [
        {
            "nome": "Pizzaria Napoli",
            "descricao": "Pizzas artesanais e sabores especiais.",
            "abertura": "18:00",
            "fechamento": "23:00",
            "produtos": [
                ("Margherita", "Pizza tradicional de queijo e tomate.", 40.00),
                ("Calabresa", "Pizza de calabresa e cebola.", 42.00),
                ("Frango com Catupiry", "Pizza de frango com catupiry.", 48.00),
                ("Quatro Queijos", "Pizza com quatro tipos de queijo.", 50.00),
                ("Portuguesa", "Pizza portuguesa tradicional.", 46.00),
                ("Pizza de Chocolate", "Pizza doce de chocolate.", 45.00)
            ]
        },
        {
            "nome": "Burger Z",
            "descricao": "Hambúrgueres, lanches e acompanhamentos.",
            "abertura": "11:00",
            "fechamento": "22:00",
            "produtos": [
                ("X-Burger", "Hambúrguer com queijo.", 25.00),
                ("X-Bacon", "Hambúrguer com queijo e bacon.", 30.00),
                ("X-Salada", "Hambúrguer com salada.", 28.00),
                ("X-Tudo", "Hambúrguer completo.", 35.00),
                ("Batata Frita", "Porção de batatas fritas.", 15.00),
                ("Onion Rings", "Anéis de cebola empanados.", 18.00)
            ]
        },
        {
            "nome": "Padaria Central",
            "descricao": "Pães, salgados, cafés e bebidas.",
            "abertura": "06:00",
            "fechamento": "12:00",
            "produtos": [
                ("Pão Francês", "Pão francês fresquinho.", 1.50),
                ("Pão de Queijo", "Pão de queijo tradicional.", 5.00),
                ("Coxinha", "Coxinha de frango.", 8.00),
                ("Misto Quente", "Pão com queijo e presunto.", 12.00),
                ("Café", "Café quente.", 5.00),
                ("Suco Natural", "Suco natural.", 8.00)
            ]
        },
        {
            "nome": "Sushi House",
            "descricao": "Comida japonesa e combinados.",
            "abertura": "18:00",
            "fechamento": "23:00",
            "produtos": [
                ("Combo Sushi 10 peças", "Combinado com 10 peças.", 35.00),
                ("Combo Sushi 20 peças", "Combinado com 20 peças.", 60.00),
                ("Hot Roll", "Sushi empanado e frito.", 28.00),
                ("Temaki de Salmão", "Temaki de salmão.", 32.00),
                ("Yakisoba", "Macarrão oriental com legumes.", 38.00),
                ("Guioza", "Pastéis orientais.", 18.00)
            ]
        },
        {
            "nome": "Cantina Bella",
            "descricao": "Massas e pratos da culinária italiana.",
            "abertura": "11:00",
            "fechamento": "22:00",
            "produtos": [
                ("Macarrão à Bolonhesa", "Macarrão com molho bolonhesa.", 32.00),
                ("Lasanha de Queijo", "Lasanha de queijo.", 35.00),
                ("Lasanha à Bolonhesa", "Lasanha à bolonhesa.", 38.00),
                ("Nhoque ao Sugo", "Nhoque com molho ao sugo.", 34.00),
                ("Ravioli de Queijo", "Ravioli recheado com queijo.", 36.00),
                ("Frango à Parmegiana", "Frango empanado com queijo e molho.", 42.00)
            ]
        },
        {
            "nome": "Açaí Tropical",
            "descricao": "Açaí, sobremesas e bebidas geladas.",
            "abertura": "12:00",
            "fechamento": "23:00",
            "produtos": [
                ("Açaí 300ml", "Açaí tradicional de 300ml.", 15.00),
                ("Açaí 500ml", "Açaí tradicional de 500ml.", 22.00),
                ("Açaí 700ml", "Açaí tradicional de 700ml.", 29.00),
                ("Açaí com Morango", "Açaí acompanhado de morango.", 25.00),
                ("Açaí com Nutella", "Açaí com Nutella.", 28.00),
                ("Milk-shake Chocolate", "Milk-shake de chocolate.", 18.00)
            ]
        }
    ]

    with conectar_banco() as conexao:

        for restaurante in restaurantes:

            existente = conexao.execute(
                "SELECT id FROM restaurantes WHERE nome = ?",
                (restaurante["nome"],)
            ).fetchone()

            if existente:
                id_restaurante = existente["id"]
            else:
                cursor = conexao.execute(
                    """
                    INSERT INTO restaurantes
                    (nome, descricao, horario_abertura, horario_fechamento)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        restaurante["nome"],
                        restaurante["descricao"],
                        restaurante["abertura"],
                        restaurante["fechamento"]
                    )
                )

                id_restaurante = cursor.lastrowid

            for nome, descricao, preco in restaurante["produtos"]:

                produto_existente = conexao.execute(
                    """
                    SELECT id FROM produtos
                    WHERE restaurante_id = ? AND nome = ?
                    """,
                    (id_restaurante, nome)
                ).fetchone()

                if not produto_existente:
                    conexao.execute(
                        """
                        INSERT INTO produtos
                        (restaurante_id, nome, descricao, preco)
                        VALUES (?, ?, ?, ?)
                        """,
                        (id_restaurante, nome, descricao, preco)
                    )


# ==========================================
# PÁGINA INICIAL
# ==========================================

@app.route("/")
def inicio():
    return send_from_directory(PASTA_INTERFACE, "index.html")


# ==========================================
# SESSÃO DO CLIENTE
# ==========================================

@app.route("/api/sessao", methods=["GET"])
def verificar_sessao():

    id_cliente = cliente_logado()

    if not id_cliente:
        return jsonify({
            "logado": False,
            "cliente": None
        })

    with conectar_banco() as conexao:
        cliente = conexao.execute(
            """
            SELECT id, nome, telefone
            FROM clientes
            WHERE id = ?
            """,
            (id_cliente,)
        ).fetchone()

    if cliente is None:
        session.clear()

        return jsonify({
            "logado": False,
            "cliente": None
        })

    return jsonify({
        "logado": True,
        "cliente": dict(cliente)
    })


# ==========================================
# CADASTRO
# ==========================================

@app.route("/api/cadastro", methods=["POST"])
def cadastrar_cliente():

    dados = request.get_json(silent=True) or {}

    nome = dados.get("nome", "")
    telefone = dados.get("telefone", "")
    senha = dados.get("senha", "")

    if not all(isinstance(valor, str) for valor in [nome, telefone, senha]):
        return resposta_erro("Dados inválidos.")

    nome = nome.strip()
    telefone = telefone.strip()
    senha = senha.strip()

    if not nome or not telefone or not senha:
        return resposta_erro("Preencha todos os campos.")

    if len(nome) < 2:
        return resposta_erro("Informe um nome válido.")

    if len(telefone) < 8:
        return resposta_erro("Informe um telefone válido.")

    if len(senha) < 4:
        return resposta_erro("A senha deve ter pelo menos 4 caracteres.")

    senha_hash = gerar_hash_senha(senha)

    try:
        with conectar_banco() as conexao:
            cursor = conexao.execute(
                """
                INSERT INTO clientes (nome, telefone, senha_hash)
                VALUES (?, ?, ?)
                """,
                (nome, telefone, senha_hash)
            )

            id_cliente = cursor.lastrowid

        session["cliente_id"] = id_cliente

        return jsonify({
            "mensagem": "Cadastro realizado com sucesso!",
            "cliente": {
                "id": id_cliente,
                "nome": nome,
                "telefone": telefone
            }
        }), 201

    except sqlite3.IntegrityError:
        return resposta_erro("Este telefone já está cadastrado.", 409)


# ==========================================
# LOGIN
# ==========================================

@app.route("/api/login", methods=["POST"])
def login():

    dados = request.get_json(silent=True) or {}

    telefone = dados.get("telefone", "")
    senha = dados.get("senha", "")

    if not isinstance(telefone, str) or not isinstance(senha, str):
        return resposta_erro("Dados inválidos.")

    telefone = telefone.strip()

    if not telefone or not senha:
        return resposta_erro("Informe telefone e senha.")

    with conectar_banco() as conexao:
        cliente = conexao.execute(
            """
            SELECT id, nome, telefone, senha_hash
            FROM clientes
            WHERE telefone = ?
            """,
            (telefone,)
        ).fetchone()

    if cliente is None or not verificar_senha(senha, cliente["senha_hash"]):
        return resposta_erro("Telefone ou senha incorretos.", 401)

    session["cliente_id"] = cliente["id"]

    return jsonify({
        "mensagem": "Login realizado com sucesso!",
        "cliente": {
            "id": cliente["id"],
            "nome": cliente["nome"],
            "telefone": cliente["telefone"]
        }
    })


# ==========================================
# LOGOUT
# ==========================================

@app.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "mensagem": "Logout realizado com sucesso!"
    })


# ==========================================
# LISTAR RESTAURANTES
# ==========================================

@app.route("/api/restaurantes", methods=["GET"])
def listar_restaurantes():

    with conectar_banco() as conexao:
        restaurantes = conexao.execute(
            """
            SELECT id, nome, descricao,
                   horario_abertura, horario_fechamento
            FROM restaurantes
            ORDER BY nome
            """
        ).fetchall()

    resultado = []

    for restaurante in restaurantes:
        item = dict(restaurante)

        item["aberto"] = esta_aberto(
            item["horario_abertura"],
            item["horario_fechamento"]
        )

        resultado.append(item)

    return jsonify(resultado)


# ==========================================
# LISTAR PRODUTOS DE UM RESTAURANTE
# ==========================================

@app.route("/api/restaurantes/<int:id_restaurante>/produtos", methods=["GET"])
def listar_produtos(id_restaurante):

    with conectar_banco() as conexao:

        restaurante = conexao.execute(
            "SELECT id FROM restaurantes WHERE id = ?",
            (id_restaurante,)
        ).fetchone()

        if restaurante is None:
            return resposta_erro("Restaurante não encontrado.", 404)

        produtos = conexao.execute(
            """
            SELECT id, restaurante_id, nome, descricao, preco
            FROM produtos
            WHERE restaurante_id = ?
            ORDER BY nome
            """,
            (id_restaurante,)
        ).fetchall()

    return jsonify([dict(produto) for produto in produtos])


# ==========================================
# ENDEREÇOS - LISTAR
# ==========================================

@app.route("/api/enderecos", methods=["GET"])
def listar_enderecos():

    id_cliente = cliente_logado()

    if not id_cliente:
        return resposta_erro("Faça login para continuar.", 401)

    with conectar_banco() as conexao:
        enderecos = conexao.execute(
            """
            SELECT id, cliente_id, rua, numero, bairro
            FROM enderecos
            WHERE cliente_id = ?
            ORDER BY id DESC
            """,
            (id_cliente,)
        ).fetchall()

    return jsonify([dict(endereco) for endereco in enderecos])


# ==========================================
# ENDEREÇOS - CADASTRAR
# ==========================================

@app.route("/api/enderecos", methods=["POST"])
def cadastrar_endereco():

    id_cliente = cliente_logado()

    if not id_cliente:
        return resposta_erro("Faça login para continuar.", 401)

    dados = request.get_json(silent=True) or {}

    rua = dados.get("rua", "")
    numero = dados.get("numero", "")
    bairro = dados.get("bairro", "")

    if not all(isinstance(valor, str) for valor in [rua, numero, bairro]):
        return resposta_erro("Endereço inválido.")

    rua = rua.strip()
    numero = numero.strip()
    bairro = bairro.strip()

    if not rua or not numero or not bairro:
        return resposta_erro("Preencha todos os campos do endereço.")

    if not numero.isdigit():
        return resposta_erro("O número deve conter apenas algarismos.")

    with conectar_banco() as conexao:
        cursor = conexao.execute(
            """
            INSERT INTO enderecos (cliente_id, rua, numero, bairro)
            VALUES (?, ?, ?, ?)
            """,
            (id_cliente, rua, numero, bairro)
        )

        id_endereco = cursor.lastrowid

    return jsonify({
        "mensagem": "Endereço cadastrado com sucesso!",
        "id": id_endereco,
        "rua": rua,
        "numero": numero,
        "bairro": bairro
    }), 201


# ==========================================
# ENDEREÇOS - EDITAR
# ==========================================

@app.route("/api/enderecos/<int:id_endereco>", methods=["PUT"])
def editar_endereco(id_endereco):

    id_cliente = cliente_logado()

    if not id_cliente:
        return resposta_erro("Faça login para continuar.", 401)

    dados = request.get_json(silent=True) or {}

    rua = dados.get("rua", "")
    numero = dados.get("numero", "")
    bairro = dados.get("bairro", "")

    if not all(isinstance(valor, str) for valor in [rua, numero, bairro]):
        return resposta_erro("Endereço inválido.")

    rua = rua.strip()
    numero = numero.strip()
    bairro = bairro.strip()

    if not rua or not numero or not bairro:
        return resposta_erro("Preencha todos os campos do endereço.")

    if not numero.isdigit():
        return resposta_erro("O número deve conter apenas algarismos.")

    with conectar_banco() as conexao:

        endereco = conexao.execute(
            """
            SELECT id FROM enderecos
            WHERE id = ? AND cliente_id = ?
            """,
            (id_endereco, id_cliente)
        ).fetchone()

        if endereco is None:
            return resposta_erro("Endereço não encontrado.", 404)

        conexao.execute(
            """
            UPDATE enderecos
            SET rua = ?, numero = ?, bairro = ?
            WHERE id = ? AND cliente_id = ?
            """,
            (rua, numero, bairro, id_endereco, id_cliente)
        )

    return jsonify({
        "mensagem": "Endereço atualizado com sucesso!"
    })


# ==========================================
# FUNÇÃO AUXILIAR - CONSULTAR PEDIDOS
# ==========================================

def consultar_pedidos(id_cliente=None):

    consulta = """
        SELECT
            p.id,
            p.cliente_id,
            p.restaurante_id,
            p.data_pedido,
            p.status,
            r.nome AS restaurante,
            e.rua,
            e.numero,
            e.bairro,
            pr.nome AS produto,
            ip.produto_id,
            ip.quantidade,
            ip.preco_unitario,
            (ip.quantidade * ip.preco_unitario) AS total
        FROM pedidos p
        JOIN restaurantes r ON r.id = p.restaurante_id
        JOIN enderecos e ON e.id = p.endereco_id
        JOIN itens_pedido ip ON ip.pedido_id = p.id
        JOIN produtos pr ON pr.id = ip.produto_id
    """

    parametros = ()

    if id_cliente is not None:
        consulta += " WHERE p.cliente_id = ?"
        parametros = (id_cliente,)

    consulta += " ORDER BY p.id DESC"

    with conectar_banco() as conexao:
        pedidos = conexao.execute(
            consulta,
            parametros
        ).fetchall()

    return [dict(pedido) for pedido in pedidos]


# ==========================================
# LISTAR PEDIDOS DO CLIENTE
# ==========================================

@app.route("/api/pedidos", methods=["GET"])
def listar_pedidos():

    id_cliente = cliente_logado()

    if not id_cliente:
        return resposta_erro("Faça login para continuar.", 401)

    return jsonify(consultar_pedidos(id_cliente))


# ==========================================
# CRIAR PEDIDO COM VÁRIOS PRODUTOS
# ==========================================

@app.route("/api/pedidos", methods=["POST"])
def criar_pedido():

    id_cliente = cliente_logado()

    if not id_cliente:
        return resposta_erro("Faça login para continuar.", 401)

    dados = request.get_json(silent=True) or {}

    try:
        id_restaurante = int(dados.get("restaurante_id"))
    except (TypeError, ValueError):
        return resposta_erro("Restaurante inválido.")

    itens_recebidos = dados.get("itens")

    if itens_recebidos is None and dados.get("produto_id"):
        itens_recebidos = [{
            "produto_id": dados.get("produto_id"),
            "quantidade": 1
        }]

    if not isinstance(itens_recebidos, list) or not itens_recebidos:
        return resposta_erro("Adicione produtos ao carrinho.")

    rua = dados.get("rua", "")
    numero = dados.get("numero", "")
    bairro = dados.get("bairro", "")

    if not all(isinstance(valor, str) for valor in [rua, numero, bairro]):
        return resposta_erro("Endereço inválido.")

    rua = rua.strip()
    numero = numero.strip()
    bairro = bairro.strip()

    if not rua or not numero or not bairro:
        return resposta_erro("Preencha o endereço de entrega.")

    if not numero.isdigit():
        return resposta_erro("O número deve conter apenas algarismos.")

    quantidades = {}

    try:
        for item in itens_recebidos:

            if not isinstance(item, dict):
                return resposta_erro("Produto inválido no carrinho.")

            produto_id = int(item["produto_id"])
            quantidade = int(item["quantidade"])

            if quantidade < 1 or quantidade > 99:
                return resposta_erro("Quantidade inválida.")

            quantidades[produto_id] = (
                quantidades.get(produto_id, 0) + quantidade
            )

            if quantidades[produto_id] > 99:
                return resposta_erro("Quantidade máxima por produto: 99.")

    except (KeyError, TypeError, ValueError):
        return resposta_erro("Os produtos do carrinho são inválidos.")

    if not quantidades:
        return resposta_erro("O carrinho está vazio.")

    try:
        with conectar_banco() as conexao:

            restaurante = conexao.execute(
                """
                SELECT id, horario_abertura, horario_fechamento
                FROM restaurantes
                WHERE id = ?
                """,
                (id_restaurante,)
            ).fetchone()

            if restaurante is None:
                return resposta_erro("Restaurante não encontrado.", 404)

            if not esta_aberto(
                restaurante["horario_abertura"],
                restaurante["horario_fechamento"]
            ):
                return resposta_erro("Este restaurante está fechado.")

            produtos_pedido = []
            total = 0

            for produto_id, quantidade in quantidades.items():

                produto = conexao.execute(
                    """
                    SELECT id, nome, preco
                    FROM produtos
                    WHERE id = ? AND restaurante_id = ?
                    """,
                    (produto_id, id_restaurante)
                ).fetchone()

                if produto is None:
                    return resposta_erro(
                        "Um dos produtos não pertence a este restaurante."
                    )

                subtotal = produto["preco"] * quantidade
                total += subtotal

                produtos_pedido.append({
                    "id": produto["id"],
                    "nome": produto["nome"],
                    "preco": produto["preco"],
                    "quantidade": quantidade,
                    "subtotal": subtotal
                })

            cursor_endereco = conexao.execute(
                """
                INSERT INTO enderecos
                (cliente_id, rua, numero, bairro)
                VALUES (?, ?, ?, ?)
                """,
                (id_cliente, rua, numero, bairro)
            )

            id_endereco = cursor_endereco.lastrowid

            cursor_pedido = conexao.execute(
                """
                INSERT INTO pedidos
                (cliente_id, restaurante_id, endereco_id)
                VALUES (?, ?, ?)
                """,
                (id_cliente, id_restaurante, id_endereco)
            )

            id_pedido = cursor_pedido.lastrowid

            for produto in produtos_pedido:
                conexao.execute(
                    """
                    INSERT INTO itens_pedido
                    (pedido_id, produto_id, quantidade, preco_unitario)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        id_pedido,
                        produto["id"],
                        produto["quantidade"],
                        produto["preco"]
                    )
                )

        return jsonify({
            "mensagem": "Pedido realizado com sucesso!",
            "pedido_id": id_pedido,
            "status": STATUS[0],
            "total": round(total, 2),
            "itens": produtos_pedido
        }), 201

    except sqlite3.IntegrityError:
        return resposta_erro(
            "Não foi possível registrar o pedido."
        )


# ==========================================
# CANCELAR PEDIDO
# ==========================================

@app.route("/api/pedidos/<int:id_pedido>/cancelar", methods=["POST"])
def cancelar_pedido(id_pedido):

    id_cliente = cliente_logado()

    if not id_cliente:
        return resposta_erro("Faça login para continuar.", 401)

    with conectar_banco() as conexao:

        pedido = conexao.execute(
            """
            SELECT id, status
            FROM pedidos
            WHERE id = ? AND cliente_id = ?
            """,
            (id_pedido, id_cliente)
        ).fetchone()

        if pedido is None:
            return resposta_erro("Pedido não encontrado.", 404)

        if pedido["status"] != "Em preparação":
            return resposta_erro(
                "Este pedido não pode mais ser cancelado."
            )

        conexao.execute(
            "DELETE FROM itens_pedido WHERE pedido_id = ?",
            (id_pedido,)
        )

        conexao.execute(
            "DELETE FROM pedidos WHERE id = ? AND cliente_id = ?",
            (id_pedido, id_cliente)
        )

    return jsonify({
        "mensagem": "Pedido cancelado com sucesso!"
    })


# ==========================================
# ADMINISTRAÇÃO - LISTAR TODOS OS PEDIDOS
# ==========================================

@app.route("/api/admin/pedidos", methods=["GET"])
def listar_pedidos_admin():

    if not verificar_login():
        return resposta_erro("Faça login para continuar.", 401)

    return jsonify(consultar_pedidos())


# ==========================================
# ADMINISTRAÇÃO - ATUALIZAR STATUS
# ==========================================

@app.route("/api/admin/pedidos/<int:id_pedido>/status", methods=["PATCH"])
def atualizar_status_pedido(id_pedido):

    if not verificar_login():
        return resposta_erro("Faça login para continuar.", 401)

    dados = request.get_json(silent=True) or {}
    novo_status = dados.get("status")

    if novo_status not in STATUS:
        return resposta_erro("Status inválido.")

    with conectar_banco() as conexao:

        pedido = conexao.execute(
            "SELECT id FROM pedidos WHERE id = ?",
            (id_pedido,)
        ).fetchone()

        if pedido is None:
            return resposta_erro("Pedido não encontrado.", 404)

        conexao.execute(
            """
            UPDATE pedidos
            SET status = ?
            WHERE id = ?
            """,
            (novo_status, id_pedido)
        )

    return jsonify({
        "mensagem": "Status atualizado com sucesso!",
        "status": novo_status
    })


# ==========================================
# INICIAR SERVIDOR
# ==========================================

if __name__ == "__main__":

    if not CAMINHO_BANCO.exists():
        print("ERRO: Banco de dados não encontrado.")
        print(f"Caminho esperado: {CAMINHO_BANCO}")
    else:
        cadastrar_dados_iniciais()

        print("NovaTech Delivery iniciado!")
        app.run(debug=True)
