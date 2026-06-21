import unittest
from unittest.mock import patch, Mock
from timer import TimeApp

class TestTimeAppLifeCycle(unittest.TestCase):
    @patch('customtkinter.CTk.mainloop', return_value=None)
    def setUp(self, mock_mainloop):
        self.app = TimeApp()
        
        self.mock_display_configure = Mock()
        self.mock_btn_configure = Mock()
        
        self.app.display_label.configure = self.mock_display_configure
        self.app.start_btn.configure = self.mock_btn_configure

    def test_full_reset_cycle(self):
        self.app.is_running = False
        
        self.app.stop_action()
        
        self.mock_display_configure.assert_called_with(text="00:00", text_color="#ffffff")

    def test_consecutive_valid_and_invalid_inputs(self):
        self.app.min_input.get = Mock(return_value="буквы")
        self.app.sec_input.get = Mock(return_value="")
        
        self.app.start_thread()
        
        self.mock_display_configure.assert_called_with(text="Ошибка", text_color="#e74c3c")

    @patch('time.sleep', return_value=None)
    def test_timer_completion_releases_button(self, mock_sleep):
        self.app.core.format_time = Mock(return_value="00:00")
        
        self.app.run_timer(2)
        
        self.mock_btn_configure.assert_called_with(state="normal")
        self.assertFalse(self.app.is_running)

if __name__ == "__main__":
    unittest.main()
