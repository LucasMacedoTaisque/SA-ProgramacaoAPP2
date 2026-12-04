
// ==========================================
// NOVATECH DELIVERY
// SCRIPT.JS - VERSÃO CORRIGIDA
// ==========================================

// ==========================================
// CONFIGURAÇÕES
// ==========================================

const STATUS = [
    "Em preparação",
    "A caminho",
    "Entregue"
];

const $ = (id) => document.getElementById(id);

let nome = "";
let sessaoLogada = false;

let restAtual = null;
let itemAtual = null;
let modoEndereco = "pedido";
let enderecoAtual = null;

let restaurantes = [];
let pedidos = [];

let carrinho = [];
let restauranteCarrinho = null;

let voltarParaFinalizar = false;

const CHAVE_CARRINHO = "novatech_carrinho";
const CHAVE_RESTAURANTE = "novatech_restaurante_carrinho";

// Evita que duas finalizações sejam enviadas ao mesmo tempo.
let finalizandoPedido = false;

// ==========================================
// IMAGENS DOS RESTAURANTES
// ==========================================

const imagensRestaurantes = {
    "Pizzaria Napoli": "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=800",
    "Burger Z": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=800",
    "Padaria Central": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=800",
    "Sushi House": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=800",
    "Cantina Bella": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=800",
    "Açaí Tropical": "https://images.unsplash.com/photo-1590301157890-4810ed352733?w=800"
};

// ==========================================
// IMAGENS DOS PRODUTOS
// ==========================================

const imagensProdutos = {
    "Margherita": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=600",
    "Calabresa": "https://images.unsplash.com/photo-1571407970349-bc81e7e96d47?w=600",
    "Frango com Catupiry": "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=600",
    "Quatro Queijos": "https://images.unsplash.com/photo-1579751626657-72bc17010498?w=600",
    "Portuguesa": "https://images.unsplash.com/photo-1593560708920-61dd98c46a4e?w=600",
    "Pizza de Chocolate": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600",
    "X-Burger": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
    "X-Bacon": "https://images.unsplash.com/photo-1553979459-d2229ba7433a?w=600",
    "X-Salada": "https://images.unsplash.com/photo-1550547660-d9450f859349?w=600",
    "X-Tudo": "https://images.unsplash.com/photo-1571091718767-18b5b1457add?w=600",
    "Batata Frita": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=600",
    "Onion Rings": "https://images.unsplash.com/photo-1639024471283-03518883512d?w=600",
    "Pão Francês": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=600",
    "Pão de Queijo": "https://images.unsplash.com/photo-1608198093002-ad4e005484f7?w=600",
    "Coxinha": "https://images.unsplash.com/photo-1627054248943-2c2c7e7e7e7e?w=600",
    "Misto Quente": "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=600",
    "Café": "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=600",
    "Suco Natural": "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=600",
    "Combo Sushi 10 peças": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=600",
    "Combo Sushi 20 peças": "https://images.unsplash.com/photo-1553621042-f6e147245754?w=600",
    "Hot Roll": "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=600",
    "Temaki de Salmão": "https://images.unsplash.com/photo-1611143669185-af224c5e3252?w=600",
    "Yakisoba": "https://images.unsplash.com/photo-1585032226651-759b368d7246?w=600",
    "Guioza": "https://images.unsplash.com/photo-1563245372-f21724e3856d?w=600",
    "Macarrão à Bolonhesa": "https://images.unsplash.com/photo-1551183053-bf91a1d81141?w=600",
    "Lasanha de Queijo": "https://images.unsplash.com/photo-1574894709920-11b28e7367e3?w=600",
    "Lasanha à Bolonhesa": "https://images.unsplash.com/photo-1619895092538-128341789043?w=600",
    "Nhoque ao Sugo": "https://images.unsplash.com/photo-1473093295043-cdd812d0e601?w=600",
    "Ravioli de Queijo": "https://images.unsplash.com/photo-1587740908075-9e245070dfaa?w=600",
    "Frango à Parmegiana": "https://images.unsplash.com/photo-1632778149955-e80f8ceca2e8?w=600",
    "Açaí 300ml": "https://images.unsplash.com/photo-1590301157890-4810ed352733?w=600",
    "Açaí 500ml": "https://images.unsplash.com/photo-1511690743698-d9d85f2fbf38?w=600",
    "Açaí 700ml": "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?w=600",
    "Açaí com Morango": "https://images.unsplash.com/photo-1590301157890-4810ed352733?w=600",
    "Açaí com Nutella": "https://images.unsplash.com/photo-1511381939415-e44015466834?w=600",
    "Milk-shake de Chocolate": "https://images.unsplash.com/photo-1572490122747-3968b75cc699?w=600"
};

