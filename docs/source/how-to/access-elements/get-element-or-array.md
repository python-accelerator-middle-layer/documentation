# Get an Element or an Array

Access an element or an array of a control mode by its name. The same rule applies everywhere in pyAML:

- `get(name)` returns **one element** and raises an error if the name is unknown,
- `get_array(name)` returns **an array** declared in the configuration, and `get_array()` without a name returns all the elements.

```python
from pyaml.accelerator import Accelerator
from pyaml_test_lattice import configurations

accelerator = Accelerator.load(configurations["pyaml/tango/pyaml-cs-oa/fodo_1gev_6d_pyaml-oa.yaml"])
SR = accelerator.design   # or accelerator.live
```

## From the Accessor

Each type of element has one accessor, which returns typed objects:

| Accessor | `get(name)` | `get_array(name)` |
| --- | --- | --- |
| `SR.magnet` | `Magnet` | `MagnetArray` |
| `SR.combined_function_magnet` | [`CombinedFunctionMagnet`](../../explanation/magnets.md#combined-function-magnets) | `CombinedFunctionMagnetArray` |
| `SR.serialized_magnet` | [`SerializedMagnets`](../../explanation/magnets.md#magnets-in-series) | `MagnetArray` |
| `SR.diagnostic.bpm` | `BPM` | `BPMArray` |
| `SR.diagnostic` | diagnostic (for example `BetatronTuneMonitor`) | `get_array()`: `ElementArray` of all diagnostics |
| `SR.tool` | tuning tool (for example `Tune`) | `get_array()`: `ElementArray` of all tools |
| `SR.rf` | `RFPlant` | `get_array()`: `ElementArray` of all RF plants |

`SR.diagnostic`, `SR.tool` and `SR.rf` have no configured arrays, so their `get_array()` takes no name.

```python
quad = SR.magnet.get("QF_001")
quads = SR.magnet.get_array("QForTune")
bpms = SR.diagnostic.bpm.get_array("BPM")
all_magnets = SR.magnet.get_array()
chroma = SR.tool.get("CHROMATICITY_MONITOR")
rf = SR.rf.get("RF")
```

A configured array is also an attribute of its accessor, which allows tab completion:

```python
quads = SR.magnet.QForTune
bpms = SR.diagnostic.bpm.BPM
```

## From the Control Mode

The control mode has the same methods for any element and any array. Use it for arrays that mix several types of elements:

```python
bpm = SR.get("BPM_001")
cell1 = SR.get_array("Cell1")   # ElementArray with magnets, a BPM and a corrector
```

## Default Name

The objects with a default name in the configuration are also attributes of their accessor:

| Attribute | Default name |
| --- | --- |
| `SR.tool.tune` | `DEFAULT_TUNE_CORRECTION` |
| `SR.tool.trm` | `DEFAULT_TUNE_RESPONSE_MATRIX` |
| `SR.tool.chromaticity` | `DEFAULT_CHROMATICITY_CORRECTION` |
| `SR.tool.crm` | `DEFAULT_CHROMATICITY_RESPONSE_MATRIX` |
| `SR.tool.orbit` | `DEFAULT_ORBIT_CORRECTION` |
| `SR.tool.orm` | `DEFAULT_ORBIT_RESPONSE_MATRIX` |
| `SR.tool.dispersion` | `DEFAULT_DISPERSION` |
| `SR.diagnostic.betatron_tune` | `BETATRON_TUNE` |
| `SR.rf.frequency`, `SR.rf.voltage` | `DEFAULT_RF_PLANT` |

## See Also

- [Select Elements with Patterns](select-with-patterns.md) for the `[]` shortcut
- Tutorial [Find and Access Elements](../../tutorials/functionality/02_find_and_access_elements.rst)
