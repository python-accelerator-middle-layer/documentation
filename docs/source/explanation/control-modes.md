# Control Modes

A control mode is one way of accessing the accelerator. PyAML is built so the interface is exactly the same in every control mode. The following requirements guide the design:

- Core interactions work identically in all control modes.
- All configured control modes are available at all times, and can be used at the same time in one script.
- All control modes are defined in the configuration.
- Standard measurements and high-level applications behave in a similar way in every control mode.

## Available Control Modes

Two kinds of control modes are implemented today. Each mode is given a `name` which is used to access the mode. The name can be freely chosen but some standardized names are defined which should not be used for other modes.

**ControlSystem**
: Access to the accelerator through a control system. The values are read from and written to the control system through control-system bindings such as `tango-pyaml` or `pyaml-cs-oa`. The control system can be the real machine or a *virtual accelerator*, i.e. a simulation exposed through the same control-system interface as the real machine.

  Standardized names:
  - `live`: the real machine,
  - `virtual`: a [virtual accelerator](../glossary.md) exposed through a control system, so that it can be used next to `live` in the same configuration.

**Simulator**
: Access to a simulation of the accelerator. Values are read from and written to a [pyAT](https://atcollab.github.io/at/p/index.html) lattice. Diagnostics such as BPMs and tune monitors return the values computed by the simulator. No control system is needed.

  Standardized names:
  - `design`: the design lattice of the machine,
  - `model`: the simulator used by applications as the model of the machine, which can differ from the design (for example for another operation mode or a lattice fitted on measurements). It is independent from `design`,
  - `errors`: a lattice including errors, for example to prepare simulated commissioning.

The modes are declared in the configuration: control systems in `controls` and simulators in `simulators`. For example:

```yaml
class: pyaml.accelerator.Accelerator
facility: my_facility
machine: storage_ring
energy: 1.0e9
simulators:
  - class: pyaml.lattice.simulator.Simulator
    name: design
    lattice: $path(sr_lattice.json)
controls:
  - class: pyaml_cs_oa.controlsystem.OphydAsyncControlSystem
    name: live
    catalog: $include(catalog.yaml)
devices:
  # ... magnets, BPMs, tuning tools
```

After loading the accelerator into an object called `accelerator`. The modes are accessed using:

```python
accelerator.design  # The simulator
accelerator.live    # The controlSystem
```

The standardized names are properties of the accelerator, so they are always available (with tab completion), and return `None` when the mode is not configured. Applications that are shared between facilities can rely on them, for example an application can compare `accelerator.live` and `accelerator.virtual` when both are configured.

Several simulators or control systems can be defined, as long as they have different names. A mode with another name, for example a simulator named `low_alpha`, is accessed in the same way with `accelerator.low_alpha`. All configured modes are listed by `accelerator.modes()`, and separately by `accelerator.controls()` and `accelerator.simulators()`.

## Using Control Modes

Since every mode exposes the same elements, arrays and tools, a script can be written once and run in any mode:

```python
def correct_tune(sr):
    sr.tool.tune.set([0.2, 0.3])

correct_tune(accelerator.design)  # Try it on the simulator first
correct_tune(accelerator.live)    # Then run it on the machine
```

A common pattern is to select the mode once at the top of a script:

```python
SR = accelerator.design   # Change to accelerator.live to act on the machine
```

Different modes can also be used side by side, for example to compare the measured orbit with the simulated one:

```python
delta = (
    accelerator.live.diagnostic.bpm.get_array("BPM").position.get()
    - accelerator.design.diagnostic.bpm.get_array("BPM").position.get()
)
```

or to copy the corrector settings of the machine into the model:

```python
hcorr = accelerator.live.magnet.get_array("HCorr").strength.get()
accelerator.design.magnet.get_array("HCorr").strength.set(hcorr)
```

## Planned Control Modes

```{admonition} Planned, not implemented yet
:class: note

The following control modes are described in the pyAML specification. They are part of the long-term plan and are **not available yet**.
```

**Errors / commissioning simulations**
: Simulators with lattices containing errors used to run simulated commissioning of a machine.

**Shadow (digital shadow)**
: A simulator that follows the real machine: settings read from the control system are applied to the model which then computes the expected optics and diagnostics. Writing is forbidden in this mode.

**Archive**
: A simulator loaded with machine settings from an archiving system at a given timestamp to reproduce and investigate a past situation.
