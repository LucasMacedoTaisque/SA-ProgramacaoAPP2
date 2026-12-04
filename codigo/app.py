
import sqlite3
import hashlib
import secrets
import hmac
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime


# =====================================================
# CAMINHOS E BANCO DE DADOS
# =====================================================

PASTA_PROJETO = Path(__file__).resolve().parent.parent
CAMINHO_BANCO = PASTA_PROJETO / "banco_de_dados" / "sistema.db"
CAMINHO_SQL = PASTA_PROJETO / "banco_de_dados" / "estrutura.sql"

STATUS = ["Em preparação", "A caminho", "Entregue"]


def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


@contextmanager
def banco():
    conexao = conectar_banco()

    try:
        yield conexao
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def inicializar_banco():
    with open(CAMINHO_SQL, "r", encoding="utf-8") as arquivo:
        comandos = arquivo.read()

    conexao = conectar_banco()

    try:
        conexao.executescript(comandos)
    finally:
        conexao.close()

    cadastrar_dados_iniciais()
    print("Banco de dados conectado e tabelas verificadas!")


def cadastrar_dados_iniciais():
    restaurantes_iniciais = [
        ("Pizzaria Napoli", "Pizzas", "18:00", "23:00"),
        ("Burger Z", "Hambúrgueres", "11:00", "22:00"),
        ("Padaria Central", "Padaria", "06:00", "12:00")
    ]

    produtos_iniciais = {
        "Pizzaria Napoli": [
            ("Margherita", "Pizza tradicional", 40.00),
            ("Calabresa", "Pizza de calabresa", 42.00)
        ],
        "Burger Z": [
            ("X-Burger", "Hambúrguer tradicional", 25.00),
            ("X-Bacon", "Hambúrguer com bacon", 30.00)
        ],
        "Padaria Central": [
            ("Pão Francês", "Pão francês", 1.50),
            ("Café", "Café tradicional", 5.00)
        ]
    }

    with banco() as conexao:
        quantidade = conexao.execute(
            "SELECT COUNT(*) FROM restaurantes"
        ).fetchone()[0]

        if quantidade == 0:
            for restaurante in restaurantes_iniciais:
                conexao.execute(
                    """
                    INSERT INTO restaurantes
                    (nome, descricao, horario_abertura, horario_fechamento)
                    VALUES (?, ?, ?, ?)
                    """,
                    restaurante
                )

            for nome, produtos in produtos_iniciais.items():
                id_restaurante = conexao.execute(
                    "SELECT id FROM restaurantes WHERE nome = ?",
                    (nome,)
                ).fetchone()[0]

                for produto in produtos:
                    conexao.execute(
                        """
                        INSERT INTO produtos
                        (restaurante_id, nome, descricao, preco)
                        VALUES (?, ?, ?, ?)
                        """,
                        (id_restaurante, *produto)
                    )


# =====================================================
# FUNÇÕES AUXILIARES
# =====================================================

def pedir(texto):
    while True:
        resposta = input(texto).strip()

        if resposta:
            return resposta

        print("Este campo não pode ficar vazio.")


def pedir_id(texto):
    valor = input(texto).strip()

    if not valor.isdigit() or int(valor) <= 0:
        print("ID inválido.")
        return None

    return int(valor)


def pedir_preco(texto):
    while True:
        valor = input(texto).strip().replace(",", ".")

        try:
            preco = float(valor)

            if preco >= 0:
                return preco

        except ValueError:
            pass

        print("Informe um preço válido e não negativo.")


def validar_horario(horario):
    try:
        datetime.strptime(horario, "%H:%M")
        return True
    except ValueError:
        return False


def pedir_horario(texto):
    while True:
        horario = input(texto).strip()

        if validar_horario(horario):
            return horario

        print("Use o formato HH:MM, por exemplo 18:30.")


def gerar_hash_senha(senha):
    salt = secrets.token_hex(16)

    hash_senha = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    return f"{salt}${hash_senha}"


