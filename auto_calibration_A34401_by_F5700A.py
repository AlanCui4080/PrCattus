#!/usr/bin/env python3

# Copyright (C) 2024 AlanCui4080
# SPDX-License-Identifier: MIT

import pyvisa

print('DMM AG34401A Auto Calibration Utility (F5700A)')
print('The software is provided "as is" without warranty under MIT license')
print('Copyright (C) 2024 AlanCui4080')

print('')

resource_manager = pyvisa.ResourceManager()

instrument_list = resource_manager.list_resources()
print('[1/7] Select 34401A and 5700A in following instrument detected on your system')
for i,v in enumerate(instrument_list):
    print(f'({i}):\t{v}')
print('(m):\tEnter VISA address manually')

dmm_index = input('DMM> ')
if(dmm_index == 'm'):
    dmm_address = input('Address> ')
else:
    dmm_address = instrument_list[int(dmm_index)]

calibrator_index = input('Calibrator> ')
if(calibrator_index == 'm'):
    calibrator_address = input('Address> ')
else:
    calibrator_address = instrument_list[int(calibrator_index)]
    
print(f'[2/?] Selected \"{dmm_address}\" for DMM, identifying in progress')
dmm_instr = resource_manager.open_resource(dmm_address)
dmm_idn_string = dmm_instr.query('*IDN?').rstrip()
print(f'[3/?] DMM reported \"{dmm_idn_string}\"')

print(f'[4/?] Selected \"{calibrator_address}\" for Calibrator, identifying in progress')
calibrator_instr = resource_manager.open_resource(calibrator_address)
calibrator_idn_string = calibrator_instr.query('*IDN?').rstrip()
print(f'[5/?] Calibrator reported \"{calibrator_idn_string}\"')


if(dmm_idn_string.find('34401A') == -1):
    print('[6/?] Not a 34401A DMM Unit, exiting')
    input('PRESS ENTER TO EXIT')
    exit(-1)
else:
    print('[6/?] Found a 34401A DMM Unit')

if(calibrator_idn_string.find('5700A') == -1):
    print('[7/?] Not a 5700A Calibrator Unit, exiting')
    input('PRESS ENTER TO EXIT')
    exit(-1)
else:
    print('[7/?] Found a 5700A Calibrator Unitt')

dmm_instr.write('*RST')
dmm_instr.timeout = 5000
dmm_instr.write('DISP:TEXT \"AUTO CALIB\'\"')

calibrator_instr.write('*RST')
calibrator_instr.timeout = 5000

print('[8/?] Type your calibration code to unsecure your DMM unit, if you have ever not set one, try \"HP034401\"')
dmm_calib_code = input('Code> ')
dmm_instr.write(f'CAL:SEC:STAT OFF,{dmm_calib_code}')
if(dmm_instr.query('CAL:SEC:STAT?') == "1"):
    print('[9/?] Incorrect code, exiting')
    input('PRESS ANY KEY TO EXIT')
    exit(-1)
else:
    print('[9/?] DMM Unit has successfully unsecured')

print('[10/?] --- ATTENTION!, calibration in progress, an unexpected poweroff may lose ALL calibration data of your device ---')
print('[11/?] --- ATTENTION!, calibration in progress, wrong connection may make your device pretty imprecise ---')

input('PRESS ENTER TO CONTINUE')

print('[12/?] --- INSTURCTION!: SHORT terminals, leave current terminal open')

zero_calib_list = ['CONF:VOLT:DC 100mV','CONF:VOLT:DC 1V','CONF:VOLT:DC 10V','CONF:VOLT:DC 100V','CONF:VOLT:DC 1000V'
                  ,'CONF:CURR:DC 10mA','CONF:CURR:DC 100mA','CONF:CURR:DC 1A','CONF:CURR:DC 3A'
                  ,'CONF:RES 100Ohm','CONF:RES 1kOhm','CONF:RES 10kOhm','CONF:RES 100kOhm','CONF:RES 1MOhm','CONF:RES 10MOhm','CONF:RES 10MOhm'
                  ,'CONF:FRES 100Ohm','CONF:FRES 1kOhm','CONF:FRES 10kOhm','CONF:FRES 100kOhm','CONF:FRES 1MOhm','CONF:FRES 10MOhm','CONF:FRES 10MOhm'
                   ]
for i in zero_calib_list:
    dmm_instr.write(i)
    dmm_instr.write('CAL:VAL 0.0')
    dmm_instr.query('CAL?')

print('[13/?] Zero Offset Adjustment finished')
