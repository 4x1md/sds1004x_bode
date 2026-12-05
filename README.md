# Siglent SDS1000X-E/SDS800X-HD/SDS1000X-HD series Bode Plot

Bode plot with Siglent oscilloscopes (SDS1000X-E, SDS800X-HD, SDS1000X-HD, and probably others) and a non-siglent AWG.

Can also be used as a regular VXI-11 front-end for the supported AWGs, without the Siglent scope.

![Use cases](img/setup.png "Use cases")

## Overview

At a certain point after getting the SDS1204X-E oscilloscope I started to wonder if it might be possible to use the Bode plot function with a non-Siglent waveform generator. After some hours of researching and reverse engineering I wrote this Python program which is a small server which emulates Siglent arbitrary waveform generator.

The oscilloscope connects using LAN to a PC running this program. The program makes the oscilloscope think that it communicates with a genuine Siglent signal generator. The program extracts the oscilloscope's commands, translates them to the language used by the target AWG, and then sends them to the AWG.

This tool can also be used to control the supported AWGs via other VISA tools, independently of a Siglent scope. It supports discovery over the network.

The current version of the program was tested under Linux and MacOS only. It will likely work under Windows too, with an up to date python version.

## Supported AWG Models

Right now the program supports the following models:

* **AD9910 Arduino Shield** [DDS AD9910 Shield](https://gra-afch.com/catalog/rf-units/dds-ad9910-arduino-shield/).

  ```<awg_name>``` must be ```ad9910```,  ```<port>``` must be a serial port. See below.

* **Agilent/Keysight 33500B/33600A** This is a series of single or dual channel AWGs, up to 120MHz. If you have a single channel model or a model that has less than 120 MHz, you might want to adapt the settings in the `ag35500b.py` file. This is not required, as it is only for bounds checking. You should have set the scope's bode plot configuration to be compatible with the instrument's capabilities.

  ```<awg_name>``` must be ```ag33500b```,  ```<port>``` must be a Visa compatible connection string, be it ethernet or GPIB. See below.

* **BK Precision BK4075** One channel 25MHz AWG. It connects to the PC via USB. It uses a serial driver, but you might also be able to get this AWG working via a visa driver.

  ```<awg_name>``` must be ```bk4075```,  ```<port>``` must be a serial port. You must also provide ```baud_rate``` if you use another speed than 19200. See below.

* **Hantek HDG3000B series** (tested with the HDG3062B over USBTMC).

  Run `python3 sds1004x_bode hdg3000b -py` with one Hantek connected over USB.
  An explicit VISA address can be supplied as `<port>` instead of auto-detection.

* **Rigol DG800/DG900/DG1000Z series (like the DG811..DG992 and DG1062Z)**. (Not suitable for the Pro series, see below) When "liberated", those are  2 channel up to 100MHz AWGs with USB and ethernet interface [^1], that talks a dialect of the SCPI 1992.0 standard. There may be other devices that use this same dialect, so you may be able to use this driver for other AWGs.

  ```<awg_name>``` must be ```dg800```,  ```<port>``` must be a Visa compatible connection string, be it USB or ethernet. See below.

    [^1]: On the DG800/DG900, the ethernet interface requires a suitable adapter. It is however strongly recommended to use this interface.

* **Rigol DG800/DG900 Pro series**. Newer version of the above.

  ```<awg_name>``` must be ```dg800p```,  ```<port>``` must be a Visa compatible connection string, be it USB or ethernet. See below.

* **Feeltech FYxxxx** A range of AWGs available in various bandwidths. It connects to the PC via USB. This driver is a newer driver that has some improvements over the older FY6600 driver, and supports FY2300, FY6600, FY6800, the older FY6900 and probably more.

  ```<awg_name>``` must be ```fy```,  ```<port>``` must be a serial port. See below.

* **Feeltech FY6600** This is a 2 channel AWG that is available in various bandwidths (15 to 60 MHz). It connects to the PC via USB. This is an older driver that has less checking. Use it when the above drivers do not work. This will however mean that some changes to the above drivers might be needed.

  ```<awg_name>``` must be ```fy6600```,  ```<port>``` must be a serial port. See below.

* **Feeltech FY6900** This is a 2 channel AWG that is available in various bandwidths (20 to 100 MHz). It connects to the PC via USB. This driver has some improvements that are needed for the later FY6900 versions, that require the frequency to be sent as Hz instead of uHz. For the rest, it is the same driver as the generic FY driver.

  ```<awg_name>``` must be ```fy6900```,  ```<port>``` must be a serial port. See below.

* **HP 8116A** This is a single channel 1 mHz-50 MHz Pulse/Function Generator. This driver might also work for other AWGs of the same age from HP. It uses a HP-IB (GPIB) interface, and is to be connected to the PC via a GPIB adapter (PCIe/USB/Serial/Ethernet/...).

  ```<awg_name>``` must be ```hp8116a```,  ```<port>``` must either be valid VISA connection string, or a instrument address of 1 to 30, in which case the VISA string will be ```GPIB0::{port}::INSTR```. See below.

* **RD/JOY-IT JDS6600** This is a 2 channel AWG that is available in various bandwidths (15 to 60 MHz). It connects to the PC via USB. This driver may also work on others from the same series, like the JDS2900.

  ```<awg_name>``` must be ```jds6600```,  ```<port>``` must be a serial port. See below.

* **JunTek/JOY-IT PSG9080** This is a 2 channel 80MHz AWG. It connects to the PC via USB. This driver might also work with the PSG9080B and PSG9060.

  ```<awg_name>``` must be ```psg9080```,  ```<port>``` must be a serial port. See below.

* **Siglent SDG1000 (SDG1010, SDG1020, SDG1050)**. This is a 2 channel AWG that is available in various bandwidths (10 to 50 MHz). Although it is a Siglent AWG, it seems to have some communication problems with the newer Siglent scopes. This driver solves that.

  ```<awg_name>``` must be ```sdg1050```,  ```<port>``` must be a Visa compatible connection string, for USB. See below.
* **Uni-Trend UTG1000X (like the UTG1022X)** This is a 2 channel 20 or 40MHz AWG. It connects to the PC via USB, and talks a dialect of the SCPI 1992.0 standard. There may be other devices that use this same dialect, so you may be able to use this driver for other AWGs, especially those from Uni-T.

  ```<awg_name>``` must be ```utg1000x```,  ```<port>``` must be a Visa compatible connection string. See below.

* **Uni-Trend UTG900E (like the UTG932E)** This is a 2 channel 30 or 60MHz AWG. It connects to the PC via USB, and talks a dialect of the SCPI 1992.0 standard, that is very much like the UTG1000X series, but has less error checking in it, so this might be the driver to use when you have older Uni-T devices.

  ```<awg_name>``` must be ```utg900e```,  ```<port>``` must be a Visa compatible connection string. See below.

## Oscilloscope Configuration

Before starting the program, you have to tell the oscilloscope how to connect to the waveform generator. Connect your oscilloscope to the same network where your PC is connected. Then go to ```Configure => AWG I/O``` in the Bode plot settings. Define LAN connection and the IP addres of your PC as the AWG IP. Please keep ```Amplitude Unit``` to ```Vpp```. This program does not (yet) support other units.

When you start the program, it will first test the communication between the PC and the configured AWG, and then starts listening to any oscilloscope or VISA commands. If you want to 'dry test', use the ```dummy``` AWG driver.

Once the program is up and running, you can press the ```Test Connection``` button on the oscilloscope to test the communication between the oscilloscope and the PC.

## Requirements

To run this program you must have Python 3.8+ installed. Python 2.7 is not supported anymore.

You will need the following pip packages:

* ```pyserial```
* ```PyVISA```
* ```PyVISA-py```
* ```pyusb```

If you have an old python version, you may also need to upgrade the ```typing_extensions``` version (as required by PyVISA-py).

You should not need to install any other VISA drivers.

If you have USB connected AWG, and use MacOS, you might also need to install the [```libusb```](https://libusb.info/) library (`brew install libusb`).

Under Linux, Python ```sockets``` requires elevated privileges, therefore the program has to be run with ```su``` or ```sudo```, or better, allow python access with a command like ```sudo setcap 'CAP_NET_BIND_SERVICE+ep' /bin/python3.10``` (to be adapted to your situation). On MacOS and Windows you likely will not need all this.

## Running The Program

The program must be run in a command line terminal.

In order to run it, change the current path to the directory where you downloaded the source code. Then write the following command:

```sh
python3 sds1004x_bode <awg_name> [<port>] [<baud_rate>] [-h] [-v[v[v]]] [-1] [-old] [-py]
```

or (legacy form):

```sh
cd sds1004x_bode
python3 bode.py <awg_name> [<port>] [<baud_rate>] [-h] [-v[v[v]]] [-1] [-old] [-py]
```

where

* ```<awg_name>``` is the name of the AWG connected to your PC: ```ad9910```, ```bk4075```, ```dg800```, ```dg800p```,  ```fy```, ```fy6900```, ```fy6600```, ```hdg3000b```, ```hp8116a```, ```psg9080```, ```jds6600```, ```sdg1050```, ```utg900e```, ```utg1000x``` or ```dummy``` or ```visadetect```.
  
  If you do not specify ```<awg_name>```, the program will use the ```dummy``` configuration: this can be used to test communication with the oscilloscope. The program will then emulate a Siglent AWG and the oscilloscope will generate a Bode plot but no commands will be sent to any AWG.

  If you use ```visadetect```, the program will check all available VISA instruments and try to detect the AWG by querying their identification strings. This can be useful if you don't know which VISA connection string to use. After detection, the program will exit, and you can then start it again with the detected VISA connection string.

* ```<port>``` is the port to which your AWG is connected. The type depends on your AWG, see the explanations above.

  For serial port AWGs, it will be something like ```/dev/ttyUSB0``` or ```/dev/ttyACM0```.

  If you use the ```dummy``` generator, you don't have to specify the port.

  If you use one of the SCPI compatible devices like the ```dg800```, ```dg800p```, ```sdg1050```, ```utg900e```, or ```utg1000x```, you must specify a Visa compatible connection string, like ```TCPIP::192.168.001.204::INSTR``` or ```USB0::9893::6453::DG1234567890A::0::INSTR```.
  
  The ```hp8116a``` driver will also accept a GPIB instrument address (1 to 30), in which case it will connect to the instrument using ```GPIB0::{port}::INSTR```.
  
  If you need a Visa string but do not know it, you can use the ```visadetect``` option for ```<awg_name>``` to detect it, like this:

  ```text
  > python3 sds1004x_bode visadetect
  Scanning for VISA resources...
  VISA Resources found: 
  Address                                     Identification
  ------------------------------------------- ------------------------------------------------------------
  TCPIP::192.168.15.102::INSTR                Siglent Technologies,SDS824X HD,SDS08B0C898501,3.8.12.1.1.6.5
  TCPIP::192.168.15.104::INSTR                Rigol Technologies,DG992,DG9A224983246,00.02.06.00.01
  TCPIP::192.168.15.106::INSTR                Ethernet2GPIB Gateway v2.3 (AR488 v0.53.39)
  TCPIP::192.168.15.111::INSTR                Riden,RD6030,00005073,1.47
  USB0::6833::1603::DG9A224983246::0::INSTR   Rigol Technologies,DG992,DG9A224983246,00.02.06.00.01
  ```

* ```<baud_rate>``` The serial baud rate as defined in the AWG settings. ```bk4075``` uses a default speed of 19200. All others run on 115200 baud or on Visa, and this parameter will be ignored for them.

* Use ```-h``` for help text.

* Use ```-1``` to exit the program after one bode plot is done. It looks for the "OUTP OFF" command or inactivity for more than 10 seconds after a start of a bode plot. If ```-1``` is not specified, the program will run until Ctrl-C is used.

* Use ```-old``` if you have an old firmware on the scope. Older firmware required continuous changing of the VXI-11 ports. The newer firmware does not require this.

* Use `--system-rpcbind` to register the bridge with a running Linux `rpcbind` via `libtirpc`.
  The bridge opens only `9010/tcp`, so it can run as a regular user alongside services such as NFS.
  The scope still contacts the PC on port 111. Port 9010 must be reachable from the scope.
  Use a fixed VXI-11 port in this mode (`-old` is incompatible).
  For example, `python3 sds1004x_bode hdg3000b -py --system-rpcbind`.

* Use ```-py``` or ```--pyvisa-py``` if you have other VISA backends (like NI-VISA), and want to use the pure python backend, as it is lighter and has less dependencies.

* Use ```-v``` or ```-vv``` or ```-vvv``` for logging verbosity. The first logs the driver info, the next also logs VXI-11 info, the last also logs port mapper info. By default, only the startup phase and the incoming commands are logged.

  If the program starts successfully, and with ```-vvv```, you'll see the following output:
  
  ```text
  Initializing AWG...
  AWG: jds6600
  Port: /dev/ttyUSB0
  IDN: jds6600
  AWG initialized.
  Starting AWG server...
  Portmapper: Listening to UDP and TCP ports on 0.0.0.0:111
  VXI-11: Listening to TCP port 0.0.0.0:9010
  ```
  
  After starting the program, follow the usual procedure of creating Bode plot. After starting the plotting, the program output will be similar to the following (when using ```-vvv```):
  
  ```text
  UDPPortmapper: Incoming connection from 192.168.14.27:55916.
  UDPPortmapper: Sending to TCP port 9009
  VXI-11 CREATE_LINK, SCPI command: inst0
  VXI-11 DEVICE_WRITE, SCPI command: IDN-SGLT-PRI?
  VXI-11 DEVICE_READ, SCPI command: None
  VXI-11 DESTROY_LINK, SCPI command: None
  VXI-11 moving to TCP port 9010
  UDPPortmapper: Incoming connection from 192.168.14.27:48446.
  UDPPortmapper: Sending to TCP port 9010
  VXI-11 CREATE_LINK, SCPI command: inst0
  VXI-11 DEVICE_WRITE, SCPI command: C1:OUTP LOAD,50;BSWV WVTP,SINE,PHSE,0,FRQ,15000,AMP,2,OFST,0;OUTP ON
  > C1:OUTP LOAD,50;BSWV WVTP,SINE,PHSE,0,FRQ,15000,AMP,2,OFST,0;OUTP ON
  VXI-11 DESTROY_LINK, SCPI command: None
  VXI-11 moving to TCP port 9009
  UDPPortmapper: Incoming connection from 192.168.14.27:50264.
  UDPPortmapper: Sending to TCP port 9009
  VXI-11 CREATE_LINK, SCPI command: inst0
  VXI-11 DEVICE_WRITE, SCPI command: C1:BSWV?
  > C1:BSWV?
  VXI-11 DEVICE_READ, SCPI command: None
  VXI-11 DESTROY_LINK, SCPI command: None
  VXI-11 moving to TCP port 9010
  UDPPortmapper: Incoming connection from 192.168.14.27:55976.
  UDPPortmapper: Sending to TCP port 9010
  VXI-11 CREATE_LINK, SCPI command: inst0
  VXI-11 DEVICE_WRITE, SCPI command: C1:BSWV FRQ,10
  > C1:BSWV FRQ,10
  VXI-11 DESTROY_LINK, SCPI command: None
  VXI-11 moving to TCP port 9009
  UDPPortmapper: Incoming connection from 192.168.14.27:48088.
  UDPPortmapper: Sending to TCP port 9009
  VXI-11 CREATE_LINK, SCPI command: inst0
  VXI-11 DEVICE_WRITE, SCPI command: C1:BSWV FRQ,20
  > C1:BSWV FRQ,20
  VXI-11 DESTROY_LINK, SCPI command: None
  VXI-11 moving to TCP port 9010
  ```

When done, you can stop the process via Ctrl-C. You can also specify the parameter `-1` to stop the process once one bode plot is done .

## Some possible errors

If you get an error message with  ```Address already in use. Cannot use ... for listening.```, use ```netstat``` or ```lsof``` to look what process is already using the port. It might be because you have nfs.server running via rpcbind. For that case, just disable it while running the bode plot: ```sudo systemctl stop rpcbind.socket rpcbind.service```.

If you see a warning message with `VI_WARN_CONFIG_NLOADED`, that probably means you have installed a VISA driver (like NI-VISA or Keysight or..), and have not provided a config file for it. This program does not need a VISA driver, since PyVISA-py is installed. So in order to suppress the warning message, either:

* add the config file (sorry, that depends on the driver you installed, too many variants out there)
* use ```-py``` to force the loading of PyVISA-py.
* remove the VISA driver, unless you need that driver with other tools.

## Support for other AWGs and Contributing

I'd like to add more AWGs but it's impossible to have them all at the home lab, so I have to rely on your cooperation for the adding of more drivers.

If you have an AWG that is not listed, but is compatible with one of the existing drivers (which is more easily the case with SCPI AWGs of the same brand), tell us so (via github Issue or Pull request), so that we can add the device to the list.

If you have an AWG that is not compatible, you often can create a new driver easily by using one of the existing drivers as example. Especially SCPI drivers are easy to do. Again, please tell us if you have done so (via github Issue or Pull request), so that we can add the driver.

For driver testing, you can use [```awg_tests.py```](/sds1004x_bode/tests/awg_tests.py). Adapt it to your device and address, and it will test all commands.

## Using independently from the scope, via VISA

This is possible, but you should set a large timeout on your ```Instrument``` or when using ```open_resource()``` when using serial AWGs. See the example in [```testSCPI.py```](/sds1004x_bode/tests/testSCPI.py)

## Using with esp-link 

For some pointers on how to use this software with a USB AWG that you want to control via WiFi, see [here](https://www.eevblog.com/forum/testgear/siglent-sds1104x-e-and-sds1204x-e-bode-plot-with-non-siglent-awg/msg6276494/#msg6276494). Credit goes to Kimera.

## Changelog

### 2026-09-07

* allow forcing of PyVISA-py as VISA backend.

### 2026-08-21

* made VXI stack slightly more compliant, in preparation for new pyvisa-py version that is implicitly harsher on VXI-11 compliance.
* more robust connection handling.

### 2026-05-01

* added autodetect of VISA instruments with ```visadetect``` option. This is useful if you don't know the VISA connection string to use for your AWG.

### 2026-03-24

* By default disabling the port changing that was required for older scope firmware. It was causing problems with slower PCs and is not needed if you have the latest scope firmware (which is recommended). Use `-old` to re-enable it.
* Added support for Agilent/Keysight 35500B/33600A series.

### 2026-03-16

* added HP 8116A AWG.
  
### 2026-03-12

* added Siglent SDG1000 (SDG1010, SDG1020, SDG1050) driver: the older SDG1000 (non-X) series from Siglent, as they have some compatibility issues with the newer Siglent scopes.
* alphabetically sorted the AWG list. The list is getting long.

### 2025-08-11

* added JunTek/JOY-IT PSG9080 driver.

### 2025-06-04

* added Rigol DG800 Pro driver.
* added support for graceful exit after one bode plot (parameter ```-1```).

### 2025-01-23

* added utg900e driver.
  
### 2025-01-16

* easier testing of new drivers.

### 2024-09-19

* new driver for newer fy6900 devices.
* better serial port handling for some drivers.
* better VISA compliance: no longer a need to specify UDP or not. This version listens on both UDP and TCP and is therefore compatible with most VISA tools and older plus newer Siglent scopes.
* better logging handling, now available in 4 verbosity levels.

### 2024-09-06

* compatibility with older Python versions (tested down to 3.8).
* better exception handling on port opening.

### 2024-08-25

* lint cleanup.
* added generic fy gen support (FY2300, FY6600, FY6800, FY6900 and probably more) from the [3tch-a-sketch and mattwach forks](https://github.com/3tch-a-sketch/sds1004x_bode).
* readme clarifications.

### 2024-06-27

* Added support for Uni-Trend UTG1000x.

### 2024-05-01

* The program supports the SDS800X-HD series (that uses UDP instead of TCP for the port mapping, and has trouble with re-using the VXI port).
* Added support for the Rigol DG800/DG900 series AWGs over Ethernet. USB was not tested, but should work. You might even use this implementation to connect to other Ethernet or USB connected SCPI 1992.0 standard compatible devices.

### 2023-11-13

* The program supports the AD9910 Arduino Shield sold by [GRA & ACFH](https://gra-afch.com/catalog/rf-units/dds-ad9910-arduino-shield/).

### 2019-01-30

* The program supports Feeltech FY6600 AWG.

### 2018-07-18

* The first version of the program was uploaded to GitHub.

## Follow-up Projects

* [espBode](https://github.com/awakephd/espBode) - an interface between a Siglent SDS1000X-E/SDS800X-HD/SDS1000X-HD scope and FY AWGs implemented on ESP-01 module. This is a complete rewrite of various espBode repos for only SDS1000X-E, like https://github.com/Hamhackin/espBode and https://github.com/PanKaczka/espBode.

## Authors

* **Dmitry Melnichansky [@4x1md](https://github.com/4x1md)** - Project idea and implementation.

* **hb020** - Allow use with the newer SDS800x HD (12 bit) scopes, Driver for Rigol DG800/DG900 series, maintenance since May 2024.
  
* **Nick Bryant (Dundarave on EEVblog Forum)** - Driver for Feeltech FY6600 AWG.

* **Don F Becker** - Driver for AD9910 Arduino Shield.

* **alfredfo** - driver for Uni-Trend UTG1000x.

* **3tch-a-sketch** - generic Feeltech FY driver.

* **JohnKr** - driver for Rigol DG800 Pro.

* **nmeurer** - driver for JunTek/JOY-IT PSG9080 AWG.

* **gtroc71** (and Deepseek) - driver for Siglent SDG1000 series.

* **giuliano-sabbatini** - driver for HP8116A

* **igorus512** - driver for Agilent/Keysight 35500B/33600A series

## Links

1. [Siglent SDS1104X-E and SDS1204X-E: Bode plot with non-Siglent AWG](http://www.eevblog.com/forum/testgear/siglent-sds1104x-e-and-sds1204x-e-bode-plot-with-non-siglent-awg/) on EEVblog Forum.
2. [Running the script with SDS1204X-E and JDS6600 AWG](https://www.youtube.com/watch?v=7PvueUHAJ78) on YouTube (best viewed in 1080p quality).