// ==========================================
// COMUNICAÇÃO COM O FLASK
// ==========================================

async function requisicao(url, metodo = "GET", dados = null) {
    const configuracao = {
        method: metodo,
        credentials: "same-origin",
        headers: {}
    };

    if (dados !== null) {
        configuracao.headers["Content-Type"] = "application/json";
        configuracao.body = JSON.stringify(dados);
    }

    const resposta = await fetch(url, configuracao);

    let resultado;

    try {
        resultado = await resposta.json();
    } catch {
        throw new Error("O servidor retornou uma resposta inválida.");
    }

    if (resposta.status === 401) {
        sessaoLogada = false;
        nome = "";
    }

    if (!resposta.ok) {
        throw new Error(resultado.erro || "Ocorreu um erro.");
    }

    return resultado;
}

// ==========================================
// FUNÇÕES AUXILIARES
// ==========================================

function mostrar(id) {
    document.querySelectorAll("main section").forEach(secao => {
        secao.hidden = secao.id !== id;
    });
}

function criar(tag, texto, classe) {
    const elemento = document.createElement(tag);

    elemento.textContent = texto;

    if (classe) {
        elemento.className = classe;
    }

    if (tag.toLowerCase() === "button") {
        elemento.type = "button";
    }

    return elemento;
}

function preco(valor) {
    return Number(valor).toLocaleString("pt-BR", {
        style: "currency",
        currency: "BRL"
    });
}

function mostrarErro(mensagem) {
    const campo = $("erroNome");

    if (campo) {
        campo.textContent = mensagem;
    } else {
        alert(mensagem);
    }
}

// ==========================================
// SALVAR E RESTAURAR CARRINHO
// ==========================================

function salvarCarrinho() {
    try {
        localStorage.setItem(
            CHAVE_CARRINHO,
            JSON.stringify(carrinho)
        );

        localStorage.setItem(
            CHAVE_RESTAURANTE,
            restauranteCarrinho
                ? String(restauranteCarrinho.id)
                : ""
        );

    } catch (erro) {
        console.error("Erro ao salvar carrinho:", erro);
    }
}

function restaurarCarrinho() {
    try {
        const itensSalvos = JSON.parse(
            localStorage.getItem(CHAVE_CARRINHO) || "[]"
        );

        const restauranteId = localStorage.getItem(
            CHAVE_RESTAURANTE
        );

        if (!Array.isArray(itensSalvos)) {
            carrinho = [];
            restauranteCarrinho = null;
            return;
        }

        carrinho = itensSalvos
            .filter(item =>
                item &&
                item.id !== undefined &&
                item.nome &&
                Number.isFinite(Number(item.preco)) &&
                Number(item.quantidade) > 0
            )
            .map(item => ({
                id: Number(item.id),
                nome: String(item.nome),
                preco: Number(item.preco),
                quantidade: Math.floor(Number(item.quantidade))
            }));

        restauranteCarrinho = restaurantes.find(
            restaurante =>
                String(restaurante.id) === String(restauranteId)
        ) || null;

        if (!restauranteCarrinho || carrinho.length === 0) {
            carrinho = [];
            restauranteCarrinho = null;

            localStorage.removeItem(CHAVE_CARRINHO);
            localStorage.removeItem(CHAVE_RESTAURANTE);
        }

        atualizarContadorCarrinho();

    } catch (erro) {
        console.error("Erro ao restaurar carrinho:", erro);

        carrinho = [];
        restauranteCarrinho = null;

        localStorage.removeItem(CHAVE_CARRINHO);
        localStorage.removeItem(CHAVE_RESTAURANTE);
    }
}

// ==========================================
// IMAGENS
// ==========================================

function criarImagem(url, descricao, classe) {
    const imagem = document.createElement("img");

    imagem.src = url;
    imagem.alt = descricao;
    imagem.className = classe;
    imagem.loading = "lazy";

    imagem.onerror = () => {
        imagem.style.display = "none";
    };

    return imagem;
}

// ==========================================
// RESTAURANTES - INFORMAÇÕES
// ==========================================

function estaAberto(restaurante) {
    return restaurante.aberto === true ||
        restaurante.aberto === 1;
}

function horarioAbertura(restaurante) {
    return restaurante.horario_abertura ||
        restaurante.abertura ||
        "--:--";
}