def verificar_senha(senha, senha_hash):
    try:
        salt, hash_original = senha_hash.split("$")

        hash_teste = hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        ).hex()

        return hmac.compare_digest(hash_original, hash_teste)

    except ValueError:
        return False


def confirmar(texto):
    return input(texto + " (s/n): ").strip().lower() == "s"


def mostrar_resultados(resultados):
    if not resultados:
        print("Nenhum registro encontrado.")
        return

    for resultado in resultados:
        print(" | ".join(str(valor) for valor in resultado))


# =====================================================
# CRUD DE CLIENTES
# =====================================================

def cadastrar_cliente():
    print("\n=== Cadastrar Cliente ===")

    nome = pedir("Nome: ")
    telefone = pedir("Telefone: ")
    senha = pedir("Senha: ")

    if not nome.replace(" ", "").isalpha():
        print("O nome deve conter apenas letras.")
        return

    if not telefone.isdigit() or len(telefone) < 10:
        print("Telefone inválido.")
        return

    if len(senha) < 6:
        print("A senha precisa ter pelo menos 6 caracteres.")
        return

    try:
        with banco() as conexao:
            conexao.execute(
                """
                INSERT INTO clientes (nome, telefone, senha_hash)
                VALUES (?, ?, ?)
                """,
                (nome, telefone, gerar_hash_senha(senha))
            )

        print("Cliente cadastrado!")

    except sqlite3.IntegrityError:
        print("Telefone já cadastrado.")


def consultar_clientes():
    print("\n=== Clientes ===")

    with banco() as conexao:
        resultados = conexao.execute(
            """
            SELECT id, nome, telefone
            FROM clientes
            ORDER BY id
            """
        ).fetchall()

    mostrar_resultados(resultados)


def editar_cliente():
    consultar_clientes()
    id_cliente = pedir_id("\nID do cliente: ")

    if id_cliente is None:
        return

    with banco() as conexao:
        cliente = conexao.execute(
            "SELECT id, nome, telefone FROM clientes WHERE id = ?",
            (id_cliente,)
        ).fetchone()

    if cliente is None:
        print("Cliente não encontrado.")
        return

    nome = pedir("Novo nome: ")
    telefone = pedir("Novo telefone: ")

    if not nome.replace(" ", "").isalpha():
        print("Nome inválido.")
        return

    if not telefone.isdigit() or len(telefone) < 10:
        print("Telefone inválido.")
        return

    alterar = confirmar("Deseja alterar a senha?")

    try:
        with banco() as conexao:
            if alterar:
                senha = pedir("Nova senha: ")

                if len(senha) < 6:
                    print("Senha muito curta.")
                    return

                conexao.execute(
                    """
                    UPDATE clientes
                    SET nome = ?, telefone = ?, senha_hash = ?
                    WHERE id = ?
                    """,
                    (nome, telefone, gerar_hash_senha(senha), id_cliente)
                )
            else:
                conexao.execute(
                    """
                    UPDATE clientes
                    SET nome = ?, telefone = ?
                    WHERE id = ?
                    """,
                    (nome, telefone, id_cliente)
                )

        print("Cliente atualizado!")

    except sqlite3.IntegrityError:
        print("Esse telefone já está cadastrado.")


def excluir_cliente():
    consultar_clientes()
    id_cliente = pedir_id("\nID do cliente: ")

    if id_cliente is None:
        return

    if not confirmar("Confirma a exclusão?"):
        return

    try:
        with banco() as conexao:
            cursor = conexao.execute(
                "DELETE FROM clientes WHERE id = ?",
                (id_cliente,)
            )

        print(
            "Cliente excluído!"
            if cursor.rowcount
            else "Cliente não encontrado."
        )

    except sqlite3.IntegrityError:
        print("Cliente possui pedidos relacionados e não pode ser excluído.")


