# Shader tools

They rewrite the translator's Metal source (`msl/<key>_b.metal`, with its `.json`) and build a second library. No game data is in this folder. Run them with Python 3.10 or newer in a work folder that holds `msl/`, with `ENGINE` set to the engine source made by `setup.sh`.

| Tool | Use | Makes |
|---|---|---|
| `mkall.py <seconds> <key file>...` | pixel shaders without size checks, texture marks as byte stores | `cbfree/`, `sides/safe/` and the size rows in `rows_all.json` |
| `mkgeo.py <key>...` | the same checks removed from shape shaders; needs the size rows in `dmt/cb_extent.tsv` | `sides/geo/` |
| `mkatom2.py <folder> <key>...` | sums through group memory | `<folder>/` |
| `mkatom.py <folder> <key file>` | one atomic add per SIMD group; `mkatom2.py` uses its parser | `<folder>/` |

`mkall.py` and `mkgeo.py` hold the shader chain `7e4dee9d3455` in their output folder names; change it when the engine's `dmsh_chain.h` differs. The other files are parts of these tools.

Checked: `mkatom2.py` on 12 shaders (11 fit) and `mkall.py` on 5 give the same bytes as the libraries used in the test runs. `mkgeo.py` was not run again from this folder.
