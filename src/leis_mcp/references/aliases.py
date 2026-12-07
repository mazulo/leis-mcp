"""How users name norm kinds and well-known laws. Keys are already normalized (lowercase, no accents)."""

# User wording for a kind of norm -> directory name in the source repository.
KIND_ALIASES: dict[str, str] = {
    "lei complementar": "leis-complementares",
    "lc": "leis-complementares",
    "lcp": "leis-complementares",
    "decreto-lei": "decretos-lei",
    "decreto lei": "decretos-lei",
    "dl": "decretos-lei",
    "del": "decretos-lei",
    "lei delegada": "leis-delegadas",
    "lei ordinaria": "leis-ordinarias",
    "lei": "leis-ordinarias",
    "decreto legislativo": "decretos-legislativos",
    "dlg": "decretos-legislativos",
    "decreto": "decretos",
    "dec": "decretos",
    "medida provisoria": "medidas-provisorias",
    "mpv": "medidas-provisorias",
    "mp": "medidas-provisorias",
    "emenda constitucional": "emendas-constitucionais",
    "emc": "emendas-constitucionais",
    "ec": "emendas-constitucionais",
    "resolucao": "resolucoes",
    "res": "resolucoes",
    "provimento": "provimentos",
    "prv": "provimentos",
    "portaria": "portarias",
}

# Norm kinds that belong to regulators or courts; legislative kinds never carry an agency.
AGENCY_KINDS: frozenset[str] = frozenset({"resolucoes", "provimentos", "portarias"})

# Canonical agency slugs recognized in free-text references (acronyms and multi-word slugs that do not
# collide with common Portuguese nouns). Plain-noun slugs like "cultura" or "defesa" still work via `orgao`.
_AGENCY_SLUGS: tuple[str, ...] = (
    "agu", "ana", "anac", "anatel", "ancine", "aneel", "anm", "anp", "ans", "antaq", "antt", "anvisa",
    "atos-do-poder-executivo", "bcb", "bndes", "cade", "capes", "carf", "cfc", "cgu", "cne", "cnmp", "cns",
    "coaf", "conama", "confaz", "conselhos-profissionais", "contran", "cvm", "dpu", "editais-e-avisos",
    "entidades-de-fiscalizacao-dos-profission", "ibama", "icmbio", "igualdade-racial", "inep", "inmetro",
    "inss", "iphan", "mapa", "mcti", "mda", "mdh", "mdic", "mds", "mec", "ministerio-da-cidadania",
    "ministerio-da-economia", "ministerio-da-industria-comercio-exterio", "ministerio-da-infraestrutura",
    "ministerio-da-mulher-da-familia-e-dos-di", "ministerio-da-seguranca-publica",
    "ministerio-do-desenvolvimento-regional", "ministerio-extraordinario-da-seguranca-p", "mj", "mma", "mme",
    "mpi", "mpu", "mre", "ms", "mte", "outros-tribunais", "pgfn", "poder-judiciario", "poder-legislativo",
    "portos-aeroportos", "previc", "rfb", "secretaria-especial-da-cultura", "senatran", "sfb", "sprev",
    "stf", "stj", "stm", "stn", "susep", "tcu", "tnu", "trf4", "tse", "tst",
)  # fmt: skip

# User wording for an agency or court -> directory slug in the source repository.
AGENCY_ALIASES: dict[str, str] = {
    **{slug: slug for slug in _AGENCY_SLUGS},
    "cge": "tse",
    "cge/tse": "tse",
    "cge-tse": "tse",
    "tse/cge": "tse",
    "tse-cge": "tse",
    "bacen": "bcb",
    "banco central": "bcb",
    "receita federal": "rfb",
    "poder judiciario": "poder-judiciario",
    "poder legislativo": "poder-legislativo",
}

# (path, block) -> aliases
CONSTITUTION_ALIASES: dict[tuple[str, str | None], tuple[str, ...]] = {
    ("constituicao.md", None): ("constituicao", "constituicao federal", "cf", "cf/88", "cf88", "crfb"),
    ("constituicao.md", "transitorias"): ("adct",),
}