function horarioFechamento(restaurante) {
    return restaurante.horario_fechamento ||
        restaurante.fechamento ||
        "--:--";
}

// ==========================================
// RELÓGIO
// ==========================================

function atualizarRelogio() {
    if (!$("relogio")) return;

    $("relogio").textContent =
        new Date().toLocaleTimeString("pt-BR");
}

atualizarRelogio();
setInterval(atualizarRelogio, 1000);

// ==========================================
// LOGIN E CADASTRO
// ==========================================

function mostrarCadastro() {
    $("formLogin").hidden = true;
    $("formCadastro").hidden = false;

    $("tituloConta").textContent = "Crie sua conta";

    $("descricaoConta").textContent =
        "Preencha seus dados para começar.";

    $("erroNome").textContent = "";
}

function mostrarLogin() {
    $("formCadastro").hidden = true;
    $("formLogin").hidden = false;

    $("tituloConta").textContent =
        "Bem-vindo ao NovaTech!";

    $("descricaoConta").textContent =
        "Entre na sua conta para continuar.";

    $("erroNome").textContent = "";
}

// ==========================================
// DEPOIS DA AUTENTICAÇÃO
// ==========================================

async function aposAutenticacao() {
    sessaoLogada = true;

    $("menu").hidden = false;

    await carregarRestaurantes();

    atualizarContadorCarrinho();

    // Retoma a finalização sem voltar para o início.
    if (
        voltarParaFinalizar &&
        carrinho.length > 0 &&
        restauranteCarrinho
    ) {
        voltarParaFinalizar = false;

        await abrirTelaEndereco("pedido");
        return;
    }

    await listarRestaurantes();
}

// ==========================================
// CADASTRAR CONTA
// ==========================================

async function criarConta() {
    const valorNome = $("nome").value.trim();
    const telefone = $("telefoneCadastro").value.trim();
    const senha = $("senhaCadastro").value;

    if (!/^[A-Za-zÀ-ÿ ]+$/.test(valorNome)) {
        mostrarErro("Digite um nome válido, usando apenas letras.");
        return;
    }

    if (!/^\d{10,11}$/.test(telefone)) {
        mostrarErro("Digite um telefone válido com DDD.");
        return;
    }

    if (senha.length < 6) {
        mostrarErro("A senha precisa ter pelo menos 6 caracteres.");
        return;
    }

    try {
        const dados = await requisicao(
            "/api/cadastro",
            "POST",
            {
                nome: valorNome,
                telefone,
                senha
            }
        );

        nome = dados.cliente?.nome || dados.nome || valorNome;

        sessaoLogada = true;

        $("erroNome").textContent = "";

        await aposAutenticacao();

    } catch (erro) {
        mostrarErro(erro.message);
    }
}

// ==========================================
// ENTRAR NA CONTA
// ==========================================

async function entrarConta() {
    const telefone = $("telefoneLogin").value.trim();
    const senha = $("senhaLogin").value;

    if (!telefone || !senha) {
        mostrarErro("Preencha telefone e senha.");
        return;
    }

    try {
        const dados = await requisicao(
            "/api/login",
            "POST",
            {
                telefone,
                senha
            }
        );

        nome = dados.cliente?.nome || dados.nome || "";

        if (!nome) {
            throw new Error(
                "O servidor não retornou os dados da conta. Verifique a rota de login."
            );
        }

        sessaoLogada = true;

        $("erroNome").textContent = "";

        await aposAutenticacao();

    } catch (erro) {
        sessaoLogada = false;
        mostrarErro(erro.message);
    }
}

// ==========================================
// SAIR DA CONTA
// ==========================================

async function sair() {
    try {
        await requisicao("/api/logout", "POST");
    } catch (erro) {
        console.error("Erro ao sair:", erro);
    }

    nome = "";
    sessaoLogada = false;

    restAtual = null;
    itemAtual = null;
    enderecoAtual = null;

    carrinho = [];
    restauranteCarrinho = null;
    voltarParaFinalizar = false;

    localStorage.removeItem(CHAVE_CARRINHO);
    localStorage.removeItem(CHAVE_RESTAURANTE);

    atualizarContadorCarrinho();

    $("telefoneLogin").value = "";
    $("senhaLogin").value = "";
    $("nome").value = "";
    $("telefoneCadastro").value = "";
    $("senhaCadastro").value = "";

    $("menu").hidden = false;

    await listarRestaurantes();
}

// ==========================================
// CARREGAR RESTAURANTES
// ==========================================

