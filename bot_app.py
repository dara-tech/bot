#!/usr/bin/env python3
"""
MacOS GUI Application for Ad Bot
Native Mac app with PyQt6
"""

import sys
import json
import asyncio
import threading
import random
from pathlib import Path
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QProgressBar, QTextEdit, QGroupBox,
    QLineEdit, QSpinBox, QCheckBox, QTabWidget, QTableWidget,
    QTableWidgetItem, QMessageBox, QFileDialog
)
from PyQt6.QtCore import QTimer, Qt, pyqtSignal, QObject, QThread
from PyQt6.QtGui import QFont, QIcon
import logging
import io

# Import bot
from bot import AdBot


class LogHandler(logging.Handler):
    """Custom logging handler that emits to Qt signal"""
    def __init__(self, signal):
        super().__init__()
        self.signal = signal
    
    def emit(self, record):
        msg = self.format(record)
        self.signal.emit(msg)


class BotWorker(QObject):
    """Worker thread for running the bot"""
    finished = pyqtSignal()
    error = pyqtSignal(str)
    progress = pyqtSignal(dict)
    
    def __init__(self, config_file="config.json"):
        super().__init__()
        self.config_file = config_file
        self.bot = None
        self.running = False
        
    def run(self):
        """Run the bot in async event loop"""
        try:
            self.bot = AdBot(self.config_file)
            self.bot.load_proxies()
            
            urls = self.bot.config.get("target_urls", [])
            countries = self.bot.config.get("countries", ["US"])
            
            if not urls:
                self.error.emit("No target URLs configured")
                return
            
            self.running = True
            
            # Run bot in async loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._run_bot(urls, countries))
            
        except Exception as e:
            self.error.emit(str(e))
        finally:
            self.finished.emit()
    
    async def _run_bot(self, urls, countries):
        """Run bot with progress updates"""
        total_visits = self.bot.config.get("total_visits", 0)
        report_interval = self.bot.config.get("report_interval", 100)
        
        visit_count = 0
        
        try:
            while self.running:
                if total_visits > 0 and self.bot.stats.total_visits >= total_visits:
                    self.progress.emit({
                        "total_visits": self.bot.stats.total_visits,
                        "successful": self.bot.stats.successful_visits,
                        "failed": self.bot.stats.failed_visits,
                        "ads_found": self.bot.stats.total_ads_found,
                        "ads_clicked": self.bot.stats.total_ads_clicked,
                        "progress": 100
                    })
                    break
                
                url = urls[0] if len(urls) == 1 else urls[visit_count % len(urls)]
                country = countries[visit_count % len(countries)] if countries else None
                
                self.bot.stats.total_visits += 1
                visit_count += 1
                
                # Log visit start
                logging.info(f"Visit #{self.bot.stats.total_visits} | {url} from {country or 'random'}")
                
                try:
                    success = await self.bot.run_session(url, country)
                    if success:
                        self.bot._save_progress()
                        logging.info(f"Visit #{self.bot.stats.total_visits} completed successfully")
                except Exception as e:
                    logging.error(f"Session failed: {e}")
                    self.bot._save_progress()
                
                # Emit progress update
                if visit_count % 10 == 0 or visit_count % report_interval == 0:
                    self.progress.emit({
                        "total_visits": self.bot.stats.total_visits,
                        "successful": self.bot.stats.successful_visits,
                        "failed": self.bot.stats.failed_visits,
                        "ads_found": self.bot.stats.total_ads_found,
                        "ads_clicked": self.bot.stats.total_ads_clicked,
                        "progress": (self.bot.stats.total_visits / total_visits * 100) if total_visits > 0 else 0
                    })
                
                # Delay between sessions
                delay_min = self.bot.config.get("session_delay_min", 15)
                delay_max = self.bot.config.get("session_delay_max", 45)
                wait_time = random.uniform(delay_min, delay_max)
                
                # Check if still running during wait
                wait_steps = int(wait_time * 10)
                for _ in range(wait_steps):
                    if not self.running:
                        break
                    await asyncio.sleep(0.1)
                
        except Exception as e:
            self.error.emit(str(e))
    
    def stop(self):
        """Stop the bot"""
        self.running = False
        if self.bot:
            self.bot._save_progress()
            self.bot._save_stats()


