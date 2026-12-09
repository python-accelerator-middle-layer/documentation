# Combine and Filter Arrays

Build a new array from existing ones with set operations, or keep only the elements of a given type. The result is typed after its elements: `MagnetArray` if they are all magnets, `BPMArray` if they are all BPMs, `ElementArray` otherwise.

```python
from pyaml.accelerator import Accelerator
from pyaml_test_lattice import configurations

accelerator = Accelerator.load(configurations["pyaml/tango/pyaml-cs-oa/fodo_1gev_6d_pyaml-oa.yaml"])
SR = accelerator.design
cell1 = SR.get_array("Cell1")   # QF_001, SF_001, QD_001, SD_001, BPM_001, COR_001
```

## Set Operations

| Operator | Result |
| --- | --- |
| `a & b` | elements in both arrays |
| `a \| b` | elements in either array, without duplicates |
| `a + b` | same as `a \| b` |
| `a - b` | elements of `a` that are not in `b` |

```python
cell1 & SR.magnet.QForTune             # MagnetArray QF_001, QD_001
SR.magnet["QF*"] | SR.magnet["QD*"]    # MagnetArray of the 32 quadrupoles
cell1 - SR.magnet.get_array()          # ElementArray BPM_001, COR_001
```

## Filter by Type

```python
from pyaml.magnet.magnet import Magnet
from pyaml.diagnostics.bpm import BPM

cell1.of_type(Magnet)        # MagnetArray QF_001, SF_001, QD_001, SD_001
cell1.exclude_type(Magnet)   # ElementArray BPM_001, COR_001
cell1.of_type(BPM)           # BPMArray BPM_001
```

`mask_by_type()` returns a list of booleans, one per element, which can be used with `&` and `-`:

```python
mask = cell1.mask_by_type(BPM)   # [False, False, False, False, True, False]
cell1 & mask                     # BPMArray BPM_001
cell1 - mask                     # ElementArray without BPM_001
```

## Use the Result

The new array has the same attributes as a configured array of the same type, for example to read the strengths of the quadrupoles of the first cell:

```python
(cell1 & SR.magnet.QForTune).strength.get()
```
