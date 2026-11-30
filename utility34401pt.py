#!/usr/bin/env python3

# Copyright (C) 2024 AlanCui4080
# SPDX-License-Identifier: MIT

import pyvisa
from   scipy.optimize import fsolve
import warnings
warnings.filterwarnings("ignore")

print('DMM 34401A PRT Utility v1')
print('The software is provided "as is" without warranty under MIT license')
print('Copyright (C) 2024 AlanCui4080')

resource_manager = pyvisa.ResourceManager()

instrument_list = resource_manager.list_resources()

print('')
print('[1/7] Select one of following instrument detected on your system')
for i,v in enumerate(instrument_list):
    print(f'({i}):\t{v}')
print('(m):\tEnter VISA address manually')

 
instrument_index = input('Option> ')
if(instrument_index == 'm'):
    instrument_address = input('Address> ')
else:
    instrument_address = instrument_list[int(instrument_index)]
print(f'[2/7] Selected \"{instrument_address}\", identifying in progress')

instrument = resource_manager.open_resource(instrument_address)
idn_string = instrument.query('*IDN?').rstrip()
print(f'[3/7] Target reported \"{idn_string}\"')
if(idn_string.find('34401A') == -1):
    print('[4/7] Not a 34401A DMM Unit, exiting')
    exit(-1)
else:
    print('[4/7] Found a 34401A DMM Unit')

instrument.write('*CLS')
instrument.timeout = 5000
instrument.write('DISP:TEXT "PRT UTILITY"')

print('[5/7] Enter R0 of your platinum resistance thermometer')
print('(x):\tPTx')
r0 = input('R0> ')

#callendar_van_dusen_index = (3.9083e-3, -5.775e-7, -4.183e-12)
def callendar_van_dusen_equation(t,w):
    return -4.183e-12*(t-100)*t**3 + -5.775e-7*t**2 + 3.9083e-3*t + (1 - w)
def callendar_van_dusen_equation_above_zero(t,w):
    return -5.775e-7*t**2 + 3.9083e-3*t + (1 - w)

print('[6/7] Select connection type/measurement method of your thermometer')
print('(0):\t4 Wire connection')
print('(1):\t2 Wire connection')
thermometer_connection_type = input('Type> ')

print('[7/7] Welldone, measurement started')

try:
    while True:
        if(int(r0)<=100):
            res_range = 1000
        else:
            res_range = 10000
            
        if(thermometer_connection_type == '0'):
            result = instrument.query(f'MEAS:FRES? {res_range},DEF')
        else:
            result = instrument.query(f'MEAS:RES? {res_range},DEF')

        w = float(result)/int(r0)
        solution = fsolve(callendar_van_dusen_equation, -273.15, args=(w))
        if(solution > 4):
            solution = fsolve(callendar_van_dusen_equation_above_zero, 0, args=(w))

        display_string = '{:07.3f} C'.format(solution[0])

        instrument.write(f'DISP:TEXT \"{display_string}\"')
        print(f'DISP:TEXT \"{display_string}\"')
except KeyboardInterrupt:
    print('Exiting...')
    instrument.query('*OPC?')
    instrument.write('DISP:TEXT:CLE')
    instrument.write('*CLS')
    instrument.close()
    exit(0)
