# Artefatos do Projeto FIAPBus

## Descricao do Problema
Alunos da FIAP que usam o fretado entre o Terminal Vila Mariana e o campus Aclimacao nem sempre sabem se o onibus ja saiu, qual sera a proxima partida e em quanto tempo ele chegara ao destino. Como o servico funciona em uma linha unica, a falta de visibilidade sobre ida e volta gera espera desnecessaria e perda de previsibilidade.

## Solucao Proposta
O FIAPBus e um prototipo web em Flask para acompanhar a operacao do transporte gratuito da FIAP. O sistema apresenta a linha unica entre Terminal Vila Mariana e FIAP Aclimacao, mostra proximas partidas em cada sentido, informa a ultima saida registrada e exibe a grade de horarios por periodo.

## Personas
### 1. Ana, aluna da graduacao
- Sai do Terminal Vila Mariana e quer saber se ainda da tempo de embarcar.
- Precisa consultar rapidamente a proxima saida e a chegada estimada na FIAP.

### 2. Bruno, motorista
- Acompanha a janela de operacao da manha e da noite.
- Quer uma visao clara dos horarios simulados para ida e volta.

### 3. Carla, administradora
- Apoia alunos com informacoes sobre embarque e desembarque.
- Precisa visualizar a operacao consolidada em um painel simples.

## Requisitos Funcionais
| ID | Descricao | Prioridade |
| --- | --- | --- |
| RF01 | O sistema deve apresentar a linha unica entre Terminal Vila Mariana e FIAP Aclimacao. | Alta |
| RF02 | O sistema deve permitir consultar o sentido Terminal -> FIAP. | Alta |
| RF03 | O sistema deve permitir consultar o sentido FIAP -> Terminal. | Alta |
| RF04 | O sistema deve gerar partidas simuladas a cada 20 minutos dentro das janelas configuradas. | Alta |
| RF05 | O sistema deve mostrar a proxima saida do sentido consultado. | Alta |
| RF06 | O sistema deve mostrar a chegada estimada ao destino. | Alta |
| RF07 | O sistema deve informar a ultima saida registrada no dia para indicar se o onibus ja passou. | Alta |
| RF08 | O sistema deve exibir os locais de embarque e desembarque por periodo. | Media |
| RF09 | O sistema deve mostrar um painel consolidado com os dois sentidos da operacao. | Media |

## Requisitos Nao Funcionais
| ID | Descricao | Prioridade |
| --- | --- | --- |
| RNF01 | A interface deve ser responsiva para uso em celular e desktop. | Alta |
| RNF02 | O prototipo deve carregar rapidamente utilizando dados locais em JSON. | Alta |
| RNF03 | O codigo deve ser modular, com separacao entre camada web, servico e repositorio. | Alta |
| RNF04 | O sistema deve validar o sentido informado na consulta para evitar erros de execucao. | Media |

## Casos de Uso
| ID | Caso de Uso | Atores |
| --- | --- | --- |
| UC01 | Consultar a proxima saida do Terminal para a FIAP | Aluno |
| UC02 | Consultar a proxima saida da FIAP para o Terminal | Aluno |
| UC03 | Verificar se o onibus ja passou no sentido escolhido | Aluno |
| UC04 | Visualizar a grade de horarios por periodo | Aluno, Administrador |
| UC05 | Acompanhar o painel consolidado da operacao | Motorista, Administrador |
| UC06 | Validar o sentido selecionado na interface | Sistema |

## SRS Simplificado
### Visao Geral
O FIAPBus e um sistema web de apoio a mobilidade academica. O prototipo usa horarios fixos inspirados na pagina de transporte da FIAP e gera partidas simuladas a cada 20 minutos para representar o comportamento da linha.

### Escopo
- Consulta de ida e volta entre Terminal Vila Mariana e FIAP Aclimacao.
- Exibicao das proximas partidas e da chegada estimada.
- Exibicao da ultima saida registrada no dia.
- Painel consolidado da operacao.

### Limitacoes
- Nao ha GPS real.
- A duracao da viagem e simulada.
- O cadastro de horarios nao e editavel pela interface.
- O prototipo considera apenas dias uteis.

## Diagrama de Casos de Uso
```mermaid
flowchart LR
    aluno["Aluno"] --> uc1["Consultar proxima saida Terminal -> FIAP"]
    aluno --> uc2["Consultar proxima saida FIAP -> Terminal"]
    aluno --> uc3["Verificar se o onibus ja passou"]
    motorista["Motorista"] --> uc5["Acompanhar painel da operacao"]
    admin["Administrador"] --> uc4["Visualizar grade de horarios"]
    admin --> uc5
    sistema["Sistema"] --> uc6["Validar sentido selecionado"]
```
