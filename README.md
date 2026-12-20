# Bookstore API

API REST de uma livraria online desenvolvida com Django e Django REST Framework.
Permite consultar o catálogo, montar um carrinho e finalizar pedidos, com controle
de estoque e autenticação via JWT.

## Tecnologias

| Tecnologia | Versão |
|---|---|
| Python | 3.12.10 |
| Django | 6.1.3 |
| Django REST Framework | 3.18.3 |
| PostgreSQL | 18 |
| djangorestframework-simplejwt (JWT) | 5.5.1 |
| python-decouple | 3.8 |

## Funcionalidades

- Catálogo de livros e categorias (somente leitura), com busca por título/autor e ordenação por preço e data
- Autenticação com JWT (access e refresh token)
- Carrinho por usuário: adicionar itens, somando quantidades
- Checkout que transforma o carrinho em pedido
- Histórico de pedidos de cada usuário
- Testes automatizados (10 testes)

## Regras de negócio

- Livros inativos não aparecem no catálogo nem podem ser adicionados ao carrinho
- Não é possível adicionar ao carrinho mais unidades do que o estoque
- O pedido guarda o preço do livro no momento da compra (`unit_price`),
  então mudanças futuras de preço não alteram pedidos antigos
- O checkout usa `transaction.atomic()` e `select_for_update()`: ou tudo é gravado
  (pedido, itens, baixa de estoque, carrinho esvaziado) ou nada é
- `PROTECT` em `Order.user` e `OrderItem.book` impede apagar usuários e livros
  que tenham pedidos, preservando o histórico de vendas
- Cada usuário só acessa o próprio carrinho e os próprios pedidos

## Modelagem do banco

![Diagrama do banco](docs/diagrama.png)

## Como rodar o projeto

Pré-requisitos: Python e PostgreSQL instalados. Os comandos abaixo são para Windows;
no Linux/Mac, ative o ambiente com `source venv/bin/activate`.

1. Clone o repositório:
   ```
   git clone https://github.com/Filipe-Santos-Soares/bookstore-api.git
   cd bookstore-api
   ```
2. Crie e ative o ambiente virtual:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```
4. Crie o banco e o usuário no PostgreSQL (pelo pgAdmin ou pelo `psql`):
   ```sql
   CREATE USER bookstore_user WITH PASSWORD 'sua_senha';
   CREATE DATABASE bookstore OWNER bookstore_user;
   ALTER USER bookstore_user CREATEDB;
   ```
   O `CREATEDB` é necessário para rodar os testes, pois o Django cria um banco temporário.
5. Copie `.env.example` para `.env` e preencha com os seus valores
   (os dados de banco devem ser iguais aos do passo anterior).
6. Aplique as migrations e crie um superusuário:
   ```
   python manage.py migrate
   python manage.py createsuperuser
   ```
7. Suba o servidor:
   ```
   python manage.py runserver
   ```

## Endpoints

| Método | Rota | Descrição | Login |
|---|---|---|---|
| POST | /api/token/ | Gera access e refresh token | Não |
| POST | /api/token/refresh/ | Renova o access token | Não |
| GET | /api/books/ | Lista livros ativos (aceita `?search=` e `?ordering=`) | Não |
| GET | /api/categories/ | Lista categorias | Não |
| GET | /api/cart/ | Mostra o carrinho do usuário, com os itens | Sim |
| POST | /api/cart/add-item/ | Adiciona um livro ao carrinho (soma se já existir) | Sim |
| GET | /api/orders/ | Lista os pedidos do usuário | Sim |
| POST | /api/orders/checkout/ | Transforma o carrinho em pedido | Sim |

### Exemplo: adicionar ao carrinho

```
POST /api/cart/add-item/
Authorization: Bearer <access_token>

{"book": 1, "quantity": 2}
```

## Como rodar os testes

```
python manage.py test
```