async function carregarRestaurantes() {
    try {
        const dados = await requisicao("/api/restaurantes");

        restaurantes = Array.isArray(dados) ? dados : [];

        // Atualiza a referência do restaurante do carrinho.
        if (restauranteCarrinho) {
            restauranteCarrinho = restaurantes.find(
                restaurante =>
                    Number(restaurante.id) ===
                    Number(restauranteCarrinho.id)
            ) || restauranteCarrinho;
        }

    } catch (erro) {
        console.error("Erro ao carregar restaurantes:", erro);
        throw erro;
    }
}

// ==========================================
// LISTAR RESTAURANTES
// ==========================================

async function listarRestaurantes() {
    $("avisoRest").textContent = "";

    await carregarRestaurantes();

    renderizarRestaurantes(
        $("busca").value.trim().toLowerCase()
    );

    mostrar("restaurantes");
}

function renderizarRestaurantes(pesquisa = "") {
    const lista = $("listaRest");

    lista.innerHTML = "";

    const termo = pesquisa.toLowerCase();

    restaurantes.forEach(restaurante => {
        const combinaNome =
            restaurante.nome.toLowerCase().includes(termo);

        if (!combinaNome) return;

        const aberto = estaAberto(restaurante);

        const botao = document.createElement("button");

        botao.className = "cartao cartao-restaurante";
        botao.type = "button";

        const imagem = criarImagem(
            imagensRestaurantes[restaurante.nome] || "",
            "Foto de " + restaurante.nome,
            "imagem-cartao-restaurante"
        );

        const informacoes = document.createElement("div");

        informacoes.className = "informacoes-cartao";

        informacoes.append(
            criar("span", restaurante.nome, "cartao-nome"),

            criar(
                "span",
                aberto ? "ABERTO" : "FECHADO",
                aberto ? "selo aberto" : "selo fechado"
            ),

            criar(
                "small",
                `Funcionamento: ${horarioAbertura(restaurante)} às ${horarioFechamento(restaurante)}`
            )
        );

        botao.append(imagem, informacoes);

        botao.onclick = () => abrirCardapio(restaurante);

        lista.append(botao);
    });

    if (!lista.children.length) {
        lista.append(
            criar("p", "Nenhum restaurante encontrado.", "vazio")
        );
    }
}

// ==========================================
// CABEÇALHO DO CARDÁPIO
// ==========================================

function prepararCabecalhoCardapio(restaurante) {
    const cabecalho = document.querySelector(
        ".cabecalho-cardapio"
    );

    if (!cabecalho) return;

    let imagem = $("imagemRestaurante");

    if (!imagem) {
        imagem = document.createElement("img");

        imagem.id = "imagemRestaurante";
        imagem.className = "imagem-restaurante";

        cabecalho.prepend(imagem);
    }

    imagem.src = imagensRestaurantes[restaurante.nome] || "";
    imagem.alt = "Foto do restaurante " + restaurante.nome;
    imagem.style.display = "";

    imagem.onerror = () => {
        imagem.style.display = "none";
    };

    let descricao = $("descricaoCardapio");

    if (!descricao) {
        descricao = cabecalho.querySelector("p");

        if (descricao) {
            descricao.id = "descricaoCardapio";
        }
    }

    if (descricao) {
        descricao.textContent = restaurante.descricao || "";
    }
}

// ==========================================
// ABRIR CARDÁPIO
// ==========================================

async function abrirCardapio(restaurante) {
    restAtual = restaurante;

    $("tituloCardapio").textContent = restaurante.nome;

    prepararCabecalhoCardapio(restaurante);

    const lista = $("listaItens");

    lista.innerHTML = "";

    const aberto = estaAberto(restaurante);

    if (!aberto) {
        lista.append(
            criar(
                "p",
                `Restaurante fechado. Funcionamento: ${horarioAbertura(restaurante)} às ${horarioFechamento(restaurante)}.`,
                "aviso-fechado"
            )
        );
    }

    // Mostra o cardápio imediatamente.
    // Assim, a navegação não fica presa esperando o servidor.
    mostrar("cardapio");

    try {
        const itens = await requisicao(
            `/api/restaurantes/${restaurante.id}/produtos`
        );

        // Evita colocar produtos no cardápio errado
        // caso o usuário tenha clicado em outro restaurante.
        if (
            !restAtual ||
            Number(restAtual.id) !== Number(restaurante.id)
        ) {
            return;
        }

        if (!itens.length) {
            lista.append(
                criar("p", "Nenhum produto cadastrado.", "vazio")
            );

            return;
        }

        itens.forEach(item => {
            const cartao = document.createElement("div");

            cartao.className = "cartao cartao-comida";

            const imagem = criarImagem(
                imagensProdutos[item.nome] || "",
                "Foto de " + item.nome,
                "imagem-comida"
            );

            const informacoes = document.createElement("div");

            informacoes.className = "informacoes-cartao";

            informacoes.append(
                criar("span", item.nome, "cartao-nome"),

                criar(
                    "span",
                    item.descricao || "",
                    "descricao-produto"
                ),

                criar("span", preco(item.preco), "preco")
            );

            const botao = criar(
                "button",
                "Adicionar ao carrinho",
                "principal"
            );

            botao.disabled = !aberto;

            botao.onclick = () => adicionarAoCarrinho(item);

            cartao.append(imagem, informacoes, botao);

            lista.append(cartao);
        });

    } catch (erro) {
        lista.append(
            criar("p", erro.message, "vazio")
        );
    }

    atualizarContadorCarrinho();
}

