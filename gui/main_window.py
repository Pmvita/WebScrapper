"""Main GUI window for Web Scraper application."""

import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTextEdit, QTableWidget, QTableWidgetItem,
    QTabWidget, QProgressBar, QFileDialog, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
import json
from pathlib import Path

from scraper import WebScraper
from utils.export import export_to_json, export_to_csv


class ScrapeThread(QThread):
    """Thread for running scraping operations without freezing the UI."""
    
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)
    
    def __init__(self, url: str):
        super().__init__()
        self.url = url
    
    def run(self):
        """Run the scraping operation."""
        try:
            self.progress.emit("Initializing scraper...")
            scraper = WebScraper()
            
            self.progress.emit(f"Fetching {self.url}...")
            data = scraper.scrape(self.url)
            
            self.progress.emit("Scraping completed!")
            self.finished.emit(data)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.scraped_data = {}
        self.scrape_thread = None
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Web Scraper")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Title
        title = QLabel("Web Scraper")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        # URL input section
        url_layout = QHBoxLayout()
        url_label = QLabel("Website URL:")
        url_label.setMinimumWidth(100)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Enter website URL (e.g., https://example.com)")
        self.url_input.returnPressed.connect(self.start_scraping)
        
        url_layout.addWidget(url_label)
        url_layout.addWidget(self.url_input)
        main_layout.addLayout(url_layout)
        
        # Button layout
        button_layout = QHBoxLayout()
        
        self.scrape_button = QPushButton("Scrape")
        self.scrape_button.setMinimumHeight(40)
        self.scrape_button.clicked.connect(self.start_scraping)
        self.scrape_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        self.export_json_button = QPushButton("Export JSON")
        self.export_json_button.setEnabled(False)
        self.export_json_button.clicked.connect(self.export_json)
        self.export_json_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        self.export_csv_button = QPushButton("Export CSV")
        self.export_csv_button.setEnabled(False)
        self.export_csv_button.clicked.connect(self.export_csv)
        self.export_csv_button.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #e68900;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        
        button_layout.addWidget(self.scrape_button)
        button_layout.addWidget(self.export_json_button)
        button_layout.addWidget(self.export_csv_button)
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        main_layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.status_label)
        
        # Results tabs
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # Summary tab
        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        self.tabs.addTab(self.summary_text, "Summary")
        
        # Headings tab
        self.headings_table = QTableWidget()
        self.headings_table.setColumnCount(2)
        self.headings_table.setHorizontalHeaderLabels(["Level", "Text"])
        self.headings_table.horizontalHeader().setStretchLastSection(True)
        self.tabs.addTab(self.headings_table, "Headings")
        
        # Links tab
        self.links_table = QTableWidget()
        self.links_table.setColumnCount(2)
        self.links_table.setHorizontalHeaderLabels(["Text", "URL"])
        self.links_table.horizontalHeader().setStretchLastSection(True)
        self.tabs.addTab(self.links_table, "Links")
        
        # Images tab
        self.images_table = QTableWidget()
        self.images_table.setColumnCount(2)
        self.images_table.setHorizontalHeaderLabels(["Alt Text", "URL"])
        self.images_table.horizontalHeader().setStretchLastSection(True)
        self.tabs.addTab(self.images_table, "Images")
        
        # Text tab
        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.tabs.addTab(self.text_display, "Text Content")
        
        # Tables tab
        self.tables_text = QTextEdit()
        self.tables_text.setReadOnly(True)
        self.tabs.addTab(self.tables_text, "Tables")
    
    def start_scraping(self):
        """Start the scraping process."""
        url = self.url_input.text().strip()
        
        if not url:
            QMessageBox.warning(self, "Invalid URL", "Please enter a valid website URL.")
            return
        
        # Disable buttons during scraping
        self.scrape_button.setEnabled(False)
        self.export_json_button.setEnabled(False)
        self.export_csv_button.setEnabled(False)
        
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        self.status_label.setText("Scraping...")
        
        # Start scraping in a separate thread
        self.scrape_thread = ScrapeThread(url)
        self.scrape_thread.finished.connect(self.on_scraping_finished)
        self.scrape_thread.error.connect(self.on_scraping_error)
        self.scrape_thread.progress.connect(self.status_label.setText)
        self.scrape_thread.start()
    
    def on_scraping_finished(self, data: dict):
        """Handle successful scraping completion."""
        self.scraped_data = data
        self.progress_bar.setVisible(False)
        self.scrape_button.setEnabled(True)
        self.export_json_button.setEnabled(True)
        self.export_csv_button.setEnabled(True)
        self.status_label.setText("Scraping completed successfully!")
        
        # Display results
        self.display_results(data)
    
    def on_scraping_error(self, error_msg: str):
        """Handle scraping errors."""
        self.progress_bar.setVisible(False)
        self.scrape_button.setEnabled(True)
        self.status_label.setText(f"Error: {error_msg}")
        QMessageBox.critical(self, "Scraping Error", f"Failed to scrape website:\n{error_msg}")
    
    def display_results(self, data: dict):
        """Display scraped data in the UI."""
        # Summary
        summary = f"""
URL: {data.get('url', 'N/A')}
Title: {data.get('title', 'N/A')}

Content Summary:
- Headings: {len(data.get('headings', []))}
- Text Paragraphs: {len(data.get('text_content', []))}
- Links: {len(data.get('links', []))}
- Images: {len(data.get('images', []))}
- Tables: {len(data.get('tables', []))}

Metadata:
{json.dumps(data.get('metadata', {}), indent=2)}
        """
        self.summary_text.setPlainText(summary.strip())
        
        # Headings
        headings = data.get('headings', [])
        self.headings_table.setRowCount(len(headings))
        for i, heading in enumerate(headings):
            self.headings_table.setItem(i, 0, QTableWidgetItem(f"H{heading.get('level', '')}"))
            self.headings_table.setItem(i, 1, QTableWidgetItem(heading.get('text', '')))
        
        # Links
        links = data.get('links', [])
        self.links_table.setRowCount(min(len(links), 500))  # Limit display
        for i, link in enumerate(links[:500]):
            self.links_table.setItem(i, 0, QTableWidgetItem(link.get('text', '')))
            self.links_table.setItem(i, 1, QTableWidgetItem(link.get('url', '')))
        
        # Images
        images = data.get('images', [])
        self.images_table.setRowCount(min(len(images), 500))  # Limit display
        for i, img in enumerate(images[:500]):
            self.images_table.setItem(i, 0, QTableWidgetItem(img.get('alt', '')))
            self.images_table.setItem(i, 1, QTableWidgetItem(img.get('src', '')))
        
        # Text content
        text_content = data.get('text_content', [])
        text_display = "\n\n".join(text_content[:50])  # Limit display
        if len(text_content) > 50:
            text_display += f"\n\n... and {len(text_content) - 50} more paragraphs"
        self.text_display.setPlainText(text_display)
        
        # Tables
        tables = data.get('tables', [])
        if tables:
            tables_text = ""
            for idx, table in enumerate(tables[:10]):  # Limit display
                tables_text += f"\n=== Table {idx + 1} ({table.get('row_count', 0)} rows, {table.get('column_count', 0)} columns) ===\n"
                for row in table.get('rows', [])[:20]:  # Limit rows per table
                    tables_text += " | ".join(str(cell) for cell in row) + "\n"
                tables_text += "\n"
            if len(tables) > 10:
                tables_text += f"\n... and {len(tables) - 10} more tables"
            self.tables_text.setPlainText(tables_text.strip())
        else:
            self.tables_text.setPlainText("No tables found on this page.")
    
    def export_json(self):
        """Export scraped data to JSON file."""
        if not self.scraped_data:
            QMessageBox.warning(self, "No Data", "No scraped data to export.")
            return
        
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Save JSON File",
            "",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if filepath:
            if export_to_json(self.scraped_data, filepath):
                QMessageBox.information(self, "Success", f"Data exported to:\n{filepath}")
            else:
                QMessageBox.critical(self, "Error", "Failed to export data to JSON.")
    
    def export_csv(self):
        """Export scraped data to CSV file(s)."""
        if not self.scraped_data:
            QMessageBox.warning(self, "No Data", "No scraped data to export.")
            return
        
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Save CSV File",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if filepath:
            if export_to_csv(self.scraped_data, filepath):
                QMessageBox.information(
                    self,
                    "Success",
                    f"Data exported to CSV files:\n{Path(filepath).parent}\n\nMultiple files were created for different data types."
                )
            else:
                QMessageBox.critical(self, "Error", "Failed to export data to CSV.")

