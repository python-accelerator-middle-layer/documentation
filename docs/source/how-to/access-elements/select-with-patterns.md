# Select Elements with Patterns

Use `[]` to select elements by name in an interactive session. It works on a control mode (`SR[...]`), on an accessor (`SR.magnet[...]`, `SR.diagnostic.bpm[...]`) and on an array (`SR.magnet.QForTune[...]`):

- an exact name returns **the element**,
- a pattern, a list or a slice returns **an array** typed after the selected elements (`MagnetArray`, `BPMArray`, ... or `ElementArray` for mixed types).

```python
from pyaml.accelerator import Accelerator
from pyaml_test_lattice import configurations

accelerator = Accelerator.load(configurations["pyaml/tango/pyaml-cs-oa/fodo_1gev_6d_pyaml-oa.yaml"])
SR = accelerator.design
```

## Exact Name

```python
SR["QF_001"]          # Quadrupole QF_001
SR.magnet["QF_001"]   # same element, searched among the magnets only
```

An unknown exact name raises an error.

## Wildcards

`*` matches any characters, `?` one character, `[...]` one character of a set or range and `[!...]` one character not in the set:

```python
SR["QF_00*"]                  # MagnetArray QF_001 ... QF_009
SR.magnet["Q?_001"]           # MagnetArray QF_001, QD_001
SR.diagnostic.bpm["BPM_00[1-3]"]  # BPMArray BPM_001, BPM_002, BPM_003
```

A pattern that matches nothing returns an empty array.

## Regular Expressions

Start the pattern with `re:`:

```python
SR["re:^Q[FD]_00[12]$"]   # MagnetArray QF_001, QD_001, QF_002, QD_002
```

## Several Patterns and Exclusions

A list selects the union of its entries. A `~` prefix excludes the matches of a pattern, alone or inside a list:

```python
SR[["QF_001", "QD_00*"]]                # QF_001 and QD_001 ... QD_009
SR.magnet["~QF*"]                       # every magnet except QF_*
SR.get_array("Cell1")["~BPM*"]          # Cell1 without its BPM
SR.magnet.QForTune[["QF*", "~QF_001"]]  # the QF of QForTune except QF_001
```

## Index and Slice

```python
SR[0]                       # first element of the configuration
SR[1:4]                     # array of the next three elements
SR.magnet.QForTune[-1]      # last magnet of QForTune
```

Indices follow the order of the configuration, which is not necessarily the order along the lattice.

## Field Selector

On an array, a `field:pattern` key selects the elements whose `get_<field>()` value matches the pattern, for example the name of the element in the lattice:

```python
SR.magnet.get_array()["lattice_names:QF_00*"]
```

## See Also

- [Combine and Filter Arrays](combine-filter-arrays.md)
- [Find What Is Configured](find-configured-elements.md) to search names without accessing the elements