// ==========================================
// SELEÇÃO DE PRODUTO
// ==========================================

function escolherItem(item) {
    adicionarAoCarrinho(item);
}

// ==========================================
// CONTADOR E TOTAL
// ==========================================

function atualizarContadorCarrinho() {
    const quantidade = carrinho.reduce(
        (soma, item) => soma + item.quantidade,
        0
    );

    if ($("contadorCarrinho")) {
        $("contadorCarrinho").textContent = quantidade;
    }

    if ($("contadorCardapio")) {
        $("contadorCardapio").textContent = quantidade;
    }
}

function calcularTotalCarrinho() {
    return carrinho.reduce(
        (total, item) =>
            total + item.preco * item.quantidade,
        0
    );
}

// ==========================================
// ADICIONAR PRODUTO
// ==========================================

function adicionarAoCarrinho(item) {
    if (!restAtual || !estaAberto(restAtual)) {
        alert("Este restaurante está fechado.");
        return;
    }

    if (
        !item ||
        item.id === undefined ||
        !Number.isFinite(Number(item.preco))
    ) {
        alert("Não foi possível adicionar este produto.");
        return;
    }

    if (
        restauranteCarrinho &&
        Number(restauranteCarrinho.id) !== Number(restAtual.id)
    ) {
        alert(
            "Seu carrinho já possui produtos de outro restaurante. " +
            "Finalize ou esvazie o carrinho antes de trocar."
        );

        return;
    }

    restauranteCarrinho = restAtual;

    const existente = carrinho.find(
        produto =>
            Number(produto.id) === Number(item.id)
    );

    if (existente) {
        existente.quantidade++;
    } else {
        carrinho.push({
            id: Number(item.id),
            nome: item.nome,
            preco: Number(item.preco),
            quantidade: 1
        });
    }

    salvarCarrinho();

    atualizarContadorCarrinho();

    alert(item.nome + " adicionado ao carrinho!");
}

// ==========================================
// ALTERAR QUANTIDADE
// ==========================================

function alterarQuantidade(id, variacao) {
    const item = carrinho.find(
        produto => Number(produto.id) === Number(id)
    );

    if (!item) return;

    item.quantidade += variacao;

    if (item.quantidade <= 0) {
        carrinho = carrinho.filter(
            produto => Number(produto.id) !== Number(id)
        );
    }

    if (carrinho.length === 0) {
        restauranteCarrinho = null;
    }

    salvarCarrinho();

    atualizarContadorCarrinho();

    renderizarCarrinho();
}

// ==========================================
// REMOVER PRODUTO
// ==========================================

function removerDoCarrinho(id) {
    carrinho = carrinho.filter(
        produto => Number(produto.id) !== Number(id)
    );

    if (carrinho.length === 0) {
        restauranteCarrinho = null;
    }

    salvarCarrinho();

    atualizarContadorCarrinho();

    renderizarCarrinho();
}

// ==========================================
// RENDERIZAR CARRINHO
// ==========================================