def menu_clientes():
    while True:
        print("\n=== CRUD DE CLIENTES ===")
        print("1 - Cadastrar")
        print("2 - Consultar")
        print("3 - Editar")
        print("4 - Excluir")
        print("0 - Voltar")

        opcao = input("Escolha: ")

        if opcao == "1":
            cadastrar_cliente()
        elif opcao == "2":
            consultar_clientes()
        elif opcao == "3":
            editar_cliente()
        elif opcao == "4":
            excluir_cliente()
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


# =====================================================
# LOGIN
# =====================================================

def entrar_conta():
    print("\n=== Entrar na Conta ===")

    telefone = pedir("Telefone: ")
    senha = pedir("Senha: ")

    with banco() as conexao:
        cliente = conexao.execute(
            """
            SELECT id, nome, senha_hash
            FROM clientes
            WHERE telefone = ?
            """,
            (telefone,)
        ).fetchone()

    if cliente is None or not verificar_senha(senha, cliente[2]):
        print("Telefone ou senha incorretos.")
        return None

    print(f"Bem-vindo, {cliente[1]}!")
    return cliente[0], cliente[1]


# =====================================================
# CRUD DE ENDEREÇOS
# =====================================================

def cadastrar_endereco(id_cliente):
    print("\n=== Cadastrar Endereço ===")

    rua = pedir("Rua: ")
    numero = pedir("Número: ")
    bairro = pedir("Bairro: ")

    with banco() as conexao:
        conexao.execute(
            """
            INSERT INTO enderecos (cliente_id, rua, numero, bairro)
            VALUES (?, ?, ?, ?)
            """,
            (id_cliente, rua, numero, bairro)
        )

    print("Endereço cadastrado!")


def consultar_enderecos(id_cliente=None):
    print("\n=== Endereços ===")

    with banco() as conexao:
        if id_cliente is None:
            resultados = conexao.execute(
                """
                SELECT e.id, c.nome, e.rua, e.numero, e.bairro
                FROM enderecos e
                JOIN clientes c ON c.id = e.cliente_id
                ORDER BY e.id
                """
            ).fetchall()
        else:
            resultados = conexao.execute(
                """
                SELECT id, rua, numero, bairro
                FROM enderecos
                WHERE cliente_id = ?
                ORDER BY id
                """,
                (id_cliente,)
            ).fetchall()

    mostrar_resultados(resultados)
    return resultados


def editar_endereco(id_cliente=None):
    if id_cliente is None:
        consultar_enderecos()
    else:
        consultar_enderecos(id_cliente)

    id_endereco = pedir_id("\nID do endereço: ")

    if id_endereco is None:
        return

    rua = pedir("Nova rua: ")
    numero = pedir("Novo número: ")
    bairro = pedir("Novo bairro: ")

    with banco() as conexao:
        if id_cliente is None:
            cursor = conexao.execute(
                """
                UPDATE enderecos
                SET rua = ?, numero = ?, bairro = ?
                WHERE id = ?
                """,
                (rua, numero, bairro, id_endereco)
            )
        else:
            cursor = conexao.execute(
                """
                UPDATE enderecos
                SET rua = ?, numero = ?, bairro = ?
                WHERE id = ? AND cliente_id = ?
                """,
                (rua, numero, bairro, id_endereco, id_cliente)
            )

    print("Endereço atualizado!" if cursor.rowcount else "Endereço não encontrado.")


def excluir_endereco(id_cliente=None):
    if id_cliente is None:
        consultar_enderecos()
    else:
        consultar_enderecos(id_cliente)

    id_endereco = pedir_id("\nID do endereço: ")

    if id_endereco is None or not confirmar("Confirma a exclusão?"):
        return

    try:
        with banco() as conexao:
            if id_cliente is None:
                cursor = conexao.execute(
                    "DELETE FROM enderecos WHERE id = ?",
                    (id_endereco,)
                )
            else:
                cursor = conexao.execute(
                    """
                    DELETE FROM enderecos
                    WHERE id = ? AND cliente_id = ?
                    """,
                    (id_endereco, id_cliente)
                )

        print("Endereço excluído!" if cursor.rowcount else "Endereço não encontrado.")

    except sqlite3.IntegrityError:
        print("Esse endereço está vinculado a um pedido.")


