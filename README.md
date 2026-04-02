# FIAPBus

## Descricao do Problema
O fretado gratuito da FIAP conecta o Terminal Vila Mariana ao campus Aclimacao, mas muitos alunos nao sabem se o onibus ja saiu, qual e a proxima partida ou em quanto tempo ele chegara ao destino. Como a linha e direta e funciona em janelas especificas, um app simples pode reduzir espera e incerteza.

## Solucao Proposta
O FIAPBus e um prototipo web em Flask que simula a operacao do transporte da FIAP em uma linha unica: Terminal Vila Mariana <-> FIAP Aclimacao. O sistema mostra os dois sentidos da operacao, gera horarios a cada 20 minutos dentro das janelas configuradas, informa a ultima saida registrada e calcula a chegada estimada.

## Tecnologias Utilizadas
- Python 3.13
- Flask 3.1
- HTML, CSS e Jinja
- JSON para persistencia simples

## Como Executar
1. Crie um ambiente virtual:
   ```bash
   python -m venv .venv
   ```
2. Ative o ambiente virtual:
   ```bash
   .venv\Scripts\activate
   ```
3. Instale as dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Execute a aplicacao:
   ```bash
   python app.py
   ```
5. Abra no navegador:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Estrutura do Projeto
```text
fiapbus/
|-- app.py
|-- requirements.txt
|-- data/
|   `-- routes.json
|-- docs/
|   `-- artefatos.md
`-- fiapbus/
    |-- __init__.py
    |-- repository.py
    |-- service.py
    |-- web.py
    |-- static/
    |   `-- styles.css
    `-- templates/
        |-- base.html
        |-- index.html
        |-- panel.html
        `-- routes.html
```

## Funcionalidades Implementadas
- Consulta por sentido da linha: Terminal -> FIAP ou FIAP -> Terminal.
- Geracao de partidas simuladas a cada 20 minutos.
- Exibicao da proxima saida e da chegada estimada.
- Indicacao da ultima saida registrada no dia para saber se o onibus ja passou.
- Grade de horarios organizada por manha e noite.
- Painel consolidado da operacao.

## Design da Interface
O layout foi redesenhado com base visual na pagina oficial de transporte da FIAP, adotando:
- tema escuro com bordas finas;
- destaque em magenta;
- tipografia em caixa alta;
- cards inspirados na secao de horarios do site.

## Regras Assumidas no Prototipo
- Ha apenas uma linha.
- Nao existem paradas intermediarias.
- As partidas sao geradas de 20 em 20 minutos dentro das janelas configuradas.
- A duracao da viagem e simulada em 12 minutos.
- O servico opera apenas em dias uteis.

## Demonstracao
Para a entrega final, recomenda-se incluir:
- print da tela inicial com a consulta por sentido;
- print da grade de horarios;
- print do painel operacional;
- video curto mostrando a troca entre ida e volta.

## Integrantes do Grupo
- Preencher com os nomes do grupo.

## Links
- Repositorio GitHub: preencher
- Board no Miro: preencher
- Video da demonstracao: preencher

## Artefatos de Engenharia de Software
Os artefatos para o Miro estao em [docs/artefatos.md](docs/artefatos.md), incluindo:
- problema e solucao proposta;
- personas;
- requisitos funcionais e nao funcionais;
- casos de uso;
- SRS simplificado;
- diagrama de casos de uso em Mermaid.
