# SPDX-License-Identifier: GPL-2.0-or-later
"""Read-only diagnostic contract. No phone or SDK required."""

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import device_info as d


class DeviceInfoTest(unittest.TestCase):
    def test_select_one_usb_transport(self):
        usb = 'local-secret\trecovery usb:1-1 transport_id:5'
        wifi = '10.0.0.1:5555 device transport_id:1'
        for raw in (wifi, usb + '\n' + usb, 'serial unauthorized usb:1-1', 'serial recovery usb:1-1'):
            with patch.object(d, 'run', return_value=raw), self.assertRaises(ValueError):
                d.adb_transport()
        with patch.object(d, 'run', return_value=wifi + '\n' + usb):
            self.assertEqual(d.adb_transport(), (['adb', '-t', '5'], 'recovery'))

    def test_allowlist_only(self):
        private = "123456789012345"

        def fake(cmd, **kwargs):
            self.assertEqual(cmd[:5], ['adb', '-t', '5', 'shell', '-T'])
            op = cmd[-1]
            if op == 'getprop ro.product.device':
                return 'raphael'
            if op.startswith('for p in ro.product.device'):
                self.assertNotIn('serialno', op)
                return ('ro.product.device=raphael\nro.product.model=Xiaomi Redmi K20 Pro\n'
                        f'ro.bootloader={private}\nro.serialno={private}\nro.boot.hwc=GLOBAL')
            if op == 'cat /proc/cmdline':
                return f'console=ttyMSM0,115200n8 androidboot.serialno={private} wifi=00:11:22:33:44:55'
            if op.startswith('if test -b '):
                return '/dev/block/sde49\n134217728\n4096'
            if op == 'uname -rm':
                return '4.14.117-perf-gaefd4cd aarch64'
            if op.startswith(('hexdump ', 'test -d ')):
                return ''
            self.fail(op)

        with patch.object(d, 'run', side_effect=fake):
            info = d.adb_info(['adb', '-t', '5'], 'recovery')
        self.assertNotIn(private, json.dumps(info))
        self.assertNotIn('00:11', json.dumps(info))
        self.assertEqual(info['cmdline'], {'console': 'ttyMSM0,115200n8'})
        self.assertEqual(info['partitions']['boot']['bytes'], 134217728)
        with self.assertRaises(ValueError):
            d.guard(info)

    def test_errors_do_not_leak_serial(self):
        with patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess(
                ['adb'], 1, b'PRIVATE', b'error: serial PRIVATE')):
            with self.assertRaises(ValueError) as error:
                d.run(['adb', 'devices', '-l'])
        self.assertNotIn('PRIVATE', str(error.exception))

    def test_target_mismatch_stops(self):
        with patch.object(d, 'run', return_value='davinci') as cmd, self.assertRaises(ValueError):
            d.adb_info(['adb', '-d'], 'device')
        self.assertEqual(cmd.call_count, 1)
        with patch.object(d, 'run', side_effect=['serial fastboot', 'product: davinci']) as cmd,\
                self.assertRaises(ValueError):
            d.fastboot_info()
        self.assertEqual(cmd.call_count, 2)

    def test_fastboot_only_reads_named_variables(self):
        def fake(cmd, **kwargs):
            if cmd == ['fastboot', 'devices']:
                return 'PRIVATE fastboot'
            self.assertEqual(cmd[:4], ['fastboot', '-s', 'PRIVATE', 'getvar'])
            key = cmd[4]
            self.assertIn(key, d.FB)
            self.assertNotIn(key, ['all', 'serialno'])
            val = {'product': 'raphael', 'partition-size:boot': '0x08000000',
                   'unlocked': 'yes', 'max-download-size': '805306368'}.get(key)
            return f'(bootloader) {key}: {val}\nFinished.' if val else ''
        with patch.object(d, 'run', side_effect=fake):
            info = d.fastboot_info()
        self.assertNotIn('PRIVATE', json.dumps(info))
        self.assertEqual(info['getvar']['max-download-size'], 805306368)
        self.assertEqual(info['getvar']['partition-size:boot'], 134217728)
        self.assertIsNone(info['getvar']['has-slot:boot'])

    def test_check_files_and_device_independently(self):
        sha = hashlib.sha256(b'boot').hexdigest()
        source = '/dev/block/by-name/boot'
        data = {'product': 'raphael', 'mode': 'recovery',
                'files': {'boot.img': {'size': 4, 'sha256': sha, 'source': source}}}
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, 'SIZES', {'boot': 4}):
            root = Path(tmp)
            (root / 'SHA256SUMS').write_text(f'{sha}  boot.img\n')
            (root / 'manifest.json').write_text(json.dumps(data))
            (root / 'boot.img').write_bytes(b'boot')
            with patch.object(d, 'run', return_value=f'{sha}  {source}') as tool:
                self.assertEqual(d.verify_backup(root, ['adb', '-d']), ['boot'])
                tool.assert_called_once_with(['adb', '-d', 'shell', '-T', 'sha256sum ' + source], timeout=120)
            with patch.object(d, 'run', return_value='wrong') as tool, self.assertRaises(ValueError):
                d.verify_backup(root, ['adb', '-d'])
            (root / 'boot.img').write_bytes(b'bad!')
            with patch.object(d, 'run') as tool, self.assertRaises(ValueError):
                d.verify_backup(root, ['adb', '-d'])
            tool.assert_not_called()
            (root / 'boot.img').write_bytes(b'boot')
            data['files']['boot.img']['source'] = 'other_path'
            (root / 'manifest.json').write_text(json.dumps(data))
            with patch.object(d, 'run') as tool, self.assertRaises(ValueError):
                d.verify_backup(root, ['adb', '-d'])
            tool.assert_not_called()