def menu_enderecos(id_cliente=None):
    while True:
        print("\n=== CRUD DE ENDEREÇOS ===")
        print("1 - Cadastrar")
        print("2 - Consultar")
        print("3 - Editar")
        print("4 - Excluir")
        print("0 - Voltar")

        opcao = input("Escolha: ")

        if opcao == "1":
            if id_cliente is None:
                id_cliente = pedir_id("ID do cliente: ")

            if id_cliente is not None:
                cadastrar_endereco(id_cliente)

        elif opcao == "2":
            consultar_enderecos(id_cliente)

        elif opcao == "3":
            editar_endereco(id_cliente)

        elif opcao == "4":
            excluir_endereco(id_cliente)

        elif opcao == "0":
            break

        else:
            print("Opção inválida.")


# =====================================================
# CRUD DE RESTAURANTES
# =====================================================

def cadastrar_restaurante():
    print("\n=== Cadastrar Restaurante ===")

    nome = pedir("Nome: ")
    descricao = pedir("Descrição: ")
    abertura = pedir_horario("Horário de abertura (HH:MM): ")
    fechamento = pedir_horario("Horário de fechamento (HH:MM): ")

    with banco() as conexao:
        conexao.execute(
            """
            INSERT INTO restaurantes
            (nome, descricao, horario_abertura, horario_fechamento)
            VALUES (?, ?, ?, ?)
            """,
            (nome, descricao, abertura, fechamento)
        )

    print("Restaurante cadastrado!")


def consultar_restaurantes():
    print("\n=== Restaurantes ===")

    with banco() as conexao:
        resultados = conexao.execute(
            """
            SELECT id, nome, descricao, horario_abertura, horario_fechamento
            FROM restaurantes
            ORDER BY id
            """
        ).fetchall()

    mostrar_resultados(resultados)
    return resultados


def editar_restaurante():
    consultar_restaurantes()
    id_restaurante = pedir_id("\nID do restaurante: ")

    if id_restaurante is None:
        return

    nome = pedir("Novo nome: ")
    descricao = pedir("Nova descrição: ")
    abertura = pedir_horario("Nova abertura (HH:MM): ")
    fechamento = pedir_horario("Novo fechamento (HH:MM): ")

    with banco() as conexao:
        cursor = conexao.execute(
            """
            UPDATE restaurantes
            SET nome = ?, descricao = ?,
                horario_abertura = ?, horario_fechamento = ?
            WHERE id = ?
            """,
            (nome, descricao, abertura, fechamento, id_restaurante)
        )

    print("Restaurante atualizado!" if cursor.rowcount else "Restaurante não encontrado.")


def excluir_restaurante():
    consultar_restaurantes()
    id_restaurante = pedir_id("\nID do restaurante: ")

    if id_restaurante is None or not confirmar("Confirma a exclusão?"):
        return

    try:
        with banco() as conexao:
            cursor = conexao.execute(
                "DELETE FROM restaurantes WHERE id = ?",
                (id_restaurante,)
            )

        print("Restaurante excluído!" if cursor.rowcount else "Restaurante não encontrado.")

    except sqlite3.IntegrityError:
        print("Restaurante possui pedidos relacionados e não pode ser excluído.")


def menu_restaurantes():
    while True:
        print("\n=== CRUD DE RESTAURANTES ===")
        print("1 - Cadastrar")
        print("2 - Consultar")
        print("3 - Editar")
        print("4 - Excluir")
        print("0 - Voltar")

        opcao = input("Escolha: ")

        if opcao == "1":
            cadastrar_restaurante()
        elif opcao == "2":
            consultar_restaurantes()
        elif opcao == "3":
            editar_restaurante()
        elif opcao == "4":
            excluir_restaurante()
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


# =====================================================
# CRUD DE PRODUTOS
# =====================================================

