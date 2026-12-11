# Arrays

An array is a named group of elements, for example all the BPMs of the machine or the quadrupoles used for tune correction. Arrays let you read or set many elements in one call, and they are how tuning tools know which elements to act on.

## What Is an Array

Arrays are declared once in the configuration and, like the elements, exist in every [control mode](control-modes.md): `accelerator.live` and `accelerator.design` each have their own `QForTune` array, with the same elements, connected to their own backend.

An element can belong to several arrays. The quadrupole `QF_001` is in the array `QForTune` (the quadrupoles used for tune correction) and in the array `Cell1` (all the elements of the first cell).

## Declaring Arrays

Arrays are declared in the `arrays` section of the configuration. Each array has a `class`, a `name` and the list of its `elements`. For example, different types of arrays can be defined as:

```yaml
arrays:
  - class: pyaml.arrays.magnet.Magnet
    name: QForTune
    elements: [QF_001, QF_002, ..., QD_016]
  - class: pyaml.arrays.bpm.BPM
    name: BPM
    elements: [BPM_001, BPM_002, ..., BPM_016]
  - class: pyaml.arrays.element.Element
    name: Cell1
    elements: [QF_001, SF_001, QD_001, SD_001, BPM_001, COR_001]
```

The `elements` list accepts the same patterns as the [`[]` selection](../how-to/access-elements/select-with-patterns.md): exact names, wildcards (`QF_00*`), regular expressions (`re:` prefix) and exclusions (`~` prefix):

```yaml
  - class: pyaml.arrays.magnet.Magnet
    name: MyQuads
    elements: [QF_00*, "QD_00[12]", "~QF_001"]   # QF_002 ... QF_009, QD_001, QD_002
```

The elements are kept in the order of the list, which is not necessarily the order along the lattice. An unknown exact name or an element listed twice raises an error when the configuration is loaded. A pattern that matches nothing adds no element.

## Array Classes

The class of the array sets which elements it can contain and which attributes it has:

| Configuration class | Python class | Contains | Attributes |
| --- | --- | --- | --- |
| `pyaml.arrays.magnet.Magnet` | `MagnetArray` | magnets | `strength`, `hardware` |
| `pyaml.arrays.bpm.BPM` | `BPMArray` | BPMs | `position`, `h`, `v`, `offset`, `tilt` |
| `pyaml.arrays.cfm_magnet.CombinedFunctionMagnet` | `CombinedFunctionMagnetArray` | [combined-function magnets](magnets.md#combined-function-magnets) | `strength`, `hardware`, with one value per multipole, magnet after magnet |
| `pyaml.arrays.element.Element` | `ElementArray` | any element, for example all the elements of one cell | none in common |

A family of [magnets powered in series](magnets.md#magnets-in-series) (a serialized magnet) listed in a magnet array counts as one magnet: its members are not added to the array, and one of its members cannot be excluded alone, since they are all driven by the same power supply.

## Reading and Setting an Array

An array has the same attributes as its elements. `get()` returns one value per element, as a numpy array, and `set()` takes one value per element:

```python
quads = accelerator.design.magnet.get_array("QForTune")
k = quads.strength.get()          # 32 values, one per quadrupole
quads.strength.set(k * 1.001)

bpms = accelerator.design.diagnostic.bpm.get_array("BPM")
bpms.position.get()               # shape (16, 2): horizontal and vertical position of each BPM
bpms.h.get()                      # shape (16,): horizontal positions only
```

When the backend supports it, the requests to the elements of an array are grouped.

The values are in the same [units](units.md) as for one element.

## Arrays and Tuning Tools

Tuning tools refer to the elements they use through the name of an array. For example, the tune correction of the test lattice is configured with:

```yaml
  - class: pyaml.tuning_tools.tune.Tune
    name: DEFAULT_TUNE_CORRECTION
    quad_array_name: QForTune
    betatron_tune_name: BETATRON_TUNE
```

## Arrays Are Python Lists

An array is also a Python list of elements. It has a length, can be indexed, sliced and iterated over, and gives the names of its elements:

```python
quads = accelerator.design.magnet.get_array("QForTune")
quads.get_name()      # 'QForTune'
len(quads)            # 32
quads[0]              # the Quadrupole QF_001
quads.names()[:3]     # ['QF_001', 'QF_002', 'QF_003']

for quad in quads[:3]:
    print(quad.get_name(), quad.strength.get())
```

## Arrays Created on the Fly

New arrays can be created in Python, without declaring them in the configuration, by selecting elements with `[]`, by combining arrays with `&`, `|` and `-`, or by filtering them with `of_type()`:

```python
SR = accelerator.design
cell1 = SR.get_array("Cell1")

SR["QF_00*"]                      # MagnetArray QF_001 ... QF_009
cell1 & SR.magnet.QForTune        # MagnetArray QF_001, QD_001
cell1 - SR.magnet.get_array()     # ElementArray BPM_001, COR_001
```

These arrays have no name. Their class is chosen from their elements: a `MagnetArray` if they are all magnets, a `BPMArray` if they are all BPMs, an `ElementArray` otherwise. They can be used like configured arrays, but tuning tools only use configured arrays, since they refer to them by name.

See [Select Elements with Patterns](../how-to/access-elements/select-with-patterns.md) and [Combine and Filter Arrays](../how-to/access-elements/combine-filter-arrays.md).

## See Also

- Tutorial [Find and Access Elements](../tutorials/functionality/02_find_and_access_elements.rst)
- [Get an Element or an Array](../how-to/access-elements/get-element-or-array.md)
