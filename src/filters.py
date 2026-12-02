"""Busca e filtros da tabela."""


def list_regions(chocolates):
    regions = []
    for chocolate in chocolates:
        if chocolate["region"] not in regions:
            regions.append(chocolate["region"])
    regions.sort()
    return regions


def list_flavors(chocolates):
    flavors = set()
    for chocolate in chocolates:
        for flavor in chocolate["flavors"]:
            flavors.add(flavor)
    return sorted(flavors)


def search_by_name(chocolates, search):
    search = search.lower().strip()
    return [
        chocolate for chocolate in chocolates
        if search in chocolate["bar"].lower() or search in chocolate["maker"].lower()
    ]


def filter_by_region(chocolates, region):
    if region == "all":
        return chocolates
    return [chocolate for chocolate in chocolates if chocolate["region"] == region]


def filter_by_flavors(chocolates, flavors):
    """Funcionalidade extra: mantém só os chocolates que têm todos os sabores escolhidos."""
    selected_flavors = set(flavors)
    result = []
    for chocolate in chocolates:
        missing_flavors = selected_flavors - set(chocolate["flavors"])
        if not missing_flavors:
            result.append(chocolate)
    return result