def cadastrar_produto():
    consultar_restaurantes()
    id_restaurante = pedir_id("\nID do restaurante do produto: ")

    if id_restaurante is None:
        return

    nome = pedir("Nome do produto: ")
    descricao = pedir("Descrição: ")
    preco = pedir_preco("Preço: R$ ")

    try:
        with banco() as conexao:
            conexao.execute(
                """
                INSERT INTO produtos
                (restaurante_id, nome, descricao, preco)
                VALUES (?, ?, ?, ?)
                """,
                (id_restaurante, nome, descricao, preco)
            )

        print("Produto cadastrado!")

    except sqlite3.IntegrityError:
        print("Restaurante não encontrado.")


def consultar_produtos(id_restaurante=None):
    print("\n=== Produtos ===")

    with banco() as conexao:
        if id_restaurante is None:
            resultados = conexao.execute(
                """
                SELECT p.id, r.nome, p.nome, p.descricao, p.preco
                FROM produtos p
                JOIN restaurantes r ON r.id = p.restaurante_id
                ORDER BY p.id
                """
            ).fetchall()
        else:
            resultados = conexao.execute(
                """
                SELECT id, nome, descricao, preco
                FROM produtos
                WHERE restaurante_id = ?
                ORDER BY id
                """,
                (id_restaurante,)
            ).fetchall()

    mostrar_resultados(resultados)
    return resultados


def editar_produto():
    consultar_produtos()
    id_produto = pedir_id("\nID do produto: ")

    if id_produto is None:
        return

    nome = pedir("Novo nome: ")
    descricao = pedir("Nova descrição: ")
    preco = pedir_preco("Novo preço: R$ ")

    with banco() as conexao:
        cursor = conexao.execute(
            """
            UPDATE produtos
            SET nome = ?, descricao = ?, preco = ?
            WHERE id = ?
            """,
            (nome, descricao, preco, id_produto)
        )

    print("Produto atualizado!" if cursor.rowcount else "Produto não encontrado.")


def excluir_produto():
    consultar_produtos()
    id_produto = pedir_id("\nID do produto: ")

    if id_produto is None or not confirmar("Confirma a exclusão?"):
        return

    try:
        with banco() as conexao:
            cursor = conexao.execute(
                "DELETE FROM produtos WHERE id = ?",
                (id_produto,)
            )

        print("Produto excluído!" if cursor.rowcount else "Produto não encontrado.")

    except sqlite3.IntegrityError:
        print("Produto está vinculado a um item de pedido.")


def menu_produtos():
    while True:
        print("\n=== CRUD DE PRODUTOS ===")
        print("1 - Cadastrar")
        print("2 - Consultar")
        print("3 - Editar")
        print("4 - Excluir")
        print("0 - Voltar")

        opcao = input("Escolha: ")

        if opcao == "1":
            cadastrar_produto()
        elif opcao == "2":
            consultar_produtos()
        elif opcao == "3":
            editar_produto()
        elif opcao == "4":
            excluir_produto()
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


# =====================================================
# CRUD DE PEDIDOS
# =====================================================