# (kind directory, number, year) -> aliases, all federal
FEDERAL_LAW_ALIASES: dict[tuple[str, str, int], tuple[str, ...]] = {
    ("leis-ordinarias", "10406", 2002): ("codigo civil", "cc", "cc/2002"),
    ("leis-ordinarias", "13105", 2015): ("codigo de processo civil", "cpc"),
    ("decretos-lei", "2848", 1940): ("codigo penal", "cp"),
    ("decretos-lei", "3689", 1941): ("codigo de processo penal", "cpp"),
    ("decretos-lei", "5452", 1943): ("clt", "consolidacao das leis do trabalho"),
    ("leis-ordinarias", "8078", 1990): ("cdc", "codigo de defesa do consumidor"),
    ("leis-ordinarias", "8245", 1991): ("lei do inquilinato", "inquilinato", "lei de locacoes"),
    ("leis-ordinarias", "9099", 1995): ("lei dos juizados especiais", "lei dos juizados", "juizados especiais"),
    ("leis-ordinarias", "10259", 2001): ("lei dos juizados especiais federais",),
    ("leis-ordinarias", "5172", 1966): ("ctn", "codigo tributario nacional"),
    ("leis-ordinarias", "8069", 1990): ("eca", "estatuto da crianca e do adolescente"),
    ("leis-ordinarias", "10741", 2003): ("estatuto do idoso", "estatuto da pessoa idosa"),
    ("leis-ordinarias", "13709", 2018): ("lgpd", "lei geral de protecao de dados"),
    ("leis-ordinarias", "12965", 2014): ("marco civil da internet",),
    ("leis-ordinarias", "11340", 2006): ("lei maria da penha", "maria da penha"),
    ("leis-ordinarias", "14133", 2021): ("nova lei de licitacoes", "lei de licitacoes"),
    ("leis-ordinarias", "8429", 1992): ("lei de improbidade administrativa",),
    ("leis-ordinarias", "9503", 1997): ("codigo de transito brasileiro", "ctb"),
    ("leis-ordinarias", "11343", 2006): ("lei de drogas",),
    ("leis-ordinarias", "7210", 1984): ("lei de execucao penal", "lep"),
    ("leis-ordinarias", "11101", 2005): ("lei de falencias",),
    ("decretos-lei", "4657", 1942): ("lindb", "lei de introducao as normas do direito brasileiro"),
    ("leis-ordinarias", "8906", 1994): ("estatuto da oab",),
    ("leis-ordinarias", "12016", 2009): ("lei do mandado de seguranca",),
    ("leis-ordinarias", "7347", 1985): ("lei da acao civil publica",),
    ("leis-ordinarias", "10257", 2001): ("estatuto da cidade",),
    ("leis-ordinarias", "12651", 2012): ("codigo florestal",),
    ("leis-ordinarias", "12527", 2011): ("lei de acesso a informacao", "lai"),
    ("leis-complementares", "101", 2000): ("lei de responsabilidade fiscal", "lrf"),
    ("leis-complementares", "123", 2006): ("estatuto da microempresa", "simples nacional"),
    ("leis-ordinarias", "12846", 2013): ("lei anticorrupcao",),
    ("leis-ordinarias", "9307", 1996): ("lei de arbitragem",),
    ("leis-ordinarias", "10826", 2003): ("estatuto do desarmamento",),
    ("leis-ordinarias", "13146", 2015): ("estatuto da pessoa com deficiencia", "lbi"),
    ("leis-ordinarias", "4737", 1965): ("codigo eleitoral",),
    ("leis-ordinarias", "9504", 1997): ("lei das eleicoes",),
    ("leis-ordinarias", "9096", 1995): ("lei dos partidos politicos", "lei dos partidos"),
    ("leis-complementares", "64", 1990): ("lei das inelegibilidades", "lei de inelegibilidade"),
    ("leis-ordinarias", "13869", 2019): ("lei de abuso de autoridade",),
}
