# ShieldingCan

**ShieldingCan** is a KiCad 9 Action Plugin for creating PCB mounting
areas for shielding cans.

The plugin generates rows of stitching vias and solder-mask openings
around a selected rectangular area, making it easier to prepare a PCB
for soldered metal shielding cans.

### Original from ozzysv 


<img src="doc/test.gif" width="600"/> 

### Changes in this fork

<img src= "doc/test5.gif" width="600">



## Features

-   Live preview in the plugin window
-   Two styles: continuous frame, or spaced pads with L-shaped corners
-   Spaced pads: adjustable length and gap, vias in pads / whole
    perimeter / none, optional silkscreen lines in the gaps
-   Optional copper on the selected net under the mask openings
-   Generates via fences around a rectangular area
-   Multiple via rows
-   Adjustable via diameter, drill size, pitch, offsets, and spacing
-   Optional staggered via pattern
-   Solder-mask openings on F.Mask, B.Mask, or both
-   Build inside or outside the selected rectangle
-   Automatic avoidance of tracks, pads, existing vias, and courtyard
    areas
-   Automatic via-pitch adjustment
-   Assigns generated vias to a selected net
-   mm and mil units
-   English, German, Ukrainian, and Spanish interface
-   Settings are saved between sessions

## Compatibility

-   KiCad 9.x & 10.x

## Installation

### From a ZIP 

#### ZIP downloaded from Github

Download the package from github, and open **Plugin and Content Manager**, click **Install from
File...** and choose `ShieldingCan-<version>.zip`.

#### ZIP building the package from de source code

Build the package (Python 3, no dependencies):

```sh
python3 build_zip.py
```

In KiCad, open **Plugin and Content Manager**, click **Install from
File...** and choose `dist/ShieldingCan-<version>.zip`.

### Manual

Copy the plugin files into your KiCad Action Plugins directory:

-   `__init__.py`
-   `shieldingcan.py`
-   `shieldingcan.png`

Restart KiCad and open **PCB Editor**. ShieldingCan should appear in the
Action Plugins menu/toolbar.

## Usage

1.  Draw a rectangle on the **User.Drawings** layer.
2.  Select the rectangle.
3.  Run **ShieldingCan**.
4.  Configure the style, via fence and solder-mask parameters. The
    preview updates as you type.
5.  Select the required net and click **OK**.

The generated objects are placed in the `SHIELDING_CAN` group.

> Zones and polygons are ignored when calculating obstacles.

> Without **Create copper**, only the mask is opened: a copper zone must
> already exist underneath. Refill zones (`B`) and run DRC afterwards.

## Tests

```sh
python3 tests/test_shieldingcan.py
```

## License

GPL-3.0