def criar_pedido(id_cliente):
    print("\n=== Novo Pedido ===")

    consultar_restaurantes()
    id_restaurante = pedir_id("ID do restaurante: ")

    if id_restaurante is None:
        return

    with banco() as conexao:
        restaurante = conexao.execute(
            """
            SELECT id, nome
            FROM restaurantes
            WHERE id = ?
            """,
            (id_restaurante,)
        ).fetchone()

    if restaurante is None:
        print("Restaurante não encontrado.")
        return

    produtos = consultar_produtos(id_restaurante)

    if not produtos:
        return

    id_produto = pedir_id("ID do produto: ")

    if id_produto is None:
        return

    with banco() as conexao:
        produto = conexao.execute(
            """
            SELECT id, nome, preco
            FROM produtos
            WHERE id = ? AND restaurante_id = ?
            """,
            (id_produto, id_restaurante)
        ).fetchone()

    if produto is None:
        print("Produto não encontrado nesse restaurante.")
        return

    enderecos = consultar_enderecos(id_cliente)

    if not enderecos:
        print("Cadastre um endereço antes de fazer o pedido.")
        cadastrar_endereco(id_cliente)
        enderecos = consultar_enderecos(id_cliente)

    if not enderecos:
        return

    id_endereco = pedir_id("ID do endereço de entrega: ")

    if id_endereco is None:
        return

    try:
        with banco() as conexao:
            endereco = conexao.execute(
                """
                SELECT id
                FROM enderecos
                WHERE id = ? AND cliente_id = ?
                """,
                (id_endereco, id_cliente)
            ).fetchone()

            if endereco is None:
                print("Endereço inválido.")
                return

            cursor = conexao.execute(
                """
                INSERT INTO pedidos
                (cliente_id, restaurante_id, endereco_id)
                VALUES (?, ?, ?)
                """,
                (id_cliente, id_restaurante, id_endereco)
            )

            id_pedido = cursor.lastrowid

            conexao.execute(
                """
                INSERT INTO itens_pedido
                (pedido_id, produto_id, quantidade, preco_unitario)
                VALUES (?, ?, ?, ?)
                """,
                (id_pedido, id_produto, 1, produto[2])
            )

        print("\nPedido realizado com sucesso!")
        print(f"Pedido: #{id_pedido}")
        print(f"Produto: {produto[1]}")
        print(f"Preço: R$ {produto[2]:.2f}")

    except sqlite3.IntegrityError:
        print("Não foi possível registrar o pedido.")


def consultar_pedidos(id_cliente=None):
    print("\n=== Pedidos ===")

    with banco() as conexao:
        consulta = """
            SELECT
                p.id,
                c.nome,
                r.nome,
                e.rua || ', ' || e.numero || ' - ' || e.bairro,
                p.data_pedido,
                p.status,
                COALESCE(SUM(ip.quantidade * ip.preco_unitario), 0)
            FROM pedidos p
            JOIN clientes c ON c.id = p.cliente_id
            JOIN restaurantes r ON r.id = p.restaurante_id
            JOIN enderecos e ON e.id = p.endereco_id
            LEFT JOIN itens_pedido ip ON ip.pedido_id = p.id
        """

        if id_cliente is not None:
            consulta += " WHERE p.cliente_id = ?"

        consulta += " GROUP BY p.id ORDER BY p.id DESC"

        if id_cliente is None:
            resultados = conexao.execute(consulta).fetchall()
        else:
            resultados = conexao.execute(
                consulta, (id_cliente,)
            ).fetchall()

    mostrar_resultados(resultados)
    return resultados


def editar_status_pedido():
    consultar_pedidos()
    id_pedido = pedir_id("\nID do pedido: ")

    if id_pedido is None:
        return

    print("\n1 - Em preparação")
    print("2 - A caminho")
    print("3 - Entregue")

    escolha = input("Novo status: ")

    if not escolha.isdigit() or not 1 <= int(escolha) <= len(STATUS):
        print("Status inválido.")
        return

    with banco() as conexao:
        cursor = conexao.execute(
            "UPDATE pedidos SET status = ? WHERE id = ?",
            (STATUS[int(escolha) - 1], id_pedido)
        )

    print("Status atualizado!" if cursor.rowcount else "Pedido não encontrado.")


def excluir_pedido(id_cliente=None):
    if id_cliente is None:
        consultar_pedidos()
    else:
        consultar_pedidos(id_cliente)

    id_pedido = pedir_id("\nID do pedido: ")

    if id_pedido is None or not confirmar("Confirma a exclusão?"):
        return

    with banco() as conexao:
        if id_cliente is None:
            cursor = conexao.execute(
                "DELETE FROM pedidos WHERE id = ?",
                (id_pedido,)
            )
        else:
            cursor = conexao.execute(
                """
                DELETE FROM pedidos
                WHERE id = ? AND cliente_id = ?
                """,
                (id_pedido, id_cliente)
            )

    print("Pedido excluído!" if cursor.rowcount else "Pedido não encontrado.")


