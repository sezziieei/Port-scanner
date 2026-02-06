import socket
import threading
import tkinter as tk
from tkinter import messagebox

# ---------------- INPUT VALIDATOR CLASS ----------------
class InputValidator:
    def is_valid_ip(self, ip):
        parts = ip.split(".")
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit():
                return False
            if int(part) < 0 or int(part) > 255:
                return False
        return True

    def is_valid_port(self, port):
        if not port.isdigit():
            return False
        port = int(port)
        return 0 <= port <= 65535


# ---------------- PORT SCANNER CLASS ----------------
class PortScanner:
    def __init__(self, target_ip, start_port, end_port, stop_event):
        self.target_ip = target_ip
        self.start_port = start_port
        self.end_port = end_port
        self.stop_event = stop_event

        self.open_ports = []
        self.services = {}

        self.common_services = {
            20: "FTP-Data",
            21: "FTP",
            22: "SSH",
            23: "Telnet",
            25: "SMTP",
            53: "DNS",
            69: "TFTP",
            80: "HTTP",
            110: "POP3",
            123: "NTP",
            143: "IMAP",
            161: "SNMP",
            389: "LDAP",
            443: "HTTPS",
            445: "SMB",
            3306: "MySQL",
            3389: "RDP",
            5900: "VNC",
            6379: "Redis",
            8080: "HTTP-Alt"
        }

    def scan_port(self, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex((self.target_ip, port))

            if result == 0:
                self.open_ports.append(port)
                service = self.common_services.get(port, "Unknown Service")
                self.services[port] = service

            sock.close()
        except:
            pass

    def start_scan(self, output_box):
        for port in range(self.start_port, self.end_port + 1):
            if self.stop_event.is_set():
                output_box.insert(tk.END, "\nScan stopped by user.\n")
                return

            self.scan_port(port)

        output_box.insert(tk.END, "\nScan Finished!\n")
        output_box.insert(tk.END, f"Total Open Ports: {len(self.open_ports)}\n\n")

        if self.open_ports:
            output_box.insert(tk.END, "Open Ports and Services:\n")
            for port in self.open_ports:
                output_box.insert(
                    tk.END,
                    f"Port {port} → {self.services[port]}\n"
                )
        else:
            output_box.insert(tk.END, "No open ports found.\n")


# ---------------- GUI CLASS ----------------
class PortScannerGUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Simple Port Scanner")
        self.window.geometry("550x600")

        messagebox.showinfo(
            "Welcome",
            "Hi there 👋\nWelcome to the Simple Port Scanner"
        )

        self.validator = InputValidator()
        self.stop_event = threading.Event()
        self.scan_thread = None

        self.create_widgets()
        self.window.mainloop()

    def create_widgets(self):
        tk.Label(self.window, text="Target IP Address").pack()
        self.ip_entry = tk.Entry(self.window)
        self.ip_entry.pack()

        tk.Label(self.window, text="Start Port").pack()
        self.start_port_entry = tk.Entry(self.window)
        self.start_port_entry.pack()

        tk.Label(self.window, text="End Port").pack()
        self.end_port_entry = tk.Entry(self.window)
        self.end_port_entry.pack()

        tk.Button(
            self.window,
            text="Start Scan",
            command=self.start_scan
        ).pack(pady=5)

        tk.Button(
            self.window,
            text="Stop Scan",
            command=self.stop_scan
        ).pack(pady=5)

        self.output_box = tk.Text(self.window, height=18)
        self.output_box.pack()

        self.output_box.insert(
            tk.END,
            "Hi there 👋\n"
            "Welcome to the Simple Port Scanner\n"
            "Please enter the target IP address and port range to begin.\n\n"
        )

    def start_scan(self):
        self.output_box.delete(1.0, tk.END)
        self.stop_event.clear()

        ip = self.ip_entry.get()
        start_port = self.start_port_entry.get()
        end_port = self.end_port_entry.get()

        if not self.validator.is_valid_ip(ip):
            messagebox.showerror("Error", "Invalid IP Address")
            return

        if not self.validator.is_valid_port(start_port) or not self.validator.is_valid_port(end_port):
            messagebox.showerror("Error", "Invalid Port Number")
            return

        start_port = int(start_port)
        end_port = int(end_port)

        self.output_box.insert(tk.END, f"Scanning {ip}...\n\n")

        scanner = PortScanner(ip, start_port, end_port, self.stop_event)

        self.scan_thread = threading.Thread(
            target=scanner.start_scan,
            args=(self.output_box,)
        )
        self.scan_thread.start()

    def stop_scan(self):
        if self.scan_thread and self.scan_thread.is_alive():
            self.stop_event.set()


# ---------------- MAIN ----------------
if __name__ == "__main__":
    PortScannerGUI()
