from pathlib import Path

import pytest

from leis_mcp.catalog import IndexBuilder, NormIndex, PathParser
from leis_mcp.config import Settings
from leis_mcp.content import ContentStore
from leis_mcp.errors import QueryError
from leis_mcp.online import OnlineValidity
from leis_mcp.references import ReferenceParser
from leis_mcp.search import TextSearch
from leis_mcp.services import LegislationService, NormPresenter, NormResolver

_SAMPLE_DOCS: dict[str, str] = {
    "federal/leis-ordinarias/1991/lei-8245-1991-10-18.md": (
        '---\ntitulo: "Lei nº 8.245/1991"\n---\n**Art. 1º** Lei do inquilinato.\n'
    ),
    "estaduais/SP/leis-ordinarias/1991/lei-8245-1991-10-18.md": (
        '---\ntitulo: "Lei Estadual SP nº 8.245/1991"\n---\n**Art. 1º** Norma estadual.\n'
    ),
    "reguladores/anvisa/resolucoes/2020/resolucao-10-2020.md": (
        '---\ntitulo: "Resolução ANVISA nº 10/2020"\n---\n**Art. 1º** Propaganda sanitária.\n'
    ),
    "reguladores/bcb/resolucoes/2020/resolucao-10-2020.md": (
        '---\ntitulo: "Resolução BCB nº 10/2020"\n---\n**Art. 1º** Propaganda bancária.\n'
    ),
    "reguladores/tse/resolucoes/2019/resolucao-23610-2019-12-18.md": (
        '---\ntitulo: "Resolução TSE nº 23.610/2019"\n---\n**Art. 1º** Propaganda eleitoral.\n'
    ),
    "reguladores/tse/provimentos/2025/provimento-1-2025.md": (
        '---\ntitulo: "Provimento CGE nº 1/2025"\n---\n**Art. 1º** Cadastro eleitoral.\n'
    ),
    "reguladores/cnmp/provimentos/2025/provimento-1-2025.md": (
        '---\ntitulo: "Provimento CNMP nº 1/2025"\n---\n**Art. 1º** Correição.\n'
    ),
}


class _FakeRepository:
    def __init__(self, blobs: dict[str, bytes]):
        self._blobs = blobs

    def clone(self) -> None:
        pass

    def head(self) -> str:
        return "a" * 40

    def list_tree(self, commit: str):
        for path, data in self._blobs.items():
            yield path, ContentStore.blob_hash(data)

    def read_blob(self, blob: str) -> bytes:
        raise AssertionError("cached content should be read from disk")


@pytest.fixture
def env(tmp_path: Path):
    settings = Settings(home=tmp_path, online=False)
    blobs = {path: text.encode("utf-8") for path, text in _SAMPLE_DOCS.items()}
    repository = _FakeRepository(blobs)
    IndexBuilder(settings, repository, PathParser()).build()

    store = ContentStore(settings, repository.head(), repository)
    for data in blobs.values():
        destination = store.path_for(ContentStore.blob_hash(data))
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)

    index = NormIndex(settings)
    references = ReferenceParser(current_year=2026)
    resolver = NormResolver(index, references)
    presenter = NormPresenter(settings.blob_base_url, index.commit)
    service = LegislationService(
        index, references, store, presenter, TextSearch(), settings.home, OnlineValidity(settings)
    )
    return resolver, service


def test_resolve_agency_from_reference(env):
    resolver, _ = env
    norm, _ = resolver.resolve("Res. TSE 23.610/2019")
    assert norm.path == "reguladores/tse/resolucoes/2019/resolucao-23610-2019-12-18.md"

    provimento, _ = resolver.resolve("Provimento CGE 1/2025")
    assert provimento.path == "reguladores/tse/provimentos/2025/provimento-1-2025.md"


def test_resolve_federal_still_outranks_state_with_year(env):
    resolver, _ = env
    norm, _ = resolver.resolve("8245/1991")
    assert norm.path == "federal/leis-ordinarias/1991/lei-8245-1991-10-18.md"


@pytest.mark.parametrize("reference", ["Res. 10/2020", "Res. 10", "Provimento 1/2025"])
def test_resolve_raises_on_cross_agency_collision(env, reference):
    resolver, _ = env
    with pytest.raises(QueryError, match="informe o órgão"):
        resolver.resolve(reference)


def test_find_norms_filters_by_agency_and_explicit_override(env):
    _, service = env
    by_agency = service.find_norms("Res. 10/2020", agency="BCB")
    assert [item["caminho"] for item in by_agency["resultados"]] == [
        "reguladores/bcb/resolucoes/2020/resolucao-10-2020.md"
    ]

    overridden = service.find_norms("Res. ANVISA 10/2020", agency="bcb")
    assert [item["caminho"] for item in overridden["resultados"]] == [
        "reguladores/bcb/resolucoes/2020/resolucao-10-2020.md"
    ]


def test_search_text_filters_by_agency(env):
    _, service = env
    response = service.search_text("propaganda", agency="TSE")
    assert [group["norma"]["caminho"] for group in response["resultados"]] == [
        "reguladores/tse/resolucoes/2019/resolucao-23610-2019-12-18.md"
    ]
