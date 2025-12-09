# gui/comparison_view.py
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import traceback
# NOTE: import algorithm modules lazily in create_algorithm to avoid import-time errors
# and to keep this module tolerant of missing algorithm implementations.
class ComparisonView:
    """Functional Two-Algorithm Comparison View (accepts parent and optional app)"""
    def __init__(self, parent, app=None):
        """
        parent: tkinter container where the view will be placed
        app: optional reference to MainWindow (useful if algorithms need callbacks)
        """
        self.parent = parent
        self.app = app
        self._running_thread = None
        self.setup_ui()

    def setup_ui(self):
        """Setup UI"""
        # Clear parent (if needed)
        for widget in self.parent.winfo_children():
            widget.destroy()

        title = ttk.Label(self.parent, text="Algorithm Comparison", style="Title.TLabel")
        title.pack(pady=12)

        desc_text = (
            "Compare synchronization algorithms on a short controlled run:\n"
            "• Throughput (CS entries/sec)\n"
            "• Fairness\n"
            "• Starvation / deadlock indications\n"
            "• Resource usage summary\n"
        )
        desc = tk.Label(self.parent, text=desc_text, bg="#1e1e1e", fg="#ffffff",
                        font=("Arial", 11), justify=tk.LEFT)
        desc.pack(pady=8, padx=20)

        # Frame
        options_frame = ttk.LabelFrame(self.parent, text="Select Algorithms", padding=12)
        options_frame.pack(fill=tk.X, padx=20, pady=12)

        algo_names = [
            "Mutex",
            "Semaphore",
            "Peterson's",
            "Test-and-Set",
            "Compare-and-Swap"
        ]

        ttk.Label(options_frame, text="Algorithm 1:").grid(row=0, column=0, sticky=tk.W, padx=6, pady=6)
        self.algo1_var = tk.StringVar(value="Mutex")
        ttk.Combobox(options_frame, textvariable=self.algo1_var, values=algo_names,
                     state="readonly", width=24).grid(row=0, column=1, padx=6, pady=6)

        ttk.Label(options_frame, text="Algorithm 2:").grid(row=1, column=0, sticky=tk.W, padx=6, pady=6)
        self.algo2_var = tk.StringVar(value="Semaphore")
        ttk.Combobox(options_frame, textvariable=self.algo2_var, values=algo_names,
                     state="readonly", width=24).grid(row=1, column=1, padx=6, pady=6)

        # Duration input
        ttk.Label(options_frame, text="Run Duration (sec):").grid(row=2, column=0, sticky=tk.W, padx=6, pady=6)
        self.duration_var = tk.IntVar(value=4)
        ttk.Spinbox(options_frame, from_=1, to=30, textvariable=self.duration_var, width=6).grid(row=2, column=1, sticky=tk.W, padx=6, pady=6)

        # Buttons
        btn_frame = ttk.Frame(options_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(btn_frame, text="Start Comparison", command=self.start_comparison).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Cancel / Stop", command=self.cancel_comparison).pack(side=tk.LEFT, padx=6)

        # Results
        results_frame = ttk.LabelFrame(self.parent, text="Comparison Results", padding=8)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(6, 20))

        self.results_text = tk.Text(results_frame, height=16, bg="#2d2d2d", fg="#ffffff", font=("Courier", 10))
        self.results_text.pack(fill=tk.BOTH, expand=True)

    # -----------------------------
    # Algorithm Factory (lazy imports)
    # -----------------------------
    def create_algorithm(self, name):
        """Return an instance of algorithm or raise/return None with message"""
        try:
            if name == "Mutex":
               from core.mutex_lock import MutexLock
               return MutexLock()
            if name == "Semaphore":
                from core.semaphore import SemaphoreAlgorithm
                return SemaphoreAlgorithm()
            if name == "Peterson's":
                from core.peterson import PetersonsAlgorithm
                return PetersonsAlgorithm()
            if name == "Test-and-Set":
                from core.test_and_set import TestAndSetAlgorithm
                return TestAndSetAlgorithm()
            if name == "Compare-and-Swap":
                from core.compare_and_swap import CompareAndSwapAlgorithm
                return CompareAndSwapAlgorithm()
        except Exception as e:
            # Provide helpful diagnostic in results area
            self.append_result(f"[ERROR] Failed to import/create algorithm '{name}': {e}\n{traceback.format_exc()}")
            return None

        return None

    # -----------------------------
    # Run / Compare Logic
    # -----------------------------
    def start_comparison(self):
        """Kick off comparison in a background thread."""
        if self._running_thread and self._running_thread.is_alive():
            messagebox.showinfo("Comparison", "Comparison already running.")
            return

        name1 = self.algo1_var.get()
        name2 = self.algo2_var.get()
        duration = max(1, int(self.duration_var.get()))

        if name1 == name2:
            if not messagebox.askyesno("Same algorithms", "You selected the same algorithm for both. Continue?"):
                return

        self.results_text.delete("1.0", tk.END)
        self.append_result(f"Starting comparison: {name1} vs {name2} (duration: {duration}s)\n")

        self._running_thread = threading.Thread(target=self._perform_comparison_thread, args=(name1, name2, duration), daemon=True)
        self._running_thread.start()

    def cancel_comparison(self):
        """Best-effort cancellation: stop any running algorithms by setting flags if supported."""
        # We don't have direct handles to running algos here beyond the thread.
        # If the thread is alive, attempt to notify via app (if provided), otherwise just inform user.
        if self._running_thread and self._running_thread.is_alive():
            self.append_result("Cancellation requested. Waiting for current run to stop...\n")
            # nothing else guaranteed — rely on algorithms' stop methods being called in finally block
        else:
            self.append_result("No active comparison running.\n")

    def _perform_comparison_thread(self, name1, name2, duration):
        """Background thread to run algorithms in sequence and compare."""
        a1 = self.create_algorithm(name1)
        a2 = self.create_algorithm(name2)

        if a1 is None or a2 is None:
            self.append_result("Aborting comparison due to import/creation errors.\n")
            return

        # If app/main window provides logging callback, set it
        try:
            if hasattr(a1, "set_log_callback") and self.app and hasattr(self.app, "log"):
                a1.set_log_callback(self.app.log)
            if hasattr(a2, "set_log_callback") and self.app and hasattr(self.app, "log"):
                a2.set_log_callback(self.app.log)
        except Exception:
            # Non-fatal - continue
            pass

        # Run each algorithm for `duration` seconds and collect statistics
        stats1 = self._run_algorithm_for_test(a1, duration, label=name1)
        stats2 = self._run_algorithm_for_test(a2, duration, label=name2)

        # Compute comparison metrics
        total1 = stats1.get("total_entries", stats1.get("total_accesses", 0))
        total2 = stats2.get("total_entries", stats2.get("total_accesses", 0))

        fairness1 = self.compute_fairness(stats1)
        fairness2 = self.compute_fairness(stats2)

        deadlock1 = "Yes" if total1 == 0 else "No"
        deadlock2 = "Yes" if total2 == 0 else "No"

        throughput1 = total1 / float(duration) if duration > 0 else 0.0
        throughput2 = total2 / float(duration) if duration > 0 else 0.0

        summary = (
            f"\n================= Algorithm Comparison =================\n\n"
            f"ALGORITHM 1: {name1}\n"
            f"----------------------------------------------------\n"
            f"Total CS Entries        : {total1}\n"
            f"Throughput              : {throughput1:.3f} entries/sec\n"
            f"Fairness Score          : {fairness1}\n"
            f"Deadlock Detected       : {deadlock1}\n\n"
            f"ALGORITHM 2: {name2}\n"
            f"----------------------------------------------------\n"
            f"Total CS Entries        : {total2}\n"
            f"Throughput              : {throughput2:.3f} entries/sec\n"
            f"Fairness Score          : {fairness2}\n"
            f"Deadlock Detected       : {deadlock2}\n\n"
            f"================= Conclusion =================\n\n"
            f"● Higher Throughput  : {name1 if throughput1 > throughput2 else name2}\n"
            f"● More Fair          : {name1 if fairness1 > fairness2 else name2}\n"
            f"● No Deadlock        : {name1 if deadlock1 == 'No' else name2}\n"
            f"\n(Values based on a {duration}-second controlled simulation)\n"
        )

        self.append_result(summary)

    # -----------------------------
    # Helper: run single algorithm and return stats
    # -----------------------------
    def _run_algorithm_for_test(self, algo, duration, label="Algorithm"):
        """Initialize, start, sleep for duration, stop, and return stats dict."""
        stats = {}
        self.append_result(f"[{label}] Preparing...\n")
        try:
            if hasattr(algo, "initialize"):
                try:
                    algo.initialize()
                except TypeError:
                    # Maybe initialize expects args; ignore and continue
                    pass
            if hasattr(algo, "start"):
                try:
                    algo.start()
                except Exception as e:
                    self.append_result(f"[{label}] start() raised: {e}\n{traceback.format_exc()}\n")
                    # attempt to stop to be safe and return empty stats
                    try:
                        if hasattr(algo, "stop"):
                            algo.stop()
                    except Exception:
                        pass
                    return {}
            # Let it run for `duration` seconds
            self.append_result(f"[{label}] Running for {duration}s...\n")
            elapsed = 0.0
            while elapsed < duration:
                time.sleep(0.2)
                elapsed += 0.2
            # After run, attempt to stop
            if hasattr(algo, "stop"):
                try:
                    algo.stop()
                except Exception as e:
                    self.append_result(f"[{label}] stop() raised: {e}\n")
            # Collect statistics
            if hasattr(algo, "get_statistics"):
                try:
                    stats = algo.get_statistics() or {}
                except Exception as e:
                    self.append_result(f"[{label}] get_statistics() raised: {e}\n{traceback.format_exc()}\n")
                    stats = {}
            else:
                # Attempt common fields inspection
                stats = {}
                if hasattr(algo, "processes"):
                    try:
                        stats["critical_section_counts"] = [getattr(p, "critical_section_count", 0) for p in getattr(algo, "processes", [])]
                        stats["total_entries"] = sum(stats["critical_section_counts"])
                    except Exception:
                        pass
        except Exception as e:
            self.append_result(f"[{label}] Unexpected error: {e}\n{traceback.format_exc()}\n")
        finally:
            # Always try to stop algorithm (best effort)
            try:
                if hasattr(algo, "stop"):
                    algo.stop()
            except Exception:
                pass

        self.append_result(f"[{label}] Done. Collected stats keys: {', '.join(stats.keys()) if stats else 'none'}\n")
        return stats

    # -----------------------------
    # Utility
    # -----------------------------
    def compute_fairness(self, stats):
        """Compute fairness score (1.0 = perfectly fair, 0 = totally unfair/no entries)."""
        counts = []
        if "critical_section_counts" in stats:
            counts = stats.get("critical_section_counts", [])
        elif "resource_access_counts" in stats:
            counts = stats.get("resource_access_counts", [])
        elif "process_entries" in stats:
            counts = stats.get("process_entries", [])

        if not counts:
            # If algorithm reports only total_entries, try to assume 1 process vs rest (fallback)
            total = stats.get("total_entries", stats.get("total_accesses", 0))
            return 0.0 if total == 0 else 1.0

        total = sum(counts)
        if total == 0:
            return 0.0
        diff = max(counts) - min(counts)
        # fairness in [0,1], 1 = perfect equal
        return round(1 - (diff / total), 3)

    def append_result(self, text):
        """Append text to results area in thread-safe manner."""
        def _append():
            self.results_text.insert(tk.END, text)
            self.results_text.see(tk.END)
        try:
            self.results_text.after(0, _append)
        except Exception:
            # best-effort append if .after fails
            self.results_text.insert(tk.END, text)
            self.results_text.see(tk.END)

    def destroy(self):
        """Called when switching views — best effort to stop any running comparison."""
        # Nothing special required; running threads will finish their run and call stop().
        # If you want immediate termination you could add flags to signal thread to abort earlier.
        pass
