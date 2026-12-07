"""Turns user references into indexed norms."""

from dataclasses import replace

from .. import messages
from ..catalog.index import NormIndex
from ..errors import QueryError
from ..models import Norm, NormQuery, Reference
from ..references.parser import ReferenceParser


class NormResolver:
    _AGENCY_SPHERES = frozenset({"reguladores", "jurisprudencia"})
    _RESOLVE_LIMIT = 50  # inspect enough rows to see distinct agencies when one agency has several entries per year

    def __init__(self, index: NormIndex, references: ReferenceParser):
        self._index = index
        self._references = references

    def _parse(self, text: str) -> Reference:
        reference = self._references.parse(text)
        if reference is None:
            raise QueryError(messages.UNKNOWN_REFERENCE.format(reference=text))
        return reference

    def query_for(
        self,
        reference: Reference | None = None,
        *,
        year: int | None = None,
        kind: str | None = None,
        sphere: str | None = None,
        state: str | None = None,
        city: str | None = None,
        agency: str | None = None,
    ) -> NormQuery:
        """Index query from a reference plus explicit filters, which take precedence."""
        base = reference or Reference()
        explicit_sphere = sphere or ("estaduais" if state else None)
        clear_agency = not agency and bool(state or (explicit_sphere and explicit_sphere not in self._AGENCY_SPHERES))
        query = NormQuery(
            number=base.number,
            years=base.years,
            kind=base.kind,
            sphere=base.sphere,
            agency=None if clear_agency else base.agency,
        )
        overrides = {
            "years": (int(year),) if year else None,
            "kind": self._references.kind_directory(kind),
            "state": state.upper() if state else None,
            "sphere": explicit_sphere,
            "city": city,
            "agency": self._references.agency_slug(agency),
        }
        return replace(query, **{field: value for field, value in overrides.items() if value})

    def find(
        self,
        text: str | None = None,
        number: str | int | None = None,
        *,
        year: int | None = None,
        kind: str | None = None,
        sphere: str | None = None,
        state: str | None = None,
        agency: str | None = None,
        limit: int = 10,
    ) -> tuple[list[Norm], Reference | None]:
        raw = text or (str(number) if number is not None else None)
        reference = self._parse(raw) if raw else None
        if reference and reference.path:
            return [self._by_path(reference.path)], reference
        query = self.query_for(reference, year=year, kind=kind, sphere=sphere, state=state, agency=agency)
        if not query.number:
            raise QueryError(messages.NUMBER_REQUIRED)
        norms = self._index.find(query, limit)
        if not norms and query.agency:
            norms = self._index.find_by_agency_token(query, limit)
        if not norms and query.sphere == "federal" and not (sphere or state or agency):
            norms = self._index.find(replace(query, sphere=None), limit)  # alias sphere is only a hint
        return norms, reference

    def resolve(
        self,
        text: str,
        *,
        year: int | None = None,
        kind: str | None = None,
        sphere: str | None = None,
        state: str | None = None,
        agency: str | None = None,
    ) -> tuple[Norm, Reference]:
        """The single norm a reference points to; fails when it is unknown or ambiguous."""
        if not text or not str(text).strip():
            raise QueryError(messages.NORM_REQUIRED)
        norms, reference = self.find(
            str(text),
            year=year,
            kind=kind,
            sphere=sphere,
            state=state,
            agency=agency,
            limit=self._RESOLVE_LIMIT,
        )
        if not norms:
            raise QueryError(messages.NORM_NOT_FOUND.format(reference=text))
        has_year = bool(year or reference.years)
        if self._is_ambiguous(norms, reference, has_year=has_year):
            raise self._ambiguity_error(text, norms, has_year=has_year)
        return norms[0], reference

    def _by_path(self, path: str) -> Norm:
        norm = self._index.by_path(path)
        if norm is None:
            raise QueryError(messages.PATH_NOT_INDEXED.format(path=path))
        return norm

    @staticmethod
    def _tied_norms(norms: list[Norm]) -> list[Norm]:
        """Norms sharing the top result's (sphere, kind, state) bucket."""
        first = norms[0]
        bucket = (first.sphere, first.kind, first.state)
        return [norm for norm in norms if (norm.sphere, norm.kind, norm.state) == bucket]

    @classmethod
    def _is_ambiguous(cls, norms: list[Norm], reference: Reference, *, has_year: bool) -> bool:
        """True when top matches tie in rank and cannot be told apart without year or agency."""
        if len(norms) < 2 or reference.path:
            return False
        tied = cls._tied_norms(norms)
        if len(tied) < 2:
            return False
        if not has_year:
            return True
        return len({norm.agency for norm in tied if norm.agency}) > 1

    @classmethod
    def _ambiguity_error(cls, text: str, norms: list[Norm], *, has_year: bool) -> QueryError:
        tied = cls._tied_norms(norms)
        options = "; ".join(norm.path for norm in tied[:6])
        agencies = list(dict.fromkeys(norm.agency for norm in tied if norm.agency))
        years = {norm.year for norm in tied if norm.year}
        if len(agencies) > 1 and (has_year or len(years) <= 1):
            return QueryError(
                messages.AMBIGUOUS_AGENCY.format(reference=text, agencies=", ".join(agencies[:6]), options=options)
            )
        example = "/".join(str(part) for part in (tied[0].number, tied[0].year) if part)
        return QueryError(messages.AMBIGUOUS_REFERENCE.format(reference=text, example=example, options=options))
