Feature: Painel de Cotacoes B3

  # O Background roda antes de CADA cenário, garantindo que o site esteja aberto
  Background:
    Given que o usuario esta na pagina inicial do site da B3
    And o usuario clica em "Acompanhar cotacoes"

  Scenario: Cenario 1 - Identificar a empresa mais negociada do dia
    When o usuario acessa a aba "Mais Negociados"
    Then o sistema deve apresentar a lista de "Mais Negociados"
    And o sistema deve identificar a empresa na primeira posicao como a mais negociada

  Scenario: Cenario 2 - Validar comportamento da empresa mais negociada nas variacoes de mercado
    When o usuario acessa a aba "Mais Negociados"
    And o sistema armazena o identificador da primeira empresa listada
    Then o sistema deve avaliar a presenca da empresa armazenada na lista de "Maiores Altas"
    And o sistema deve avaliar a presenca da mesma empresa armazenada na lista de "Maiores Baixas"

  Scenario Outline: Cenario 3 - Validar quantidade de registros por aba selecionada
    When o usuario clica na aba "<nome_da_aba>"
    Then o sistema deve verificar se a lista exibe exatamente 5 empresas
    Examples:
      | nome_da_aba     |
      | Mais Negociados |
      | Maiores Altas   |
      | Maiores Baixas  |

  Scenario: Cenario 4 - Validar consistencia de informacoes entre Maiores Altas e Maiores Baixas
    When o sistema extrai simultaneamente os tickers das listas "Maiores Altas" e "Maiores Baixas"
    Then o sistema não deve permitir que a mesma empresa esteja em ambas as listas ao mesmo tempo

  Scenario: Cenario 5 - Capturar e apresentar o consolidado de empresas das abas do painel
    When o usuario realiza a leitura sequencial das abas "Mais Negociados", "Maiores Altas" e "Maiores Baixas"
    Then o sistema deve extrair os dados das 5 empresas de cada uma das listas
    And o sistema deve apresentar o nome de todas as 15 empresas capturadas no log de execucao