function renderizarCarrinho() {
    const lista = $("listaCarrinho");

    if (!lista) return;

    lista.innerHTML = "";

    $("nomeRestauranteCarrinho").textContent =
        restauranteCarrinho
            ? "Restaurante: " + restauranteCarrinho.nome
            : "Seu carrinho está vazio.";

    if (carrinho.length === 0) {
        lista.append(
            criar(
                "p",
                "Adicione produtos para começar.",
                "vazio"
            )
        );

        $("totalCarrinho").textContent =
            "Total: " + preco(0);

        $("btnFinalizarCarrinho").disabled = true;

        return;
    }

    $("btnFinalizarCarrinho").disabled = false;

    carrinho.forEach(item => {
        const cartao = document.createElement("div");

        cartao.className = "cartao cartao-carrinho";

        const informacoes = document.createElement("div");

        informacoes.className = "informacoes-cartao";

        informacoes.append(
            criar("strong", item.nome),

            criar("p", preco(item.preco) + " cada"),

            criar(
                "p",
                "Subtotal: " +
                preco(item.preco * item.quantidade)
            )
        );

        const controles = document.createElement("div");

        controles.className = "controles-quantidade";

        const diminuir = criar("button", "−");

        diminuir.onclick = () =>
            alterarQuantidade(item.id, -1);

        const quantidade = criar(
            "span",
            String(item.quantidade)
        );

        const aumentar = criar("button", "+");

        aumentar.onclick = () =>
            alterarQuantidade(item.id, 1);

        const remover = criar(
            "button",
            "Remover",
            "perigo"
        );

        remover.onclick = () =>
            removerDoCarrinho(item.id);

        controles.append(
            diminuir,
            quantidade,
            aumentar,
            remover
        );

        cartao.append(informacoes, controles);

        lista.append(cartao);
    });

    $("totalCarrinho").textContent =
        "Total: " + preco(calcularTotalCarrinho());
}

// ==========================================
// ABRIR E VOLTAR DO CARRINHO
// ==========================================

function abrirCarrinho() {
    renderizarCarrinho();

    mostrar("carrinho");
}

function voltarCardapio() {
    if (restAtual) {
        mostrar("cardapio");
    } else {
        listarRestaurantes();
    }
}

function voltarCarrinho() {
    renderizarCarrinho();

    mostrar("carrinho");
}

// ==========================================
// INICIAR FINALIZAÇÃO
// ==========================================

function irParaEndereco() {
    if (!carrinho.length || !restauranteCarrinho) {
        alert("Seu carrinho está vazio.");
        return;
    }

    if (!sessaoLogada) {
        voltarParaFinalizar = true;

        mostrar("conta");
        mostrarLogin();

        mostrarErro(
            "Entre na sua conta para continuar a finalização do pedido."
        );

        return;
    }

    voltarParaFinalizar = false;

    abrirTelaEndereco("pedido");
}

// ==========================================
// ENDEREÇO
// ==========================================

async function abrirTelaEndereco(modo) {
    modoEndereco = modo;

    $("rua").value = "";
    $("numero").value = "";
    $("bairro").value = "";

    $("erroEndereco").textContent = "";

    if (modo === "pedido") {
        if (!carrinho.length || !restauranteCarrinho) {
            alert("Seu carrinho está vazio.");
            return;
        }

        $("itemEscolhido").textContent =
            carrinho.map(item =>
                `${item.quantidade}x ${item.nome}`
            ).join(", ") +
            " | Total: " +
            preco(calcularTotalCarrinho());

        $("btnEndereco").textContent = "Finalizar pedido";

    } else {
        $("itemEscolhido").textContent = "";

        $("btnEndereco").textContent = "Salvar endereço";

        try {
            const enderecos = await requisicao("/api/enderecos");

            if (enderecos.length) {
                enderecoAtual = enderecos[0];

                $("rua").value = enderecoAtual.rua;
                $("numero").value = enderecoAtual.numero;
                $("bairro").value = enderecoAtual.bairro;
            }

        } catch (erro) {
            $("erroEndereco").textContent = erro.message;
        }
    }

    mostrar("endereco");
}

function editarEndereco() {
    if (!sessaoLogada) {
        mostrar("conta");
        mostrarLogin();
        return;
    }

    abrirTelaEndereco("editar");
}

// ==========================================
// CONFIRMAR ENDEREÇO E PEDIDO
// ==========================================

