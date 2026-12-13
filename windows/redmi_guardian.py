import json
import subprocess
import threading
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path

APP_TITLE = "Redmi Guardian"

def run_cmd(args, timeout=20):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except FileNotFoundError:
        return 127, "ADB not found. Install Android SDK Platform-Tools or add adb.exe to PATH."
    except subprocess.TimeoutExpired:
        return 124, "Command timed out."

class GuardianApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Redmi Guardian — Windows")
        self.root.geometry("860x620")
        self.root.minsize(720, 520)
        self.root.configure(bg="#0b1220")
        self.report = {}
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TFrame", background="#0b1220")
        self.style.configure("TLabel", background="#0b1220", foreground="#e5edf8", font=("Segoe UI", 10))
        self.style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#62b5ff")
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        self.build_ui()

    def build_ui(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="REDMI GUARDIAN", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Read-only Android health diagnostics • Windows companion").pack(anchor="w", pady=(2, 12))
        bar = ttk.Frame(outer)
        bar.pack(fill="x", pady=(0, 10))
        ttk.Button(bar, text="Connect / Scan", command=self.scan).pack(side="left")
        ttk.Button(bar, text="Save report", command=self.save_report).pack(side="left", padx=8)
        self.status = ttk.Label(bar, text="Connect your phone with USB debugging enabled.")
        self.status.pack(side="left", padx=12)
        self.output = tk.Text(outer, bg="#111c2e", fg="#dbeafe", insertbackground="white",
                              relief="flat", wrap="word", font=("Consolas", 10), padx=12, pady=12)
        self.output.pack(fill="both", expand=True)
        self.write("Welcome to Redmi Guardian.\n\nThis tool runs read-only ADB diagnostics. It does not repair hardware, remove apps, or modify Android settings.\n")

    def write(self, text):
        self.output.insert("end", text)
        self.output.see("end")

    def adb(self, *args, timeout=20):
        adb_path = shutil.which("adb")
        if not adb_path:
            candidate = Path.home() / "Downloads" / "platform-tools-latest-windows" / "platform-tools" / "adb.exe"
            if candidate.exists():
                adb_path = str(candidate)
        if not adb_path:
            return 127, "ADB not found. Install Android SDK Platform-Tools or add adb.exe to PATH."
        return run_cmd([adb_path, *args], timeout)

    def scan(self):
        self.status.config(text="Scanning…")
        self.output.delete("1.0", "end")
        self.write("REDMI GUARDIAN DIAGNOSTIC REPORT\n")
        self.write("Generated: " + datetime.now().astimezone().isoformat(timespec="seconds") + "\n")
        self.write("=" * 68 + "\n")
        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self):
        report = {"generated": datetime.now().astimezone().isoformat(), "sections": {}}
        rc, devices = self.adb("devices")
        report["sections"]["adb_devices"] = devices
        serials = [line.split()[0] for line in devices.splitlines()[1:] if len(line.split()) >= 2 and line.split()[1] == "device"]
        if not serials:
            self.root.after(0, lambda: self._finish(report, "No authorized ADB device found.\n" + devices))
            return
        serial = serials[0]
        report["serial"] = serial
        commands = {
            "Device": ["shell", "getprop", "ro.product.model"],
            "Android version": ["shell", "getprop", "ro.build.version.release"],
            "Build fingerprint": ["shell", "getprop", "ro.build.fingerprint"],
            "MIUI version": ["shell", "getprop", "ro.miui.ui.version.name"],
            "Battery": ["shell", "dumpsys", "battery"],
            "Storage": ["shell", "df", "-h", "/data"],
            "Memory": ["shell", "cat", "/proc/meminfo"],
            "Verified boot": ["shell", "getprop", "ro.boot.verifiedbootstate"],
            "Bootloader lock": ["shell", "getprop", "ro.boot.flash.locked"],
        }
        for label, args in commands.items():
            code, out = self.adb("-s", serial, *args)
            report["sections"][label] = {"return_code": code, "output": out[:16000]}
        code, logs = self.adb("-s", serial, "logcat", "-d", "-t", "500", "*:E", timeout=30)
        report["sections"]["Recent error-level log lines"] = {"return_code": code, "output": logs[-20000:]}
        self.root.after(0, lambda: self._finish(report, self.format_report(report)))

    def format_report(self, report):
        chunks = [f"Device serial: {report.get('serial', 'unknown')}\n"]
        for name, value in report["sections"].items():
            chunks.append(f"\n--- {name} ---\n")
            if isinstance(value, dict):
                chunks.append(value.get("output", ""))
            else:
                chunks.append(value)
        chunks.append("\n\nInterpretation note: log entries and memory values need context. A warning is not automatically a fault.\n")
        chunks.append("Privacy: review the report before sharing; logs may contain identifiers or private app details.\n")
        return "".join(chunks)

    def _finish(self, report, text):
        self.report = report
        self.write(text)
        self.status.config(text="Scan complete" if report.get("serial") else "Connection not ready")

    def save_report(self):
        if not self.report:
            messagebox.showinfo("Redmi Guardian", "Run a scan first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json",
            filetypes=[("JSON report", "*.json"), ("Text file", "*.txt")],
            initialfile="RedmiGuardian-report")
        if not path:
            return
        try:
            if path.lower().endswith(".txt"):
                Path(path).write_text(self.output.get("1.0", "end"), encoding="utf-8")
            else:
                Path(path).write_text(json.dumps(self.report, ensure_ascii=False, indent=2), encoding="utf-8")
            messagebox.showinfo("Redmi Guardian", "Report saved.")
        except OSError as exc:
            messagebox.showerror("Save failed", str(exc))

if __name__ == "__main__":
    root = tk.Tk()
    GuardianApp(root)
    root.mainloop()
