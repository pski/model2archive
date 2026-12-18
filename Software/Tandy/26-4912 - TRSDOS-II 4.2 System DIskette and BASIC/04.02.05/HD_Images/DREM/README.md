# DREM (WD1010 controller)

This folder contains files containing TRSDOS-II Version 4.2.5 for use on the DREM when paired with the WD1010-based hard drive controllers.  Do not use with 8x300-based Primary controllers.  It's assumed that your DREM is connected to your 8" system and is ready to go.  More info on the DREM can be found here: https://www.drem.info/

For external Primary drives, you can identify the controller by removing the top cover of the Primary drive and inspecting the controller board.  If the board spans almost the entire width of the chassis, it's the 8x300 board.  If the board is only half the width of the chassis, it's the WD1010-bsaed controller.  The WD1010 board in external Primary controllers can also be identifed by the "WD1000-TB1" silkscreen on the board.

Be sure all applicable Technical Bulletins have been applied to your controller.

## To Use

To use this disk image:

1. Copy the .dsk and .cfg files in this directory to the root of your DREM's SD card. 
1. Edit your DREM2.INI in the root of your SD card, and find the **\[hard drive 0\]** section.
1. Set **enabled** to **YES**.
1. Set **dsk file** to **512x8_trsdos_425_wd1010.dsk**.
1. Save the file.
1. Eject the SD card from your PC and install it into your DREM.
1. Power up the DREM, followed by your 8" system.
1. Enjoy!

## Disk Geometry

Disk geometry is as follows:

* Cylinders: 512
* Heads: 8
* Sectors/track: 17
* Interleave: 7



## Image History

The original DREM dump of this disk was incomplete: everything from sector 9,280 (cylinder 68) on was blank, so BASIC and 19 other programs were missing. In December 2026 the image was rebuilt from the David Gesswein MFM capture in `../DG/512x8_trsdos_425_wd1010.emu`. All 69,632 sectors decoded with good CRCs. The rebuilt image contains every program from the TRSDOS-II 4.2.5 system floppy (`TDOS425.IMD`), and it was verified in trs80gp. The DG capture was taken at a different time from the old dump, so a few directory and allocation-table sectors differ from it. The decoder is `tools/emu2dsk.py` at the root of this repository. The incomplete dump is in this repository's git history.
