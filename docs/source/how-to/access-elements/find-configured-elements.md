# Find What Is Configured

Use the yellow pages of the accelerator to find the arrays, tools, diagnostics and element names available in a configuration, without reading the configuration file.

```python
from pyaml.accelerator import Accelerator
from pyaml_test_lattice import configurations

accelerator = Accelerator.load(configurations["pyaml/tango/pyaml-cs-oa/fodo_1gev_6d_pyaml-oa.yaml"])
yp = accelerator.yellow_pages
```

## Get an Overview

Print the yellow pages to see the control modes and every array, tool and diagnostic, grouped by type, with the code to access them:

```python
print(yp)
```

```text
Controls:
    live
    .

Simulators:
    design
    .

Use <mode> from Controls or Simulators and <name> from the relevant group.

diagnostic.bpm:
    Access: accelerator.<mode>.diagnostic.bpm.get_array("<name>")
    BPM                   (pyaml.arrays.bpm_array)                size=16
    .

magnet:
    Access: accelerator.<mode>.magnet.get_array("<name>")
    HCorr                 (pyaml.arrays.magnet_array)             size=16
    VCorr                 (pyaml.arrays.magnet_array)             size=16
    QForTune              (pyaml.arrays.magnet_array)             size=32
    .

Named element arrays:
    Access: accelerator.<mode>.get_array("<name>")
    Cell1                 (pyaml.arrays.element_array)            size=6
    Cell2                 (pyaml.arrays.element_array)            size=6
    ...
    Cell16                (pyaml.arrays.element_array)            size=6
    .

tool:
    Access: accelerator.<mode>.tool.get("<name>")
    DEFAULT_TUNE_CORRECTION (pyaml.tuning_tools.tune)
    DEFAULT_TUNE_RESPONSE_MATRIX (pyaml.tuning_tools.tune_response_matrix)
    CHROMATICITY_MONITOR (pyaml.tuning_tools.chromaticity_monitor)
    ...
    .

diagnostic:
    Access: accelerator.<mode>.diagnostic.get("<name>")
    BETATRON_TUNE (pyaml.diagnostics.tune_monitor)
    .
```

## List the Entries of a Category

```python
yp.categories()        # ['Arrays', 'Tools', 'Diagnostics']
yp.keys("Arrays")      # ['BPM', 'HCorr', 'VCorr', 'QForTune', 'Cell1', ...]
yp.keys("Tools")       # ['DEFAULT_TUNE_CORRECTION', 'DEFAULT_TUNE_RESPONSE_MATRIX', ...]
yp.keys("Diagnostics") # ['BETATRON_TUNE']
```

## Check an Entry

`has()` tells whether an entry exists, and `availability()` in which control modes it can be used:

```python
yp.has("QForTune")                         # True
yp.availability("DEFAULT_TUNE_CORRECTION") # {'live', 'design'}
```

An entry accessed as an attribute gives its object in each control mode:

```python
yp.QForTune["design"]   # the MagnetArray QForTune of the design mode
```

## Search Element Names

Index the yellow pages with an array name, a wildcard or a regular expression (`re:` prefix) to get the matching element names:

```python
yp["Cell1"]                  # ['QF_001', 'SF_001', 'QD_001', 'SD_001', 'BPM_001', 'COR_001']
yp["BPM_00[1-3]"]            # ['BPM_001', 'BPM_002', 'BPM_003']
yp["re:^(QF|QD)_01[0-2]$"]   # ['QF_010', 'QF_011', 'QF_012', 'QD_010', ...]
```

`get()` does the same search, restricted to one control mode with `mode`:

```python
yp.get("COR_00*", mode="design")   # ['COR_001.hcorrector', 'COR_002.hcorrector', ...]
```

## See Also

- Tutorial [Find and Access Elements](../../tutorials/functionality/02_find_and_access_elements.rst)
