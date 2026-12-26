# Types and API

Validation requires exact types: `float` rejects `int`, `int` rejects `bool`,
and subclasses are rejected. [Decode](decode.md) restores portable representations
before validation when needed.

| Hint | Compiled shape |
|---|---|
| `int`, `float`, `str`, `bool` | `Int`, `Float`, `Str`, `Bool` |
| `datetime.datetime` | `DateTime` |
| `datetime.date`, `datetime.time` | `Date`, `Time` |
| Enum subclass | `EnumShape` |
| `None` in a union | `NoneShape` |
| `list[X]` | `List` |
| `tuple[X, Y]`, `tuple[X, ...]`, `tuple[()]` | `Tuple` |
| Dataclass | `Struct` |
| Union | Ordered tuple of shapes |
| `Literal[...]` | `Int` or `Str` with `Choices` |

Floats must be finite; times must be naive with whole-second precision. Enums
require exact members. `Literal` values must be uniformly `int` or `str`.
Use `Annotated[float, Choices(values=(0.5, 1.0))]` for float choices.

Lists, tuples and dataclasses support nesting, recursion and unions. Dataclass
input uses dictionaries; `build` constructs instances. Bare `None`, `list[None]`
and tuple slots containing only `None` are rejected; `list[int | None]` is valid.

```python
mixed: list[str | int]         # accepts ["a", 1]
either: list[str] | list[int]  # needs {"$type": "list[str]", "$value": ["a"]}
```

Union options retain declaration order. Put type constraints on the option:
`Annotated[int, Min(0)] | str`. Field notation such as `Label` belongs on the
outer field. See [atoms](atoms.md), [tuples](tuples.md) and
[limits](limits.md).

## Standalone values

`type_of(T)` compiles a standalone value, including a return type. It supports
the same hints as a field and also accepts `None` on its own. Use
`schema.validate(value)` to check a live Python value, `schema.encode(value)`
to write it, and `schema.build(schema.decode(data))` to read portable data.
The document from `to_dict()` has kind `value`, a root `shape` and shared `defs`.

A datetime carries wall time, up to six fractional digits and an optional UTC
offset in whole minutes. ISO text requires T and seconds. Z means UTC.
A named timezone becomes its numeric offset. Zone identity and fold are not stored.
No local timezone conversion occurs. Bounds and choices for datetime are unsupported.

## Public API

Everything public is exported from `pytypehint`:

- `type_of`, `Value`, `DateTime`,
- `struct_of`, `signature_of`, `immutable`;
- `Struct`, `Field`, `Signature`;
- `SchemaTypeError`, `SchemaValueError`;
- `Shape`, `Int`, `Float`, `Str`, `Bool`, `Date`, `Time`, `List`, `Tuple`,
  `NoneShape`, `EnumShape`;
- `Min`, `Max`, `Choices`, `MultipleOf`, `Pattern`, `FileHint`;
- `Label`, `Description`, `Placeholder`, `Step`, `Slider`, `IsPassword`, `Rows`,
  `Extra`, `OptionalToggle`;
- `MISSING`.

`Struct` and `Signature` expose the [five operations](overview.md#the-five-operations):
`.build(data)`, `.resolve(data)`, `.decode(data)`, `.encode(value)` and `.to_dict()`.
`Struct.fields` and `Signature.params` contain `Field` objects; `Field.shape`
contains the available shapes, and `Field.default` is `MISSING` when no default
exists. `Shape.option_id()` gives the discriminator identity.
`Struct`, `Field` and `Signature` compare by identity; compile once and reuse.

`@immutable` creates deeply immutable, automatically validated dataclasses with a
restricted field vocabulary. See [Immutable models](immutable.md).
