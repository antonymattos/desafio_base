import os
import pytest
from pytest_bdd import given, when, then, scenarios, parsers
from playwright.sync_api import expect

-
base_path = os.path.dirname(os.path.abspath(__file__))
scenarios(os.path.join(base_path, "painel_b3.feature"))

URL = "https://www.b3.com.br/"


@pytest.fixture
def shared_data():
    return {}


def get_frame(page):
    return page.frame_locator('iframe[title*="hotlists"]')

# -----------------------------
# BACKGROUND / GIVEN
# -----------------------------
@given("que o usuario esta na pagina inicial do site da B3")
def abrir_site(page):
    page.goto(URL)

@given('o usuario clica em "Acompanhar cotacoes"')
def acessar_cotacoes(page):
    botao = page.get_by_text("Acompanhar as Cotações", exact=True)
    expect(botao).to_be_visible(timeout=15000)
    botao.click()

# -----------------------------
# WHEN
# -----------------------------
@when('o usuario acessa a aba "Mais Negociados"')
def acessar_mais_negociados(page):
    frame = get_frame(page)
    botao = frame.locator("button").filter(has_text="Mais Negociados").first
    expect(botao).to_be_visible(timeout=15000)
    botao.click()

@when(parsers.parse('o usuario clica na aba "{nome_da_aba}"'))
def clicar_aba_dinamica(page, nome_da_aba):
    frame = get_frame(page)
    botao = frame.locator("button").filter(has_text=nome_da_aba).first
    expect(botao).to_be_visible(timeout=15000)
    botao.click()

    # Adicionando o tempo de espera para o site da B3 carregar a nova lista no iframe
    page.wait_for_timeout(3000)

@when("o sistema armazena o identificador da primeira empresa listada")
def armazenar_empresa_lider(page, shared_data):
    frame = get_frame(page)
    container = frame.locator("div.js-symbols-body:visible")
    primeira = container.locator("div").first
    expect(primeira).to_be_visible(timeout=15000)

    # Captura todo o texto e divide pelas quebras de linha, pegando apenas o índice [0] (o Ticker)
    texto_completo = primeira.inner_text().strip()
    ticker = texto_completo.split('\n')[0].strip()

    assert ticker != "", "Ticker capturado está vazio"

    # Agora estamos a guardar apenas o 'tiker' (ou similar) no nosso dicionário
    shared_data["empresa_lider"] = ticker
    print(f"\n[STORE] Empresa Líder (Ticker): {ticker}")

@when('o sistema extrai simultaneamente os tickers das listas "Maiores Altas" e "Maiores Baixas"')
def extrair_listas(page, shared_data):
    frame = get_frame(page)

    # Altas
    frame.locator('button[data-overflow-tooltip-text="Maiores Altas"]').click()
    shared_data["altas"] = [e.strip() for e in frame.locator("div.js-symbols-body:visible div").all_text_contents() if e.strip()]

    # Baixas
    frame.locator('button[data-overflow-tooltip-text="Maiores Baixas"]').click()
    shared_data["baixas"] = [e.strip() for e in frame.locator("div.js-symbols-body:visible div").all_text_contents() if e.strip()]

@when('o usuario realiza a leitura sequencial das abas "Mais Negociados", "Maiores Altas" e "Maiores Baixas"')
def leitura_sequencial(page, shared_data):
    frame = get_frame(page)
    abas = ["Mais Negociados", "Maiores Altas", "Maiores Baixas"]
    shared_data["relatorio"] = {}

    for aba in abas:
        frame.locator("button").filter(has_text=aba).first.click()
        empresas = [e.strip() for e in frame.locator("div.js-symbols-body:visible div").all_text_contents() if e.strip()]
        shared_data["relatorio"][aba] = empresas

# -----------------------------
# THEN
# -----------------------------
@then('o sistema deve apresentar a lista de "Mais Negociados"')
def validar_lista(page):
    frame = get_frame(page)
    container = frame.locator("div.js-symbols-body:visible")
    expect(container).to_be_visible(timeout=15000)

    count = container.locator("div").count()
    assert count > 0, "Nenhuma empresa encontrada na lista"

@then("o sistema deve identificar a empresa na primeira posicao como a mais negociada")
def capturar_top1(page):
    frame = get_frame(page)
    container = frame.locator("div.js-symbols-body:visible")
    texto = container.locator("div").first.text_content().strip()
    assert texto != "", "Não foi possível capturar a empresa TOP 1"

@then('o sistema deve avaliar a presenca da empresa armazenada na lista de "Maiores Altas"')
def validar_altas(page, shared_data):
    frame = get_frame(page)
    empresa = shared_data.get("empresa_lider")

    botao = frame.locator("button").filter(has_text="Maiores Altas").first
    botao.click()

    page.wait_for_timeout(2000) # Aguarda a lista atualizar

    container = frame.locator("div.js-symbols-body:visible")
    texto_lista = container.text_content()

    # Em vez de 'assert' (que falha o teste), usamos if/else para apenas registrar a evidência
    print("\n--- EVIDÊNCIA: MAIORES ALTAS ---")
    if empresa in texto_lista:
        print(f"[✓] A empresa {empresa} ESTÁ presente na lista de Maiores Altas.")
    else:
        print(f"[X] A empresa {empresa} NÃO ESTÁ presente na lista de Maiores Altas.")
    print("--------------------------------")


