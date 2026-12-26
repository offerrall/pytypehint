from dataclasses import dataclass
from datetime import datetime, date, timezone, timedelta
import json
from typing import Annotated, Any

import pytest

from pytypehint import Min, SchemaValueError, SchemaTypeError, type_of, immutable


@immutable
class Event:
    at: datetime
    count: Annotated[int, Min(0)]


@pytest.mark.parametrize("when", [datetime(2025, 1, 3), datetime(2025, 2, 1, 3, 4, 5, 123456, timezone.utc),
                                  datetime(2025, 2, 1, tzinfo=timezone(-timedelta(hours=3, minutes=30)))])
def test_root_and_nested(when):
    schema = type_of(tuple[Event, ...])
    rows = (Event(at=when, count=0),)
    schema.validate(rows)
    wire = json.loads(json.dumps(schema.encode(rows)))
    assert wire[0]["at"] == when.isoformat()
    assert schema.build(schema.decode(wire)) == rows
    assert "datetime" in json.dumps(schema.to_dict())


@pytest.mark.parametrize("hint, value", [(None, None), (type(None), None), (int | float, 3),
                                         (str | datetime, datetime(2020, 1, 1)), (list[int], []),
                                         (tuple[int, str], (42, "ok")), (date, date(2000, 1, 1))])
def test_round_trip(hint, value):
    schema = type_of(hint)
    schema.validate(value)
    assert schema.build(schema.decode(schema.encode(value))) == value


def test_checks():
    @dataclass
    class Item:
        count: Annotated[int, Min(0)]
    with pytest.raises(SchemaValueError) as error:
        type_of(list[Item]).validate([Item(-1)])
    assert error.value.path == (0, "count")
    with pytest.raises(SchemaTypeError):
        type_of(int).validate(True)
    with pytest.raises(TypeError):
        type_of(Any)


def test_iso_grammar():
    schema = type_of(datetime)
    assert schema.decode("2025-01-02T03:04:05Z").tzinfo == timezone.utc
    for bad in ("2025-01-02", "2025-13-02T03:04:05", "2025-01-02T03:04:05.1234567", "2025-01-02T03:04:05+00:60"):
        with pytest.raises(SchemaTypeError):
            schema.build(schema.decode(bad))
    with pytest.raises(SchemaValueError):
        schema.validate(datetime.now(timezone(timedelta(seconds=30))))
