import os
import pytest
from datetime import datetime
import pytest
import json

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Executa o hook original
    outcome = yield
    report = outcome.get_result()

    # Só tira print se o teste falhou ou se passou (report.when == 'call')
    if report.when == 'call':
        # Pega a fixture 'page' do Playwright
        page = item.funcargs.get("page")

        if page:
            diretorio = "evidencias"
            if not os.path.exists(diretorio):
                os.makedirs(diretorio)


            nome_teste = item.name
            status = "SUCESSO" if report.passed else "FALHA"
            timestamp = datetime.now().strftime("%H%M%S")

            caminho = os.path.join(diretorio, f"{timestamp}_{status}_{nome_teste}.png")
            page.screenshot(path=caminho, full_page=True)


@pytest.fixture(scope="session")
def market_data():
    with open("data/ordens.txt", "r") as f:
        return json.load(f)