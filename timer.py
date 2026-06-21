import os
import sys
import time
import threading
import customtkinter as ctk

class TimeCore:
    """
    >>> core = TimeCore()
    >>> core.to_total_seconds(5, 30)
    330
    
    >>> core.to_total_seconds(0, 0)
    0
    
    >>> core.to_total_seconds(100, 0)
    6000
    """
    def to_total_seconds(self, minutes: int, seconds: int) -> int:
        if minutes < 0 or seconds < 0:
            raise ValueError("Значения времени не могут быть отрицательными")
        return (minutes * 60) + seconds

    def format_time(self, total_seconds: int) -> str:
        if total_seconds < 0:
            return "00:00"
        mins, secs = divmod(total_seconds, 60)
        return f"{mins:02d}:{secs:02d}"


class TimeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.core = TimeCore()
        self.is_running = False
        self.stop_requested = False
        self.current_mode = "Таймер"
        
        self.title("Timer & Stopwatch")
        self.geometry("450x550")
        ctk.set_appearance_mode("Dark")
        
        self.title_label = ctk.CTkLabel(self, text="⏰", font=ctk.CTkFont(size=28, weight="bold"))
        self.title_label.pack(pady=15)
        
        self.mode_switch = ctk.CTkSegmentedButton(
            self, values=["Таймер", "Секундомер"], command=self.change_mode, font=ctk.CTkFont(size=14)
        )
        self.mode_switch.pack(pady=10)
        self.mode_switch.set("Таймер")
        
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(pady=15)
        
        self.setup_inputs_ui()
        self.setup_display_ui()
        self.setup_controls_ui()

    def change_mode(self, mode):
        if self.is_running:
            self.stop_action()
        self.current_mode = mode
        if mode == "Таймер":
            self.min_input.configure(placeholder_text="Мин")
            self.sec_input.configure(placeholder_text="Сек")
        else:
            self.min_input.configure(placeholder_text="Цель Мин")
            self.sec_input.configure(placeholder_text="Цель Сек")

    def setup_inputs_ui(self):
        self.min_input = ctk.CTkEntry(self.input_frame, placeholder_text="Мин", width=80, justify="center")
        self.min_input.pack(side="left", padx=5)
        
        self.colon_label = ctk.CTkLabel(self.input_frame, text=":", font=ctk.CTkFont(size=18, weight="bold"))
        self.colon_label.pack(side="left", padx=2)
        
        self.sec_input = ctk.CTkEntry(self.input_frame, placeholder_text="Сек", width=80, justify="center")
        self.sec_input.pack(side="left", padx=5)

    def setup_display_ui(self):
        self.display_label = ctk.CTkLabel(self, text="00:00", font=ctk.CTkFont(size=64, weight="bold"))
        self.display_label.pack(pady=25)

    def setup_controls_ui(self):
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=10)
        
        self.start_btn = ctk.CTkButton(self.btn_frame, text="Старт", command=self.start_thread, fg_color="#2ecc71", width=120)
        self.start_btn.pack(side="left", padx=10)
        
        self.stop_btn = ctk.CTkButton(self.btn_frame, text="Стоп/Сброс", command=self.stop_action, fg_color="#e74c3c", width=120)
        self.stop_btn.pack(side="left", padx=10)

    def send_system_notification(self, title: str, message: str):
        if sys.platform == "win32":
            powershell_cmd = (
                f"[void] [System.Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms'); "
                f"$objNotifyIcon = New-Object System.Windows.Forms.NotifyIcon; "
                f"$objNotifyIcon.Icon = [System.Drawing.SystemIcons]::Information; "
                f"$objNotifyIcon.BalloonTipTitle = '{title}'; "
                f"$objNotifyIcon.BalloonTipText = '{message}'; "
                f"$objNotifyIcon.Visible = $True; "
                f"$objNotifyIcon.ShowBalloonTip(5000)"
            )
            os.system(f'powershell -Command "{powershell_cmd}"')
        elif sys.platform == "darwin":
            os.system(f"osascript -e 'display notification \"{message}\" with title \"{title}\"'")
        else:
            os.system(f'notify-send "{title}" "{message}"')

    def start_thread(self):
        if not self.is_running:
            try:
                mins = int(self.min_input.get() or 0)
                secs = int(self.sec_input.get() or 0)
                total = self.core.to_total_seconds(mins, secs)
                
                self.stop_requested = False
                if self.current_mode == "Таймер":
                    threading.Thread(target=self.run_timer, args=(total,), daemon=True).start()
                else:
                    threading.Thread(target=self.run_stopwatch, args=(total,), daemon=True).start()
            except ValueError:
                self.display_label.configure(text="Ошибка", text_color="#e74c3c")

    def stop_action(self):
        if self.is_running:
            self.stop_requested = True
        else:
            self.display_label.configure(text="00:00", text_color="#ffffff")

    def run_timer(self, total_seconds: int):
        self.is_running = True
        self.start_btn.configure(state="disabled")
        self.display_label.configure(text_color="#3498db")
        
        current = total_seconds
        while current >= 0 and not self.stop_requested:
            self.display_label.configure(text=self.core.format_time(current))
            if current > 0:
                time.sleep(1)
            current -= 1
            
        if self.stop_requested:
            self.display_label.configure(text_color="#e67e22")
        else:
            self.display_label.configure(text="00:00", text_color="#2ecc71")
            self.send_system_notification("Таймер", "Время вышло!")
            
        self.is_running = False
        self.start_btn.configure(state="normal")

    def run_stopwatch(self, target_seconds: int):
        self.is_running = True
        self.start_btn.configure(state="disabled")
        self.display_label.configure(text_color="#e67e22")
        
        current = 0
        while current <= target_seconds and not self.stop_requested:
            self.display_label.configure(text=self.core.format_time(current))
            if current < target_seconds:
                time.sleep(1)
            current += 1
            
        if not self.stop_requested:
            self.display_label.configure(text_color="#2ecc71")
            self.send_system_notification("Секундомер", f"Цель в {target_seconds} сек. достигнута!")
            
        self.is_running = False
        self.start_btn.configure(state="normal")


if __name__ == "__main__":
    if "--test" in sys.argv:
        import doctest
        print("Запуск doctest...")
        doctest.testmod(verbose=True)
        sys.exit()

    app = TimeApp()
    app.mainloop()
