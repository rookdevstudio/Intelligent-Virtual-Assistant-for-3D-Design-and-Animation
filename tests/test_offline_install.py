import os
import unittest
from unittest.mock import patch
import web_studio


class LaunchTests(unittest.TestCase):
    def test_dashboard_and_blender_share_port_and_session(self):
        for port in (8769, 51242):
            url = f"http://127.0.0.1:{port}/"
            with self.subTest(port=port), patch.dict(os.environ, ROOK_DATA_DIR='local-session'), \
                 patch.object(web_studio.subprocess, 'Popen') as launch, \
                 patch.object(web_studio, 'open_dashboard') as open_tab:
                web_studio.launch_session(url, True, True)
                open_tab.assert_called_once_with(url)
                launch.assert_called_once()
                self.assertEqual(launch.call_args.args[0], [
                    str(web_studio.BLENDER), '--offline-mode', '--python',
                    str(web_studio.ROOT / 'blender' / 'start_tutor.py')
                ])
                env = launch.call_args.kwargs['env']
                self.assertEqual(env['ROOK_DASHBOARD'], url)
                self.assertEqual(env['ROOK_DATA_DIR'], 'local-session')

    def test_no_browser_no_blender(self):
        with patch.object(web_studio.subprocess, 'Popen') as launch, \
             patch.object(web_studio, 'open_dashboard') as open_tab:
            web_studio.launch_session('http://127.0.0.1:8769/', False, False)
            launch.assert_not_called()
            open_tab.assert_not_called()

    def test_dashboard_only(self):
        with patch.object(web_studio.subprocess, 'Popen') as launch, \
             patch.object(web_studio, 'open_dashboard') as open_tab:
            web_studio.launch_session('http://127.0.0.1:8766/', True, False)
            launch.assert_not_called()
            open_tab.assert_called_once_with('http://127.0.0.1:8766/')
