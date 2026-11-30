#!/usr/bin/env python3

# Copyright (C) 2026 AlanCui4080
# SPDX-License-Identifier: MIT
#
# Siglent SPD3303X-E calibration utility.
#

import time
import pyvisa

print('Siglent SPD3303X-E Calibration Utility v1')
print('The software is provided "as is" without warranty under MIT license')
print('Copyright (C) 2026 AlanCui4080')
print('')

resource_manager = pyvisa.ResourceManager()
instrument_list = resource_manager.list_resources()

print('*** WARNING: this overwrites the calibration constants of your power supply. ***')
print('*** WARNING: think twice before pressing the Enter ***')

print('[1/6] Select the power supply')
for i, v in enumerate(instrument_list):
    print(f'({i}):\t{v}')
print('(i):\tEnter IP address')
print('(m):\tEnter VISA address manually')

choice = input('Option> ').strip().lower()
if choice == 'i':
    ip_address = input('IP address> ').strip()
    instrument_address = f'TCPIP0::{ip_address}::5025::SOCKET'
elif choice == 'm':
    instrument_address = input('VISA address> ').strip()
else:
    instrument_address = instrument_list[int(choice)]

psu = resource_manager.open_resource(instrument_address)
psu.timeout = 5000
try:
    psu.write_termination = '\n'
    psu.read_termination = '\n'
except Exception:
    pass

idn_string = psu.query('*IDN?').strip()
print(f'  Connected: "{idn_string}"')
if 'SPD3303' not in idn_string.upper():
    print('Not a Siglent SPD3303X unit, exiting')
    psu.close()
    exit(-1)

print('[2/6] Clear all calibration values for CH1 and CH2')
psu.write('OUTP CH1,OFF')
psu.write('OUTP CH2,OFF')
for code in range(8):
    print(f'  -> *CALCLS {code}')
    psu.write(f'*CALCLS {code}')
    time.sleep(0.3)
print('  -> *CALST')
psu.write('*CALST')
time.sleep(0.5)

print('[3/6] Reboot the PSU')
psu.close()
input('[i] After the PSU has booted, press Enter to apply the output voltage (current limit 1 A)...')

while True:
    try:
        psu = resource_manager.open_resource(instrument_address)
        psu.timeout = 5000
        try:
            psu.write_termination = '\n'
            psu.read_termination = '\n'
        except Exception:
            pass
        print(f'  Reconnected: "{psu.query("*IDN?").strip()}"')
        break
    except Exception:
        print('  Reconnect failed, retrying...')
        time.sleep(2)

try:
    print('[4/6] Readback voltage calibration')
    for ch in (1, 2):
        print(f'[i] CH{ch} ---')
        psu.write(f'CH{ch}:CURR 1.000')

        psu.write(f'CH{ch}:VOLT 1.000')
        psu.write(f'OUTP CH{ch},ON')
        measured = float(input(f'Measured voltage of 1V on CH{ch} [V]> ').strip().replace(',', '.'))
        psu.write(f'CALibration:VOLTage CH{ch},1,{measured:.6f}')

        psu.write(f'CH{ch}:VOLT 25.000')
        measured = float(input(f'Measured voltage of 25V on CH{ch} [V]> ').strip().replace(',', '.'))
        psu.write(f'CALibration:VOLTage CH{ch},2,{measured:.6f}')
        psu.write(f'OUTP CH{ch},OFF')

    print('')
    print('[5/6] Readback current and current limit calibration')
    for ch in (1, 2):
        print(f'[i] connect the load to CH{ch} and set it to 100mA CC, press Enter to start...')
        input('')

        psu.write(f'CH{ch}:VOLT 10.000')
        psu.write(f'CH{ch}:CURR 3.000')
        psu.write(f'OUTP CH{ch},ON')

        measured = float(input(f'Measured current of 100mA on CH{ch} [mA]> ').strip().replace(',', '.')) / 1000.0
        psu.write(f'CALibration:CURRent CH{ch},1,{measured:.6f}')

        measured = float(input(f'Set load to 2.5A CC, measured current of CH{ch} [A]> ').strip().replace(',', '.'))
        psu.write(f'CALibration:CURRent CH{ch},2,{measured:.6f}')

        psu.write(f'CH{ch}:CURR 0.500')
        measured = float(input(f'Set load to 3A CC, measured 500mA limit of CH{ch} [mA]> ').strip().replace(',', '.')) / 1000.0
        psu.write(f'CALibration:CURRent CH{ch},3,{measured:.6f}')

        psu.write(f'CH{ch}:CURR 2.500')
        measured = float(input(f'Measured 2.5A limit of CH{ch} [A]> ').strip().replace(',', '.'))
        psu.write(f'CALibration:CURRent CH{ch},4,{measured:.6f}')
        psu.write(f'OUTP CH{ch},OFF')

    print('[6/6] Finishing calibration...')
    psu.write('*CALST')
    time.sleep(1)
    print('Done.')
except KeyboardInterrupt:
    print('Exiting...')
finally:
    try:
        psu.write('OUTP CH1,OFF')
        psu.write('OUTP CH2,OFF')
        psu.close()
    except Exception:
        pass
