"""A compiled type for one standalone value, including a function result."""

from dataclasses import dataclass

from pytypehint.bridge import _field_of, _validate_cache
from pytypehint.contract import _Document, _slot, _VERSION
from pytypehint.shapes import NoneShape, Shape
from pytypehint.structure import _build_options, _data_shape, _decode_options, _encode_options
from pytypehint.utils import MISSING
from pytypehint.validation import check_options_value


@dataclass(frozen=True, eq=False)
class Value:
    shape: tuple[Shape, ...]

    def validate(self, value) -> None:
        """Check a live Python value, including all nested constraints."""
        check_options_value(self.shape, value)

    def encode(self, value):
        """Write the portable representation. Validate separately for untrusted values."""
        return _encode_options(self.shape, value, ())

    def decode(self, data):
        return _decode_options(self.shape, data)

    def build(self, data):
        _data_shape(self.shape, data)
        return _build_options(self.shape, data, ())

    def to_dict(self) -> dict:
        doc = _Document()
        return {"v": _VERSION, "kind": "value", "shape": _slot(self.shape, doc),
                "defs": {"structs": doc.structs, "enums": doc.enums}}


def type_of(hint) -> Value:
    """Compile a standalone hint using the same options and rules as a field."""
    if hint is None or hint is type(None):
        return Value((NoneShape(),))
    cache: dict = {}
    item = _field_of("value", hint, MISSING, cache)
    _validate_cache(cache)
    if any(atom is not None for atom in (item.label, item.description, item.optional_toggle)):
        raise TypeError("field metadata requires a named field")
    return Value(item.shape)