def menu_pedidos_admin():
    while True:
        print("\n=== CRUD DE PEDIDOS ===")
        print("1 - Criar pedido")
        print("2 - Consultar pedidos")
        print("3 - Atualizar status")
        print("4 - Excluir pedido")
        print("0 - Voltar")

        opcao = input("Escolha: ")

        if opcao == "1":
            id_cliente = pedir_id("ID do cliente: ")
            if id_cliente is not None:
                criar_pedido(id_cliente)
        elif opcao == "2":
            consultar_pedidos()
        elif opcao == "3":
            editar_status_pedido()
        elif opcao == "4":
            excluir_pedido()
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


# =====================================================
# CRUD DE ITENS DE PEDIDO
# =====================================================

def cadastrar_item_pedido():
    consultar_pedidos()
    id_pedido = pedir_id("\nID do pedido: ")

    if id_pedido is None:
        return

    with banco() as conexao:
        pedido = conexao.execute(
            "SELECT restaurante_id FROM pedidos WHERE id = ?",
            (id_pedido,)
        ).fetchone()

    if pedido is None:
        print("Pedido não encontrado.")
        return

    consultar_produtos(pedido[0])
    id_produto = pedir_id("ID do produto: ")

    if id_produto is None:
        return

    quantidade = pedir_id("Quantidade: ")

    if quantidade is None:
        return

    with banco() as conexao:
        produto = conexao.execute(
            """
            SELECT id, preco
            FROM produtos
            WHERE id = ? AND restaurante_id = ?
            """,
            (id_produto, pedido[0])
        ).fetchone()

        if produto is None:
            print("Produto inválido para esse restaurante.")
            return

        conexao.execute(
            """
            INSERT INTO itens_pedido
            (pedido_id, produto_id, quantidade, preco_unitario)
            VALUES (?, ?, ?, ?)
            """,
            (id_pedido, id_produto, quantidade, produto[1])
        )

    print("Item adicionado ao pedido!")


def consultar_itens_pedido():
    print("\n=== Itens dos Pedidos ===")

    with banco() as conexao:
        resultados = conexao.execute(
            """
            SELECT
                ip.id,
                ip.pedido_id,
                p.nome,
                ip.quantidade,
                ip.preco_unitario,
                ip.quantidade * ip.preco_unitario
            FROM itens_pedido ip
            JOIN produtos p ON p.id = ip.produto_id
            ORDER BY ip.pedido_id, ip.id
            """
        ).fetchall()

    mostrar_resultados(resultados)


def editar_item_pedido():
    consultar_itens_pedido()
    id_item = pedir_id("\nID do item: ")

    if id_item is None:
        return

    with banco() as conexao:
        item = conexao.execute(
            """
            SELECT ip.pedido_id, ip.produto_id, p.nome
            FROM itens_pedido ip
            JOIN produtos p ON p.id = ip.produto_id
            WHERE ip.id = ?
            """,
            (id_item,)
        ).fetchone()

    if item is None:
        print("Item não encontrado.")
        return

    quantidade = pedir_id("Nova quantidade: ")

    if quantidade is None:
        return

    if quantidade <= 0:
        print("A quantidade precisa ser maior que zero.")
        return

    with banco() as conexao:
        conexao.execute(
            """
            UPDATE itens_pedido
            SET quantidade = ?
            WHERE id = ?
            """,
            (quantidade, id_item)
        )

    print("Item atualizado!")


def excluir_item_pedido():
    consultar_itens_pedido()
    id_item = pedir_id("\nID do item: ")

    if id_item is None or not confirmar("Confirma a exclusão?"):
        return

    with banco() as conexao:
        cursor = conexao.execute(
            "DELETE FROM itens_pedido WHERE id = ?",
            (id_item,)
        )

    print("Item excluído!" if cursor.rowcount else "Item não encontrado.")