async function confirmarEndereco() {
    if (finalizandoPedido) return;

    const rua = $("rua").value.trim();
    const numero = $("numero").value.trim();
    const bairro = $("bairro").value.trim();

    if (!rua || !numero || !bairro) {
        $("erroEndereco").textContent =
            "Preencha rua, número e bairro.";

        return;
    }

    if (!/^\d+$/.test(numero)) {
        $("erroEndereco").textContent =
            "Utilize apenas números no campo número.";

        return;
    }

    if (!sessaoLogada) {
        voltarParaFinalizar = modoEndereco === "pedido";

        mostrar("conta");
        mostrarLogin();

        mostrarErro(
            "Entre na sua conta para continuar."
        );

        return;
    }

    // ======================================
    // EDIÇÃO DO ENDEREÇO
    // ======================================

    if (modoEndereco === "editar") {
        const botao = $("btnEndereco");

        botao.disabled = true;

        try {
            if (!enderecoAtual) {
                await requisicao(
                    "/api/enderecos",
                    "POST",
                    {
                        rua,
                        numero,
                        bairro
                    }
                );
            } else {
                await requisicao(
                    `/api/enderecos/${enderecoAtual.id}`,
                    "PUT",
                    {
                        rua,
                        numero,
                        bairro
                    }
                );
            }

            await abrirPedidos();

        } catch (erro) {
            $("erroEndereco").textContent = erro.message;

        } finally {
            botao.disabled = false;
            botao.textContent = "Salvar endereço";
        }

        return;
    }

    // ======================================
    // VERIFICAR CARRINHO
    // ======================================

    if (!carrinho.length || !restauranteCarrinho) {
        $("erroEndereco").textContent =
            "Seu carrinho está vazio.";

        return;
    }

    // ======================================
    // CRIAR PEDIDO
    // ======================================

    const botao = $("btnEndereco");

    finalizandoPedido = true;

    botao.disabled = true;
    botao.textContent = "Finalizando...";

    try {
        const dados = await requisicao(
            "/api/pedidos",
            "POST",
            {
                restaurante_id: restauranteCarrinho.id,

                itens: carrinho.map(item => ({
                    produto_id: item.id,
                    quantidade: item.quantidade
                })),

                rua,
                numero,
                bairro
            }
        );

        const caixa = $("textoResumo");

        caixa.innerHTML = "";

        caixa.append(
            criar(
                "p",
                `Código: #${dados.pedido_id}`,
                "codigo"
            ),

            criar(
                "p",
                `Restaurante: ${restauranteCarrinho.nome}`
            )
        );

        if (Array.isArray(dados.itens)) {
            dados.itens.forEach(item => {
                caixa.append(
                    criar(
                        "p",
                        `${item.quantidade}x ${item.nome} - ${preco(item.subtotal)}`
                    )
                );
            });
        }

        caixa.append(
            criar("h3", `Total: ${preco(dados.total)}`),

            criar(
                "p",
                `Entregar em: ${rua}, ${numero} - ${bairro}`
            ),

            criar("p", `Status: ${dados.status}`)
        );

        // Limpa somente depois da confirmação do servidor.
        carrinho = [];
        restauranteCarrinho = null;
        itemAtual = null;

        voltarParaFinalizar = false;

        salvarCarrinho();

        atualizarContadorCarrinho();

        mostrar("resumo");

    } catch (erro) {
        $("erroEndereco").textContent = erro.message;

    } finally {
        finalizandoPedido = false;

        botao.disabled = false;

        botao.textContent =
            modoEndereco === "editar"
                ? "Salvar endereço"
                : "Finalizar pedido";
    }
}

// ==========================================
// PEDIDOS DO CLIENTE
// ==========================================

