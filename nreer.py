import customtkinter as ctk
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from PIL import Image, ImageTk
import threading
import time
import logging
import os
import io
import base64
from datetime import datetime

# Cấu hình logging để giảm thiểu thông báo không cần thiết
os.environ['WDM_LOG_LEVEL'] = '0'
logging.getLogger('selenium').setLevel(logging.WARNING)
logging.getLogger('urllib3').setLevel(logging.WARNING)
logging.getLogger('selenium.webdriver').setLevel(logging.WARNING)

# Cấu hình giao diện CustomTkinter
ctk.set_appearance_mode("Dark")  # Chế độ tối
ctk.set_default_color_theme("dark-blue")  # Chủ đề màu

class TikTokBufferGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TikTok: @khangprokiller - Tool Buff Like Free 2025")
        self.root.geometry("650x780")
        self.root.resizable(False, False)
        
        self.driver = None
        self.running = False
        self.total_hearts = 0
        self.start_time = None
        self.captcha_answer = ctk.StringVar()
        self.video_url = ctk.StringVar()
        self.proxy_address = ctk.StringVar() # Thêm biến cho proxy
        self.captcha_event = threading.Event()
        self.session_count = 0
        self.setup_ui()
                
    def setup_ui(self):
        # Frame chính
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        header_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(10, 15))
        
        ctk.CTkLabel(
            header_frame, 
            text="Tool Buff Like TikTok Free 2025", 
            font=("Roboto", 20, "bold"),
            text_color="#FF0050"
        ).pack(side="left")
        
        ctk.CTkLabel(
            header_frame, 
            text="TikTok: @khangprokiller", 
            font=("Roboto", 12),
            text_color="gray"
        ).pack(side="right")

        # Input Frame
        input_frame = ctk.CTkFrame(main_frame)
        input_frame.pack(fill="x", pady=(0, 10))

        # URL Label & Entry
        ctk.CTkLabel(input_frame, text="TikTok Video URL:", font=("Roboto", 12, "bold")).pack(anchor="w", padx=10, pady=(10, 0))
        self.url_entry = ctk.CTkEntry(
            input_frame, 
            textvariable=self.video_url, 
            font=("Roboto", 12),
            placeholder_text="Dán link video TikTok vào đây..."
        )
        self.url_entry.pack(fill="x", padx=10, pady=(5, 10))

        # Proxy Label & Entry (Mới thêm)
        ctk.CTkLabel(input_frame, text="Proxy (Optional - IP:Port):", font=("Roboto", 12, "bold")).pack(anchor="w", padx=10, pady=(0, 0))
        self.proxy_entry = ctk.CTkEntry(
            input_frame, 
            textvariable=self.proxy_address, 
            font=("Roboto", 12),
            placeholder_text="Ví dụ: 127.0.0.1:8080"
        )
        self.proxy_entry.pack(fill="x", padx=10, pady=(5, 10))
        
        # Buttons
        control_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        control_frame.pack(fill="x", pady=10)
        
        self.start_btn = ctk.CTkButton(
            control_frame, 
            text="Chạy", 
            command=self.start_buffering, 
            fg_color="#008000", hover_color="#006400",
            width=120,
            height=40
        )
        self.start_btn.pack(side="left", padx=(10, 10), expand=True, fill="x")
        
        self.stop_btn = ctk.CTkButton(
            control_frame, 
            text="Dừng", 
            command=self.stop_buffering, 
            fg_color="#ff4c4c", hover_color="#cc0000",
            width=120,
            height=40,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=(0, 10), expand=True, fill="x")
        
        # Stats Frame
        stats_frame = ctk.CTkFrame(main_frame)
        stats_frame.pack(fill="x", pady=(0, 10))
        
        # Hearts
        hearts_container = ctk.CTkFrame(stats_frame)
        hearts_container.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        ctk.CTkLabel(hearts_container, text="Hearts", font=("Roboto", 12, "bold"), text_color="#FF0050").pack(pady=(5,0))
        self.hearts_label = ctk.CTkLabel(
            hearts_container, 
            text="0", 
            font=("Roboto", 24, "bold"),
            text_color="#FF0050"
        )
        self.hearts_label.pack(pady=5)
        
        # Time
        time_container = ctk.CTkFrame(stats_frame)
        time_container.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        ctk.CTkLabel(time_container, text="Time", font=("Roboto", 12, "bold"), text_color="#25F4EE").pack(pady=(5,0))
        self.time_label = ctk.CTkLabel(
            time_container, 
            text="00:00:00", 
            font=("Roboto", 24, "bold"),
            text_color="#25F4EE"
        )
        self.time_label.pack(pady=5)
        
        # Sessions
        session_container = ctk.CTkFrame(stats_frame)
        session_container.pack(side="left", fill="x", expand=True, padx=5, pady=5)
        ctk.CTkLabel(session_container, text="Sessions", font=("Roboto", 12, "bold"), text_color="#00f2ea").pack(pady=(5,0))
        self.session_label = ctk.CTkLabel(
            session_container, 
            text="0", 
            font=("Roboto", 24, "bold"),
            text_color="#00f2ea"
        )
        self.session_label.pack(pady=5)
        
        # Captcha Frame
        captcha_frame = ctk.CTkFrame(main_frame)
        captcha_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(captcha_frame, text="Captcha", font=("Roboto", 12, "bold"), text_color="orange").pack(anchor="w", padx=10, pady=(5,0))
        
        self.captcha_label = ctk.CTkLabel(
            captcha_frame, 
            text="Không phát hiện captcha",
            font=("Roboto", 10),
            text_color="gray"
        )
        self.captcha_label.pack(pady=5)
        
        captcha_input_frame = ctk.CTkFrame(captcha_frame, fg_color="transparent")
        captcha_input_frame.pack(fill="x", pady=5, padx=10)
        
        self.captcha_entry = ctk.CTkEntry(
            captcha_input_frame, 
            textvariable=self.captcha_answer, 
            placeholder_text="Nhập mã captcha...",
            state="disabled"
        )
        self.captcha_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.solve_btn = ctk.CTkButton(
            captcha_input_frame, 
            text="Gửi", 
            command=self.solve_captcha_clicked,
            fg_color="#3b8ed0", hover_color="#36719f",
            width=80, state="disabled"
        )
        self.solve_btn.pack(side="right")
        
        # Log Frame
        log_frame = ctk.CTkFrame(main_frame)
        log_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        ctk.CTkLabel(log_frame, text="Activity Log", font=("Roboto", 12, "bold")).pack(anchor="w", padx=10, pady=(5,0))
        
        self.log_text = ctk.CTkTextbox(
            log_frame, 
            height=10, 
            font=("Consolas", 10)
        )
        self.log_text.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        
        self.update_time()
        
    def log(self, message):
        self.log_text.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
        
    def update_time(self):
        if self.running and self.start_time:
            elapsed = datetime.now() - self.start_time
            hours, remainder = divmod(int(elapsed.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            self.time_label.configure(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        self.root.after(1000, self.update_time)
        
    def update_hearts(self, count=25):
        self.total_hearts += count
        self.hearts_label.configure(text=f"{self.total_hearts}")
        
    def update_session(self):
        self.session_count += 1
        self.session_label.configure(text=f"{self.session_count}")
        
    def show_captcha(self, img_data):
        try:
            img = Image.open(io.BytesIO(img_data))
            img = img.resize((200, 80), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.captcha_label.configure(image=photo, text="")
            self.captcha_label.image = photo
            self.captcha_entry.configure(state="normal")
            self.solve_btn.configure(state="normal")
            self.captcha_answer.set("")
            self.log("Đã phát hiện captcha! Vui lòng giải tay.")
        except Exception as e:
            self.log(str(e))
            
    def clear_captcha(self):
        self.captcha_label.configure(image="", text="Không phát hiện captcha")
        self.captcha_entry.configure(state="disabled")
        self.solve_btn.configure(state="disabled")
        self.captcha_answer.set("")
        
    def solve_captcha_clicked(self):
        if self.captcha_answer.get():
            self.captcha_event.set()
            self.log(f"Captcha đã nhập: {self.captcha_answer.get()}")
            
    def init_driver(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--log-level=3")
        options.add_argument("--silent")
        options.add_argument("--headless") # Chạy ẩn
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Thêm Proxy nếu có
        proxy = self.proxy_address.get().strip()
        if proxy:
            options.add_argument(f'--proxy-server={proxy}')
            self.log(f"Đang sử dụng Proxy: {proxy}")
        
        service = Service()
        self.driver = webdriver.Chrome(service=service, options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def solve_captcha(self):
        try:
            captcha_div = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.card.border-info.mb-3"))
            )
            try:
                captcha_img = captcha_div.find_element(By.TAG_NAME, "img")
                img_src = captcha_img.get_attribute("src")
                if img_src.startswith("data:image"):
                    img_data = base64.b64decode(img_src.split(",")[1])
                    self.show_captcha(img_data)
                else:
                    img_screenshot = captcha_img.screenshot_as_png
                    self.show_captcha(img_screenshot)
            except:
                return False
                
            self.captcha_event.clear()
            if not self.captcha_event.wait(timeout=180):  
                self.log("Hết thời gian giải quyết captcha!")
                self.clear_captcha()
                return False
                
            captcha_input = captcha_div.find_element(By.NAME, "captcha")
            captcha_input.clear()
            captcha_input.send_keys(self.captcha_answer.get().strip().lower())
            
            submit_button = captcha_div.find_element(By.CSS_SELECTOR, "button.btn.btn-dark")
            submit_button.click()
            
            self.log("Đang giải captcha..")
            time.sleep(3)
            self.clear_captcha()
            return True
            
        except TimeoutException:
            return False
        except Exception as e:
            self.log(str(e))
            return False
            
    def check_features(self):
        try:
            badges_div = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.card-body.text-dark.p-1"))
            )
            badges = badges_div.find_elements(By.TAG_NAME, "small")
            available_features = []
            for b in badges:
                text = b.text.split(":")[0].strip()
                icon = b.find_element(By.TAG_NAME, "i")
                if "fa-check" in icon.get_attribute("class"):
                    available_features.append(text)
            return available_features
        except:
            return []
            
    def click_use(self):
        try:
            use_button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn.btn-primary"))
            )
            use_button.click()
            return True
        except:
            return False
            
    def wait_countdown(self):
        try:
            countdown_div = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "div.countdown-circles"))
            )
            minutes = int(countdown_div.find_element(By.ID, "min").text)
            seconds = int(countdown_div.find_element(By.ID, "sec").text)
            total = minutes * 60 + seconds
            
            for remaining in range(total, 0, -1):
                if not self.running:
                    return False
                mins, secs = divmod(remaining, 60)
                self.log(f"Đang chờ - {mins:02d}:{secs:02d}")
                time.sleep(1)
            return True
        except:
            return False
            
    def enter_url_and_interact(self):
        try:
            url_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='search'][placeholder='Enter URL']"))
            )
            url_input.clear()
            url_input.send_keys(self.video_url.get())
            
            search_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            search_btn.click()
            time.sleep(3)
            
            try:
                ad_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[id^='lkfx']")
                for ad in ad_elements:
                    try:
                        self.driver.execute_script("arguments[0].style.display = 'none';", ad)
                    except:
                        pass
            except:
                pass
            
            heart_btn = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button[data-type='hearts']"))
            )
            self.driver.execute_script("arguments[0].click();", heart_btn)
            
            self.log("Đã tăng thành công 25 like!")
            self.update_hearts(25)
            self.update_session()
            return True
            
        except Exception as e:
            self.log(str(e))
            return False
            
    def buffer_loop(self):
        try:
            self.init_driver()
            self.log("Đang truy cập trang web..")
            self.driver.get("https://nreer.com/")
            
            while self.running:
                try:
                    if self.solve_captcha():
                        self.log("Giải captcha thành công!")
                    
                    features = self.check_features()
                    if not features:
                        self.driver.refresh()
                        time.sleep(5)
                        continue
                        
                    if "Hearts" not in features:
                        self.log("Chức năng đang bảo trì, vui lòng thử lại sau!")
                        break
                    
                    if self.click_use():
                        if self.wait_countdown():
                            self.driver.refresh()
                            time.sleep(3)
                            continue
                            
                        if self.enter_url_and_interact():
                            time.sleep(5)
                            self.driver.refresh()
                        else:
                            self.driver.refresh()
                            time.sleep(3)
                    else:
                        self.driver.refresh()
                        time.sleep(3)
                        
                except Exception as e:
                    time.sleep(10)
                    if self.running:
                        self.driver.refresh()
                        
        except Exception as e:
            self.log(str(e))
        finally:
            if self.driver:
                self.driver.quit()
            self.stop_buffering()
            
    def start_buffering(self):
        if not self.video_url.get() or "tiktok.com" not in self.video_url.get():
            # Sử dụng messagebox của tkinter cho CustomTkinter vẫn hoạt động tốt
            from tkinter import messagebox
            messagebox.showerror("Error", "Vui lòng nhập url video tiktok hợp lệ!")
            return
            
        self.running = True
        self.start_time = datetime.now()
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.url_entry.configure(state="disabled")
        self.proxy_entry.configure(state="disabled") # Khóa proxy khi đang chạy
        self.log("Bắt đầu chạy..")
        
        self.buffer_thread = threading.Thread(target=self.buffer_loop, daemon=True)
        self.buffer_thread.start()
        
    def stop_buffering(self):
        self.running = False
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.url_entry.configure(state="normal")
        self.proxy_entry.configure(state="normal") # Mở khóa proxy
        self.log("Đã dừng!")
        
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
            
    def on_closing(self):
        if self.running:
            from tkinter import messagebox
            if messagebox.askokcancel("Quit", "Chương trình đang chạy. Bạn có chắc chắn muốn thoát không?"):
                self.stop_buffering()
                self.root.destroy()
        else:
            self.root.destroy()

if __name__ == "__main__":
    root = ctk.CTk()
    app = TikTokBufferGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()