def menu_itens_pedido():
    while True:
        print("\n=== CRUD DE ITENS DE PEDIDO ===")
        print("1 - Cadastrar item")
        print("2 - Consultar itens")
        print("3 - Editar quantidade")
        print("4 - Excluir item")
        print("0 - Voltar")

        opcao = input("Escolha: ")

        if opcao == "1":
            cadastrar_item_pedido()
        elif opcao == "2":
            consultar_itens_pedido()
        elif opcao == "3":
            editar_item_pedido()
        elif opcao == "4":
            excluir_item_pedido()
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


# =====================================================
# HORÁRIO E CARDÁPIO PARA CLIENTES
# =====================================================

def esta_aberto(horario_abertura, horario_fechamento):
    agora = datetime.now().strftime("%H:%M")

    if horario_abertura <= horario_fechamento:
        return horario_abertura <= agora < horario_fechamento

    return agora >= horario_abertura or agora < horario_fechamento


def listar_restaurantes_cliente():
    with banco() as conexao:
        restaurantes = conexao.execute(
            """
            SELECT id, nome, horario_abertura, horario_fechamento
            FROM restaurantes
            ORDER BY id
            """
        ).fetchall()

    print("\n=== Restaurantes ===")

    for restaurante in restaurantes:
        aberto = esta_aberto(restaurante[2], restaurante[3])
        situacao = "ABERTO" if aberto else "FECHADO"

        print(
            f"{restaurante[0]} - {restaurante[1]} "
            f"[{situacao}]"
        )


# =====================================================
# MENU DO CLIENTE
# =====================================================

def menu_cliente(id_cliente, nome):
    while True:
        print(f"\n=== NovaTech - {nome} ===")
        print("1 - Ver restaurantes")
        print("2 - Fazer pedido")
        print("3 - Meus pedidos")
        print("4 - Gerenciar endereços")
        print("0 - Sair da conta")

        opcao = input("Escolha: ")

        if opcao == "1":
            listar_restaurantes_cliente()

        elif opcao == "2":
            criar_pedido(id_cliente)

        elif opcao == "3":
            consultar_pedidos(id_cliente)

        elif opcao == "4":
            menu_enderecos(id_cliente)

        elif opcao == "0":
            break

        else:
            print("Opção inválida.")


# =====================================================
# PAINEL ADMINISTRATIVO
# =====================================================

def menu_administrativo():
    while True:
        print("\n========== ADMINISTRAÇÃO ==========")
        print("1 - Gerenciar clientes")
        print("2 - Gerenciar endereços")
        print("3 - Gerenciar restaurantes")
        print("4 - Gerenciar produtos")
        print("5 - Gerenciar pedidos")
        print("6 - Gerenciar itens dos pedidos")
        print("0 - Voltar")

        opcao = input("Escolha: ")

        if opcao == "1":
            menu_clientes()
        elif opcao == "2":
            menu_enderecos()
        elif opcao == "3":
            menu_restaurantes()
        elif opcao == "4":
            menu_produtos()
        elif opcao == "5":
            menu_pedidos_admin()
        elif opcao == "6":
            menu_itens_pedido()
        elif opcao == "0":
            break
        else:
            print("Opção inválida.")


# =====================================================
# MENU PRINCIPAL
# =====================================================

def main():
    inicializar_banco()

    while True:
        print("\n========== NOVATECH DELIVERY ==========")
        print("1 - Criar conta")
        print("2 - Entrar na conta")
        print("3 - Administração (teste)")
        print("0 - Sair")

        opcao = input("Escolha: ")

        if opcao == "1":
            cadastrar_cliente()

        elif opcao == "2":
            resultado = entrar_conta()

            if resultado is not None:
                id_cliente, nome = resultado
                menu_cliente(id_cliente, nome)

        elif opcao == "3":
            menu_administrativo()

        elif opcao == "0":
            print("Saindo do NovaTech Delivery...")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