@then('o sistema deve avaliar a presenca da mesma empresa armazenada na lista de "Maiores Baixas"')
def validar_baixas(page, shared_data):
    frame = get_frame(page)
    empresa = shared_data.get("empresa_lider")

    botao = frame.locator("button").filter(has_text="Maiores Baixas").first
    botao.click()

    page.wait_for_timeout(2000) # Aguarda a lista atualizar

    container = frame.locator("div.js-symbols-body:visible")
    texto_lista = container.text_content()

    # Mesma lógica: apenas coleta a evidência sem quebrar o cenário
    print("\n--- EVIDÊNCIA: MAIORES BAIXAS ---")
    if empresa in texto_lista:
        print(f"[✓] A empresa {empresa} ESTÁ presente na lista de Maiores Baixas.")
    else:
        print(f"[X] A empresa {empresa} NÃO ESTÁ presente na lista de Maiores Baixas.")
    print("---------------------------------")

# ============================================================================
# CENÁRIO 3
# ============================================================================
@then("o sistema deve verificar se a lista exibe exatamente 5 empresas")
def validar_quantidade(page):
    frame = get_frame(page)

    # Aguarda até que a primeira div (empresa) da lista esteja visível antes de tentar ler
    container = frame.locator("div.js-symbols-body:visible > div").first
    expect(container).to_be_visible(timeout=10000)

    linhas = frame.locator("div.js-symbols-body:visible > div").all_inner_texts()
    tickers = [linha.split('\n')[0].strip() for linha in linhas if linha.strip()]

    assert len(tickers) == 5, f"Esperado 5 empresas, mas retornou {len(tickers)}."


# ============================================================================
# CENÁRIO 4
# ============================================================================
@when('o sistema extrai simultaneamente os tickers das listas "Maiores Altas" e "Maiores Baixas"')
def extrair_listas(page, shared_data):
    frame = get_frame(page)

    # Aba Maiores Altas
    frame.locator("button").filter(has_text="Maiores Altas").first.click()
    page.wait_for_timeout(2000) # Aguarda o site atualizar a lista
    linhas_altas = frame.locator("div.js-symbols-body:visible > div").all_inner_texts()
    # Limpa e guarda apenas os tickers
    shared_data["altas"] = [linha.split('\n')[0].strip() for linha in linhas_altas if linha.strip()]

    # Aba Maiores Baixas
    frame.locator("button").filter(has_text="Maiores Baixas").first.click()
    page.wait_for_timeout(2000) # Aguarda o site atualizar a lista
    linhas_baixas = frame.locator("div.js-symbols-body:visible > div").all_inner_texts()
    # Limpa e guarda apenas os tickers
    shared_data["baixas"] = [linha.split('\n')[0].strip() for linha in linhas_baixas if linha.strip()]

@then("o sistema não deve permitir que a mesma empresa esteja em ambas as listas ao mesmo tempo")
def validar_intersecao(shared_data):
    # Transforma as listas em conjuntos (sets) para validar se há interseção matemática
    altas = set(shared_data.get("altas", []))
    baixas = set(shared_data.get("baixas", []))

    repetidas = altas.intersection(baixas)
    assert len(repetidas) == 0, f"Falha! Tickers duplicados encontrados nas duas listas: {repetidas}"


# ============================================================================
# CENÁRIO 5
# ============================================================================
@when('o usuario realiza a leitura sequencial das abas "Mais Negociados", "Maiores Altas" e "Maiores Baixas"')
def leitura_sequencial(page, shared_data):
    frame = get_frame(page)
    abas = ["Mais Negociados", "Maiores Altas", "Maiores Baixas"]

    shared_data["relatorio"] = {}

    for aba in abas:
        frame.locator("button").filter(has_text=aba).first.click()
        page.wait_for_timeout(2000) # Aguarda o site atualizar a lista para cada aba

        linhas = frame.locator("div.js-symbols-body:visible > div").all_inner_texts()
        # Captura apenas os Tickers
        tickers = [linha.split('\n')[0].strip() for linha in linhas if linha.strip()]

        shared_data["relatorio"][aba] = tickers

@then("o sistema deve extrair os dados das 5 empresas de cada uma das listas")
def validar_5_por_lista_relatorio(shared_data):
    relatorio = shared_data.get("relatorio", {})

    for aba, empresas in relatorio.items():
        assert len(empresas) == 5, f"A aba '{aba}' retornou {len(empresas)} empresas em vez de 5."

@then("o sistema deve apresentar o nome de todas as 15 empresas capturadas no log de execucao")
def log_final(shared_data):
    relatorio = shared_data.get("relatorio", {})

    print("\n========== RELATÓRIO FINAL CONSOLIDADO ==========")
    for aba, empresas in relatorio.items():
        print(f"\n[{aba}]")
        for e in empresas:
            print(f" - {e}")
    print("\n=================================================")