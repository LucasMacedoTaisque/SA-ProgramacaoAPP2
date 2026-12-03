# Devolutiva formativa — B4 da SA

**Estudante:** Lucas Macedo  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** NovaTech Delivery  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivo analisado:** `codigo/app.py`

## O que você já conseguiu desenvolver

Lucas, a versão atual do NovaTech Delivery apresenta uma estrutura de armazenamento mais abrangente do que uma aplicação que apenas registra pedidos.

O sistema possui operações destinadas ao gerenciamento de clientes, endereços, restaurantes e produtos.

Essa organização permite representar diferentes participantes e informações de uma plataforma de delivery.

Pontos positivos identificados:

- Utilização do SQLite como banco de dados.
- Organização da conexão por meio de funções.
- Utilização de gerenciadores de contexto.
- Controle de transações com commit e rollback.
- Implementação de CRUD para clientes.
- Implementação de operações relacionadas aos endereços.
- Gerenciamento de restaurantes e produtos.
- Consultas envolvendo entidades relacionadas.
- Tratamento de erros de integridade.
- Utilização de mecanismos de hash para proteção das credenciais.

## Comparação com a devolutiva anterior

### 1. Persistência das funcionalidades — ATENDIDO

O Python possui operações de armazenamento e gerenciamento de múltiplas entidades.

### 2. Proteção das informações — EVOLUÇÃO IDENTIFICADA

Foram incorporados mecanismos de proteção de senhas e tratamento de exceções.

### 3. Integração com a interface — A DEMONSTRAR

A entrega anterior apresentava uma interface de delivery com restaurantes, cardápios e carrinho.

É necessário demonstrar que essa interface utiliza efetivamente os dados armazenados no SQLite.

## O que precisa ser corrigido e aprimorado

### 4. Definir o comportamento da exclusão de restaurantes

Um restaurante pode possuir produtos vinculados a pedidos anteriores.

Excluir definitivamente esse restaurante pode comprometer a consulta dessas informações.

**Como melhorar:** estabelecer uma política de inativação ou restrição de exclusão, conforme os relacionamentos existentes.

### 5. Garantir a propriedade dos endereços cadastrados

Cada endereço pertence a um determinado cliente.

Durante uma edição ou exclusão, não basta verificar se o identificador do endereço existe.

Também é necessário verificar se ele pertence à conta que está realizando a operação.

### 6. Demonstrar o funcionamento das transações

O código apresenta uma estrutura para controlar commit e rollback.

Na apresentação, procure demonstrar o que acontece quando uma operação falha depois que outra alteração já foi iniciada.

O banco não deve permanecer com registros parcialmente modificados.

### 7. Documentar as regras de disponibilidade

Um sistema de delivery precisa considerar a disponibilidade dos restaurantes e dos produtos.

Documente como o sistema trata restaurantes fechados, produtos indisponíveis e pedidos que já foram iniciados.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar cliente e dois endereços | Os endereços pertencem ao cliente correto |
| Alterar um endereço | Somente o registro selecionado é atualizado |
| Tentar cadastrar registro duplicado | A duplicidade é tratada |
| Excluir restaurante com produtos vinculados | A integridade do banco é preservada |
| Simular erro durante uma transação | As alterações incompletas são desfeitas |
| Reiniciar a aplicação | Os dados permanecem disponíveis |

## Prioridades para a próxima versão

- [ ] Demonstrar CRUD de entidades relacionadas.
- [ ] Testar as restrições de integridade.
- [ ] Demonstrar commit e rollback.
- [ ] Conferir a propriedade dos endereços.
- [ ] Comprovar a integração da interface com o SQLite.

## Mensagem final

Lucas, seu projeto apresenta uma quantidade de operações superior ao mínimo necessário para demonstrar o CRUD.

Na apresentação final, não é necessário tentar mostrar todas as funcionalidades ao mesmo tempo.

Escolha algumas entidades, como clientes, endereços e restaurantes, e explique como seus identificadores permitem manter os relacionamentos.

O mais importante será demonstrar que você compreende a estrutura desenvolvida e consegue realizar alterações nela de maneira independente.
