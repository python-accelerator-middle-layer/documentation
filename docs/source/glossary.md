# Glossary

Terms used throughout the pyAML documentation.

Accelerator
: The top-level pyAML object describing one machine (a storage ring, a booster, a transfer line, ...). It holds all the control modes, arrays and devices.

Control mode
: One way of accessing the accelerator, for example `live` (the real machine) or `design` (a simulation). All control modes offer the same interface. See [Control Modes](./explanation/control-modes.md).

Element
: A single object of the accelerator that can be read or set: a magnet, a BPM, an RF plant, a tune monitor, ...

Array
: A named group of elements, for example all BPMs or all the quadrupoles used for tune correction, that can be read or set in one call. See [Arrays](./explanation/arrays.md).

Magnet model
: The object of a magnet which converts its `hardware` value (the current of its power supply) into its `strength` (the integrated strength of the multipole), using a calibration factor or an excitation curve and the beam energy. See [Magnet Models](./explanation/magnet-models.md).

Combined-function magnet
: A magnet of the lattice with several multipoles (for example a sextupole with corrector coils) whose currents are converted together. Each multipole is also available as a *virtual magnet*. See [Magnets](./explanation/magnets.md#combined-function-magnets).

Serialized magnets
: Several magnets of the lattice powered in series by one power supply, declared as one family with a single degree of freedom. See [Magnets](./explanation/magnets.md#magnets-in-series).

Tuning tool
: A high-level measurement or correction tool (tune correction, orbit correction, response matrix measurement, ...) configured like any other device.

Backend
: The system that a control mode talks to: a control system (through control-system bindings such as `tango-pyaml` or `pyaml-cs-oa`) or a simulation code (`pyAT`).

Catalog
: The backend-specific description of how a key used in the configuration maps to a signal of the control system. See [Control System Catalogs](./explanation/catalog.md).

Units
: pyAML reads and writes values in SI units (energy in eV) in every control mode, and converts the values of the control system from their own units. See [Units](./explanation/units.md).

Virtual accelerator
: A simulated machine exposed through a real control system (for example TANGO devices backed by a simulation), so that it can be used exactly like the real machine.

Digital shadow / digital twin
: A simulation that follows the real machine. In a shadow, changes on the real machine are reflected in the simulation, but not the other way around. In a twin, changes are reflected both ways.
