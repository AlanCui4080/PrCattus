#!/usr/bin/env python3

# Copyright (C) 2024 AlanCui4080
# SPDX-License-Identifier: MIT

import pyvisa
import socket

print('Counter HP53131A & CNT-9x Timelab Utility v1.4')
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
if(idn_string.find('5313') != -1):
    print('[4/7] Found a 5313x Counter Unit')
    is_vfd = 1
elif(idn_string.find('PM669') != -1):
    print('[4/7] Found a PM669x Counter Unit, make sure it\'s in 5313x compatible mode')
    is_vfd = 0
elif(idn_string.find('CNT-9') != -1):
    print('[4/7] Found a CNT-9x Counter Unit, make sure it\'s in 5313x compatible mode')
    is_vfd = 0
else:
    print('[4/7] Not a supported Counter Unit, exiting')
    input('PRESS ANY KEY TO EXIT')
    exit(-1)

print('[5/7] Enter your gate time, unit:second')
gate = input('Gate> ')
print('[6/7] Enter your filename')
filestr = input('Name> ')
f = open(filestr,'w', buffering=1)
input('[7/7] Press Enter to start, frequency source must be on counter otherwise an error may occurs,'
      'the display may turned off due to save the life of VFD (if exists)')
instrument.write('*RST')
instrument.write('*CLS')
instrument.write('FREQ:ARM:STAR:SOUR IMM')
instrument.write('FREQ:ARM:STOP:SOUR TIM')
instrument.write(f'FREQ:ARM:STOP:TIM {gate}')
instrument.write('TRIG:COUNT:AUTO ON')

if(is_vfd):
    instrument.write('DISP:ENABLE OFF')
    
instrument.write('EVEN:LEV:AUTO OFF')
instrument.write('CALC:MATH:STAT OFF')
instrument.write('CALC2:LIM:STAT OFF')
instrument.write('CALC3:AVER:STAT OFF')
instrument.write('HCOP:CONT OFF')

instrument.write('INIT:CONT ON')
instrument.timeout = float(gate)*2000
try:
    while True:
        try:
            f.write(instrument.query('FETC?'))
        except pyvisa.errors.VisaIOError:
            print('IO Error!')
            pass
except KeyboardInterrupt:
    print('Exiting...')
    instrument.write('INIT:CONT OFF')
    instrument.write('*WAI')
    instrument.write('DISP:ENABLE ON')
    instrument.query('*OPC?')
    instrument.close()
    input('PRESS ANY KEY TO EXIT')
    exit(0)
