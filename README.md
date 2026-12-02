# Dashboard Chocolates

**Membros:** Leonardo, Kaique, Nicolas Oliveira

**Dataset:** chocolates, http://flavorsofcacao.com/chocolate_database.html

**App publicado:** https://dashboard-chocolates-c93ecjmdcrqmluyosbht9a.streamlit.app/

## Funcionalidades

- [x] Leitura do CSV
- [x] Conversão das colunas (cacau "76%" vira 76.0, nota vira número, características viram lista de sabores)
- [x] Métricas: total de chocolates, nota média, cacau médio e melhor origem
- [x] Faixas de cacau na tabela: Suave (até 69%), Meio amargo (70 a 79%) e Amargo (80% ou mais)
- [x] Tabela com nomes de coluna legíveis
- [x] Busca por chocolate ou fabricante sem diferenciar maiúsculas de minúsculas
- [x] Filtro por região de origem do cacau, com as opções tiradas dos dados e a opção "Todas"
- [x] Busca e filtros funcionando juntos
- [x] Mensagem quando nenhum chocolate é encontrado
- [x] Código organizado em funções e módulos:
  - `data.py` lê o CSV e converte as colunas
  - `analysis.py` calcula métricas, faixas de cacau e o resumo por país
  - `filters.py` faz a busca e os filtros
  - `app.py` monta a tela, a tabela e o mapa
  - `texts.py` e `locales/pt_br.py` guardam os textos da tela (para outro idioma, basta criar `locales/en.py` com as mesmas chaves)

## Funcionalidades extras

**Mapa por região.** O mapa mostra os países de origem do cacau coloridos por região. Passando o mouse em um país aparece a quantidade de avaliações e a nota média dele. Foi feito com `plotly.express.choropleth`.

**Relação entre % de cacau e a nota.** Os chocolates são separados em três faixas de cacau e o app mostra a nota média de cada faixa, para ver se o chocolate mais amargo recebe nota maior. Resultado: as faixas até 79% ficam perto de 3.2 e a faixa de 80% ou mais cai para 2.95.

**Busca por sabor.** No campo "Sabores" dá para escolher um ou mais sabores das características (fruity, nutty, cocoa...). A tabela mostra só os chocolates que têm todos os sabores escolhidos, ordenados pela nota.

## Como rodar

No Windows, dentro da pasta do projeto:

Antes de iniciar, confirme que o arquivo chocolates.csv está na raiz do projeto, no mesmo nível da pasta src.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run src/app.py
```

O navegador abre em http://localhost:8501.

## Trabalho M3

**Membros no M3:** Leonardo, Kaique, Nicolas Oliveira

### O que mudou no app

**Meus favoritos.** Nova seção no final da página, onde o usuário monta a sua própria lista de chocolates, com nota pessoal e comentário. Os dados ficam gravados no arquivo `favoritos.csv` (na raiz do projeto, ao lado do `chocolates.csv`), por isso continuam lá quando o app é aberto de novo.

Como usar:

1. **Adicionar:** use a busca e os filtros da tabela para achar o chocolate, escolha-o em "Chocolate (da tabela filtrada acima)", dê uma nota de 0 a 5, escreva um comentário e clique em "Salvar favorito".
2. **Ver:** a tabela "Meus favoritos" mostra a nota pessoal ao lado da nota do dataset, e a "Minha nota média" aparece acima dela.
3. **Editar:** em "Editar ou remover favorito", escolha o favorito, mude a nota ou o comentário e clique em "Atualizar".
4. **Remover:** escolha o favorito e clique em "Remover".

Se o `favoritos.csv` ainda não existe, o app mostra "Você ainda não tem favoritos" e cria o arquivo no primeiro favorito salvo.

> No Streamlit Community Cloud o disco é temporário e compartilhado: os favoritos podem sumir quando o app reiniciar e todos os visitantes veem a mesma lista.

**Novo módulo:** `favorites.py` guarda o CRUD do arquivo. `app.py` só chama as funções dele.

**Outras mudanças:** a busca e os filtros passaram a usar list comprehension e sets, e a tabela passou a ser ordenada com `sorted` e `lambda`.

**Onde cada conceito foi usado e por quê:**

- [x] **`.items()`, `.keys()` e `.values()`**
  - `.values()` em `favorites.save_favorites` e `analysis.average_my_rating`: para gravar e para calcular a média só interessam os registros, não as chaves.
  - `.keys()` em `app.show_favorites`: as chaves dos dicionários são as opções das caixas de seleção de chocolate e de favorito.
  - `.items()` em `app.build_favorites_table`: percorre a chave e o registro juntos ao montar a tabela de favoritos.
- [x] **Alterar (atribuição e `.update()`) e remover (`del`)**
  - Atribuição em `favorites.add_favorite`: um favorito novo é uma chave nova no dicionário.
  - `.update()` em `favorites.update_favorite`: muda só a nota e o comentário, mantendo o resto do registro.
  - `del` em `favorites.remove_favorite`: tira o favorito do dicionário.
- [x] **`.copy()`**: as três funções de `favorites.py` trabalham em uma cópia e devolvem um dicionário novo, então o dicionário original não é alterado. Em `update_favorite` o registro de dentro também é copiado, porque o `.copy()` do dicionário é raso e os registros internos continuariam sendo os mesmos.
- [x] **CRUD em arquivo** (`favorites.py`):
  - Create: `add_favorite`
  - Read: `read_favorites`
  - Update: `update_favorite`
  - Delete: `remove_favorite`
  - Arquivo que ainda não existe: `read_favorites` captura o `FileNotFoundError` e devolve um dicionário vazio, e `save_favorites` abre o arquivo no modo `"w"`, que o cria no primeiro salvamento.
- [x] **List comprehension** (4 lugares):
  - `filters.search_by_name`: o loop com `if` e `append` virou uma linha.
  - `filters.filter_by_region`: mantém só os chocolates da região escolhida.
  - `analysis.calculate_average`: extrai o campo desejado de cada chocolate antes de somar.
  - `analysis.average_my_rating`: extrai as notas pessoais dos favoritos.
- [x] **Tupla:** `analysis.find_best_origin` devolve `best_origin, best_average` e o `app.py` desempacota os dois valores para mostrar a melhor origem e a nota média dela. A função produz dois resultados que pertencem juntos, sem precisar de um dicionário.
- [x] **Set:**
  - `filters.list_flavors`: `set()` com `.add()` junta os sabores de todos os chocolates sem repetição, sem precisar do `not in` em lista. Como o conjunto não tem ordem, a função devolve `sorted(flavors)`.
  - `filters.filter_by_flavors`: usa a operação de diferença (`-`). `selected_flavors - set(chocolate["flavors"])` dá os sabores escolhidos que o chocolate não tem. Se o resultado é vazio, o chocolate tem todos e entra na lista.
- [x] **`sorted` com `lambda`:** em `app.main`, `sorted(found, key=lambda chocolate: chocolate["rating"], reverse=True)` ordena a tabela da maior para a menor nota. O `key` diz por qual campo comparar, e o `lambda` recebe um chocolate e devolve a nota. O `sorted` cria uma lista nova, sem alterar a lista que recebeu.