class BotApp(QMainWindow):
    """Main application window"""
    log_signal = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.config_file = "config.json"
        self.worker_thread = None
        self.worker = None
        self.logs_text = None  # Initialize before setup_logging
        self.init_ui()  # Create UI first (creates logs_text)
        self.setup_logging()  # Setup logging after UI is created
        self.load_config()
        self.setup_timer()
        
    def init_ui(self):
        """Initialize the UI"""
        self.setWindowTitle("Ad Bot Controller")
        self.setGeometry(100, 100, 900, 700)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Create tabs
        tabs = QTabWidget()
        
        # Dashboard tab
        dashboard_tab = self.create_dashboard_tab()
        tabs.addTab(dashboard_tab, "Dashboard")
        
        # Configuration tab
        config_tab = self.create_config_tab()
        tabs.addTab(config_tab, "Configuration")
        
        # Statistics tab
        stats_tab = self.create_stats_tab()
        tabs.addTab(stats_tab, "Statistics")
        
        # Logs tab
        logs_tab = self.create_logs_tab()
        tabs.addTab(logs_tab, "Logs")
        
        layout.addWidget(tabs)
        
        # Control buttons
        control_layout = QHBoxLayout()
        self.start_btn = QPushButton("Start Bot")
        self.start_btn.clicked.connect(self.start_bot)
        self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        
        self.stop_btn = QPushButton("Stop Bot")
        self.stop_btn.clicked.connect(self.stop_bot)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("background-color: #f44336; color: white; font-weight: bold; padding: 10px;")
        
        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.stop_btn)
        control_layout.addStretch()
        
        layout.addLayout(control_layout)
        
    def create_dashboard_tab(self):
        """Create dashboard tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Status
        status_group = QGroupBox("Status")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("Ready")
        self.status_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        status_layout.addWidget(self.status_label)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # Progress
        progress_group = QGroupBox("Progress")
        progress_layout = QVBoxLayout()
        
        self.progress_label = QLabel("0 / 0 visits")
        self.progress_label.setFont(QFont("Arial", 12))
        progress_layout.addWidget(self.progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        progress_layout.addWidget(self.progress_bar)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # Stats grid
        stats_group = QGroupBox("Statistics")
        stats_layout = QVBoxLayout()
        
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(2)
        self.stats_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.stats_table.horizontalHeader().setStretchLastSection(True)
        self.stats_table.setRowCount(6)
        
        self.stats_table.setItem(0, 0, QTableWidgetItem("Total Visits"))
        self.stats_table.setItem(1, 0, QTableWidgetItem("Successful"))
        self.stats_table.setItem(2, 0, QTableWidgetItem("Failed"))
        self.stats_table.setItem(3, 0, QTableWidgetItem("Success Rate"))
        self.stats_table.setItem(4, 0, QTableWidgetItem("Ads Found"))
        self.stats_table.setItem(5, 0, QTableWidgetItem("Ads Clicked"))
        
        for i in range(6):
            self.stats_table.setItem(i, 1, QTableWidgetItem("0"))
        
        stats_layout.addWidget(self.stats_table)
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        layout.addStretch()
        return widget
    
    def create_config_tab(self):
        """Create configuration tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Target URLs
        urls_group = QGroupBox("Target URLs")
        urls_layout = QVBoxLayout()
        self.urls_text = QTextEdit()
        self.urls_text.setPlaceholderText("Enter URLs, one per line")
        urls_layout.addWidget(self.urls_text)
        urls_group.setLayout(urls_layout)
        layout.addWidget(urls_group)
        
        # Visit settings
        visits_group = QGroupBox("Visit Settings")
        visits_layout = QVBoxLayout()
        
        visits_row = QHBoxLayout()
        visits_row.addWidget(QLabel("Total Visits:"))
        self.total_visits_spin = QSpinBox()
        self.total_visits_spin.setMinimum(0)
        self.total_visits_spin.setMaximum(1000000)
        self.total_visits_spin.setValue(10000)
        visits_row.addWidget(self.total_visits_spin)
        visits_row.addStretch()
        visits_layout.addLayout(visits_row)
        
        delay_row = QHBoxLayout()
        delay_row.addWidget(QLabel("Session Delay (min):"))
        self.delay_min_spin = QSpinBox()
        self.delay_min_spin.setMinimum(1)
        self.delay_min_spin.setMaximum(300)
        self.delay_min_spin.setValue(15)
        delay_row.addWidget(self.delay_min_spin)
        
        delay_row.addWidget(QLabel("max:"))
        self.delay_max_spin = QSpinBox()
        self.delay_max_spin.setMinimum(1)
        self.delay_max_spin.setMaximum(300)
        self.delay_max_spin.setValue(45)
        delay_row.addWidget(self.delay_max_spin)
        delay_row.addStretch()
        visits_layout.addLayout(delay_row)
        
        visits_group.setLayout(visits_layout)
        layout.addWidget(visits_group)
        
        # Options
        options_group = QGroupBox("Options")
        options_layout = QVBoxLayout()
        
        self.headless_check = QCheckBox("Headless Mode")
        self.headless_check.setChecked(True)
        options_layout.addWidget(self.headless_check)
        
        self.save_progress_check = QCheckBox("Save Progress")
        self.save_progress_check.setChecked(True)
        options_layout.addWidget(self.save_progress_check)
        
        options_group.setLayout(options_layout)
        layout.addWidget(options_group)
        
        # Save button
        save_btn = QPushButton("Save Configuration")
        save_btn.clicked.connect(self.save_config)
        save_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 8px;")
        layout.addWidget(save_btn)
        
        layout.addStretch()
        return widget
    
    def create_stats_tab(self):
        """Create statistics tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Detailed stats table
        self.detailed_stats_table = QTableWidget()
        self.detailed_stats_table.setColumnCount(2)
        self.detailed_stats_table.setHorizontalHeaderLabels(["Statistic", "Value"])
        self.detailed_stats_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.detailed_stats_table)
        
        # Refresh button
        refresh_btn = QPushButton("Refresh Statistics")
        refresh_btn.clicked.connect(self.refresh_stats)
        layout.addWidget(refresh_btn)
        
        return widget
    
    def create_logs_tab(self):
        """Create logs tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.logs_text = QTextEdit()
        self.logs_text.setReadOnly(True)
        self.logs_text.setFont(QFont("Monaco", 10))
        layout.addWidget(self.logs_text)
        
        return widget
    
    def setup_timer(self):
        """Setup timer for periodic updates"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_display)
        self.timer.start(2000)  # Update every 2 seconds
    
    def setup_logging(self):
        """Setup logging to capture bot output"""
        # Connect signal to log method
        self.log_signal.connect(self.log)
        
        # Create custom handler
        handler = LogHandler(self.log_signal)
        handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        handler.setLevel(logging.INFO)
        
        # Add handler to root logger
        root_logger = logging.getLogger()
        root_logger.addHandler(handler)
        root_logger.setLevel(logging.INFO)
        
        # Also capture from bot module logger
        bot_logger = logging.getLogger('bot')
        bot_logger.addHandler(handler)
        bot_logger.setLevel(logging.INFO)
        
        # Capture from __main__ logger
        main_logger = logging.getLogger('__main__')
        main_logger.addHandler(handler)
        main_logger.setLevel(logging.INFO)
        
        # Log initial message
        self.log("Logging system initialized")
        self.log("Ready to start bot")
    
    def load_config(self):
        """Load configuration from file"""
        try:
            if Path(self.config_file).exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    
                    # Update UI
                    urls = config.get("target_urls", [])
                    self.urls_text.setPlainText("\n".join(urls))
                    
                    self.total_visits_spin.setValue(config.get("total_visits", 10000))
                    self.delay_min_spin.setValue(config.get("session_delay_min", 15))
                    self.delay_max_spin.setValue(config.get("session_delay_max", 45))
                    self.headless_check.setChecked(config.get("headless", True))
                    self.save_progress_check.setChecked(config.get("save_progress", True))
        except Exception as e:
            self.log(f"Error loading config: {e}")
    
    def save_config(self):
        """Save configuration to file"""
        try:
            # Load existing config
            config = {}
            if Path(self.config_file).exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
            
            # Update with UI values
            urls = [url.strip() for url in self.urls_text.toPlainText().split("\n") if url.strip()]
            config["target_urls"] = urls
            config["total_visits"] = self.total_visits_spin.value()
            config["session_delay_min"] = self.delay_min_spin.value()
            config["session_delay_max"] = self.delay_max_spin.value()
            config["headless"] = self.headless_check.isChecked()
            config["save_progress"] = self.save_progress_check.isChecked()
            
            # Save to file
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            QMessageBox.information(self, "Success", "Configuration saved!")
            self.log("Configuration saved successfully")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save config: {e}")
    
    def start_bot(self):
        """Start the bot"""
        if self.worker_thread and self.worker_thread.isRunning():
            return
        
        self.log("="*60)
        self.log("Starting bot...")
        self.log(f"Target URLs: {', '.join(self.bot.config.get('target_urls', [])) if hasattr(self, 'bot') else 'Loading...'}")
        self.log(f"Total visits target: {self.total_visits_spin.value()}")
        self.log("="*60)
        
        self.status_label.setText("Running")
        self.status_label.setStyleSheet("color: green;")
        
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        # Create worker thread
        self.worker_thread = QThread()
        self.worker = BotWorker(self.config_file)
        self.worker.moveToThread(self.worker_thread)
        
        # Connect worker signals to log
        self.worker.error.connect(lambda msg: self.log(f"ERROR: {msg}"))
        self.worker.progress.connect(lambda stats: self.log(f"Progress: {stats.get('total_visits', 0)} visits, {stats.get('ads_clicked', 0)} ads clicked"))
        
        self.worker_thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.finished.connect(self.on_bot_finished)
        self.worker.error.connect(self.on_bot_error)
        self.worker.progress.connect(self.on_bot_progress)
        
        self.worker_thread.start()
    
    def stop_bot(self):
        """Stop the bot"""
        if self.worker:
            self.log("="*60)
            self.log("Stopping bot...")
            self.log("="*60)
            self.worker.stop()
            self.status_label.setText("Stopping...")
            self.status_label.setStyleSheet("color: orange;")
    
    def on_bot_finished(self):
        """Handle bot finished"""
        self.status_label.setText("Stopped")
        self.status_label.setStyleSheet("color: red;")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.log("="*60)
        self.log("Bot stopped")
        self.log("="*60)
    
    def on_bot_error(self, error_msg):
        """Handle bot error"""
        self.log(f"Error: {error_msg}")
        QMessageBox.critical(self, "Error", error_msg)
    
    def on_bot_progress(self, stats):
        """Handle bot progress update"""
        self.update_stats(stats)
    
    def update_display(self):
        """Update display with current stats"""
        # Load progress if available
        progress_file = "progress.json"
        if Path(progress_file).exists():
            try:
                with open(progress_file, 'r') as f:
                    data = json.load(f)
                    stats = {
                        "total_visits": data.get("total_visits", 0),
                        "successful": data.get("successful_visits", 0),
                        "failed": data.get("failed_visits", 0),
                        "ads_found": data.get("total_ads_found", 0),
                        "ads_clicked": data.get("total_ads_clicked", 0),
                        "progress": 0
                    }
                    
                    total = self.total_visits_spin.value()
                    if total > 0:
                        stats["progress"] = (stats["total_visits"] / total) * 100
                    
                    self.update_stats(stats)
            except:
                pass
    
    def update_stats(self, stats):
        """Update statistics display"""
        total = stats.get("total_visits", 0)
        successful = stats.get("successful", 0)
        failed = stats.get("failed", 0)
        ads_found = stats.get("ads_found", 0)
        ads_clicked = stats.get("ads_clicked", 0)
        progress = stats.get("progress", 0)
        
        # Update progress
        total_target = self.total_visits_spin.value()
        self.progress_label.setText(f"{total} / {total_target} visits")
        self.progress_bar.setValue(int(progress))
        
        # Update stats table
        self.stats_table.setItem(0, 1, QTableWidgetItem(str(total)))
        self.stats_table.setItem(1, 1, QTableWidgetItem(str(successful)))
        self.stats_table.setItem(2, 1, QTableWidgetItem(str(failed)))
        
        success_rate = (successful / total * 100) if total > 0 else 0
        self.stats_table.setItem(3, 1, QTableWidgetItem(f"{success_rate:.2f}%"))
        self.stats_table.setItem(4, 1, QTableWidgetItem(str(ads_found)))
        self.stats_table.setItem(5, 1, QTableWidgetItem(str(ads_clicked)))
    
    def refresh_stats(self):
        """Refresh detailed statistics"""
        stats_file = "stats.json"
        if Path(stats_file).exists():
            try:
                with open(stats_file, 'r') as f:
                    stats = json.load(f)
                    
                    summary = stats.get("summary", {})
                    rows = [
                        ("Total Visits", str(summary.get("total_visits", 0))),
                        ("Successful Visits", str(summary.get("successful_visits", 0))),
                        ("Failed Visits", str(summary.get("failed_visits", 0))),
                        ("Success Rate", summary.get("success_rate", "0%")),
                        ("Total Ads Found", str(summary.get("total_ads_found", 0))),
                        ("Total Ads Clicked", str(summary.get("total_ads_clicked", 0))),
                        ("Avg Ads/Visit", summary.get("avg_ads_per_visit", "0")),
                        ("Visits/Hour", summary.get("visits_per_hour", "0")),
                        ("Elapsed Time", f"{summary.get('elapsed_seconds', 0):.0f} seconds"),
                    ]
                    
                    self.detailed_stats_table.setRowCount(len(rows))
                    for i, (label, value) in enumerate(rows):
                        self.detailed_stats_table.setItem(i, 0, QTableWidgetItem(label))
                        self.detailed_stats_table.setItem(i, 1, QTableWidgetItem(value))
            except Exception as e:
                self.log(f"Error loading stats: {e}")
    
    def log(self, message):
        """Add message to log"""
        if self.logs_text is None:
            return  # UI not ready yet
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        # Remove timestamp if already present (from logging formatter)
        if message.startswith("20"):
            # Already has timestamp from logger
            log_msg = message
        else:
            log_msg = f"[{timestamp}] {message}"
        self.logs_text.append(log_msg)
        # Auto-scroll to bottom
        scrollbar = self.logs_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Modern look
    
    window = BotApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

