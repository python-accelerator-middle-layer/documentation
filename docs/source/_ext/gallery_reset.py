"""Reset functions called by sphinx-gallery between two tutorials."""


def reset_pyaml_registry(gallery_conf, fname, when):
    """Clear the pyAML element registry before each tutorial.

    All the tutorials run in the same Python process. Loading a configuration
    clears the registry, but creating elements in Python does not, so names
    registered by a previous tutorial would clash.
    """
    from pyaml.configuration.factory import ELEMENT_REGISTRY

    ELEMENT_REGISTRY.clear()