async function abrirPedidos() {
    if (!sessaoLogada) {
        mostrar("conta");
        mostrarLogin();
        return;
    }

    $("contaNome").textContent = `Nome: ${nome}`;

    const lista = $("listaPedidos");

    lista.innerHTML = "";

    // Abre a tela antes das consultas para evitar
    // que a navegação pareça voltar ao início.
    mostrar("pedidos");

    try {
        const enderecos = await requisicao("/api/enderecos");

        enderecoAtual = enderecos.length
            ? enderecos[0]
            : null;

        if (enderecoAtual) {
            $("contaEndereco").textContent =
                `Endereço: ${enderecoAtual.rua}, ${enderecoAtual.numero} - ${enderecoAtual.bairro}`;
        } else {
            $("contaEndereco").textContent =
                "Endereço: Nenhum cadastrado";
        }

        pedidos = await requisicao("/api/pedidos");

        const agrupados = {};

        pedidos.forEach(pedido => {
            if (!agrupados[pedido.id]) {
                agrupados[pedido.id] = {
                    id: pedido.id,
                    restaurante: pedido.restaurante,
                    status: pedido.status,
                    data: pedido.data_pedido,
                    rua: pedido.rua,
                    numero: pedido.numero,
                    bairro: pedido.bairro,
                    itens: [],
                    total: 0
                };
            }

            const quantidade = Number(pedido.quantidade || 1);

            const totalItem = Number(
                pedido.total ??
                (
                    Number(pedido.preco_unitario) * quantidade
                )
            );

            agrupados[pedido.id].itens.push({
                produto: pedido.produto || pedido.nome_produto,
                quantidade,
                total: totalItem
            });

            agrupados[pedido.id].total += totalItem;
        });

        const pedidosAgrupados = Object.values(agrupados);

        if (!pedidosAgrupados.length) {
            lista.append(
                criar(
                    "p",
                    "Nenhum pedido ainda. Escolha um restaurante para começar.",
                    "vazio"
                )
            );

            return;
        }

        pedidosAgrupados.forEach(pedido => {
            const cartao = document.createElement("div");

            cartao.className = "cartao fixo";

            cartao.append(
                criar(
                    "span",
                    `Pedido #${pedido.id}`,
                    "cartao-nome"
                ),

                criar("small", pedido.restaurante),

                criar(
                    "span",
                    pedido.status,
                    "status s" + STATUS.indexOf(pedido.status)
                ),

                criar("strong", "Produtos:")
            );

            pedido.itens.forEach(item => {
                cartao.append(
                    criar(
                        "p",
                        `${item.quantidade}x ${item.produto} - ${preco(item.total)}`
                    )
                );
            });

            cartao.append(
                criar("h3", `Total: ${preco(pedido.total)}`)
            );

            if (pedido.status === STATUS[0]) {
                const cancelar = criar(
                    "button",
                    "Cancelar pedido",
                    "perigo"
                );

                cancelar.onclick = () =>
                    cancelarPedido(pedido.id);

                cartao.append(cancelar);
            }

            lista.append(cartao);
        });

    } catch (erro) {
        lista.innerHTML = "";

        lista.append(
            criar("p", erro.message, "vazio")
        );
    }
}

// ==========================================
// CANCELAR PEDIDO
// ==========================================

async function cancelarPedido(id) {
    const confirmar = window.confirm(
        `Deseja cancelar o pedido #${id}?`
    );

    if (!confirmar) return;

    try {
        await requisicao(
            `/api/pedidos/${id}/cancelar`,
            "POST"
        );

        await abrirPedidos();

    } catch (erro) {
        alert(erro.message);
    }
}

// ==========================================
// ADMINISTRAÇÃO
// ==========================================

function configurarAdministracao() {
    if (!$("botoesStatus")) return;

    $("botoesStatus").innerHTML = "";

    STATUS.forEach((status, indice) => {
        const botao = criar(
            "button",
            `${indice + 1} - ${status}`
        );

        botao.onclick = async () => {
            const codigo = $("codigoDono").value.trim();

            if (!/^\d+$/.test(codigo)) {
                $("msgDono").textContent =
                    "Digite um código de pedido válido.";

                return;
            }

            try {
                const dados = await requisicao(
                    `/api/admin/pedidos/${codigo}/status`,
                    "PATCH",
                    {
                        status
                    }
                );

                $("msgDono").textContent =
                    `Pedido #${codigo} agora está: ${dados.status}`;

            } catch (erro) {
                $("msgDono").textContent = erro.message;
            }
        };

        $("botoesStatus").append(botao);
    });
}

// ==========================================
// PESQUISA
// ==========================================

if ($("busca")) {
    $("busca").addEventListener("input", () => {
        const pesquisa = $("busca").value
            .trim()
            .toLowerCase();

        if (!$("restaurantes").hidden) {
            renderizarRestaurantes(pesquisa);
            $("avisoRest").textContent = "";
        }
    });
}

// ==========================================
// INICIALIZAÇÃO
// ==========================================

async function iniciarSite() {
    $("menu").hidden = false;

    configurarAdministracao();

    atualizarContadorCarrinho();

    try {
        const sessao = await requisicao("/api/sessao");

        sessaoLogada = Boolean(
            sessao.logado && sessao.cliente
        );

        if (sessaoLogada) {
            nome = sessao.cliente.nome || "";
        } else {
            nome = "";
        }

        await carregarRestaurantes();

        restaurarCarrinho();

        renderizarRestaurantes("");

        mostrar("restaurantes");

    } catch (erro) {
        console.error("Erro ao iniciar o site:", erro);

        $("listaRest").innerHTML = "";

        $("listaRest").append(
            criar(
                "p",
                "Não foi possível conectar ao servidor. Verifique se ele está ligado.",
                "vazio"
            )
        );

        mostrar("restaurantes");
    }
}

iniciarSite();
