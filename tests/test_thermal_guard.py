import tempfile
import unittest
from pathlib import Path
from unittest import mock

import thermal_guard
from thermal_guard import thermal_action


class ThermalGuardTests(unittest.TestCase):
    def test_running_service_pauses_at_hot_threshold(self):
        self.assertIsNone(thermal_action(74.9, False))
        self.assertEqual(thermal_action(75.0, False), "pause")

    def test_guard_paused_service_resumes_only_when_cool(self):
        self.assertIsNone(thermal_action(65.1, True))
        self.assertEqual(thermal_action(65.0, True), "resume")

    def test_hysteresis_does_not_toggle_inside_band(self):
        self.assertIsNone(thermal_action(70.0, False))
        self.assertIsNone(thermal_action(70.0, True))

    def test_manually_restarted_service_is_protected_again(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "paused"
            marker.touch()
            with mock.patch.multiple(
                thermal_guard,
                PAUSED_MARKER=marker,
                read_temperature_c=mock.Mock(return_value=80.0),
                service_is_active=mock.Mock(return_value=True),
                control_service=mock.DEFAULT,
            ) as mocks:
                thermal_guard.check_once()
                mocks["control_service"].assert_called_once_with("stop")
            self.assertTrue(marker.exists())


if __name__ == "__main__":
    unittest.main()
