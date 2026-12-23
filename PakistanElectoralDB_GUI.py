import sys
import mysql.connector
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout,
    QHBoxLayout, QFormLayout, QLineEdit, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QMessageBox, QComboBox, QGroupBox, QHeaderView
)
from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtCore import Qt
import urllib.parse

class DatabaseGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pakistan Electoral Database Management")
        self.setGeometry(100, 100, 1200, 800)

        # MySQL connection details (replace with your actual details)
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': urllib.parse.quote_plus('Ri@z0647'), # Your encoded password
            'database': 'pakistanelectoraldb'
        }
        self.db_connection = None # Initialize db_connection here
        self.connect_db() # Establish connection BEFORE setting up UI

        self.setup_ui() # Now setup the UI, which will depend on the database connection

    def connect_db(self):
        """Establishes connection to the MySQL database."""
        try:
            # Decode the password before connecting
            decoded_password = urllib.parse.unquote_plus(self.db_config['password'])
            self.db_connection = mysql.connector.connect(
                host=self.db_config['host'],
                user=self.db_config['user'],
                password=decoded_password,
                database=self.db_config['database']
            )
            print("Database connected successfully!")
        except mysql.connector.Error as err:
            self.show_message("Database Connection Error",
                              f"Error: {err}\n\nPlease ensure MySQL is running and connection details are correct.",
                              QMessageBox.Critical)
            print(f"Error connecting to MySQL: {err}")
            sys.exit(1) # Exit if connection fails

    def execute_stored_procedure(self, procedure_name, params=None, fetch_results=False):
        """Executes a stored procedure and returns results if fetch_results is True."""
        if not self.db_connection or not self.db_connection.is_connected():
            self.connect_db() # Try to reconnect if not connected
            if not self.db_connection or not self.db_connection.is_connected():
                self.show_message("Database Error", "Not connected to database.", QMessageBox.Critical)
                return None

        cursor = self.db_connection.cursor()
        try:
            if params:
                cursor.callproc(procedure_name, params)
            else:
                cursor.callproc(procedure_name)

            if fetch_results:
                # Fetch all results from the procedure
                results = []
                for result in cursor.stored_results():
                    results.extend(result.fetchall())
                return results
            else:
                self.db_connection.commit() # Commit changes for INSERT, UPDATE, DELETE
                return True
        except mysql.connector.Error as err:
            self.db_connection.rollback() # Rollback in case of error
            self.show_message("Database Operation Error", f"Error executing {procedure_name}: {err}", QMessageBox.Warning)
            print(f"Error executing stored procedure {procedure_name}: {err}")
            return None
        finally:
            cursor.close()

    def setup_ui(self):
        """Sets up the main user interface."""
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Apply Pakistan Flag colors
        self.apply_theme()

        # Create tabs for each table
        self.create_party_tab()
        self.create_candidate_tab()
        self.create_election_tab()
        self.create_constituency_tab()
        self.create_constituency_details_tab()
        self.create_election_result_tab()
        self.create_constituency_statistics_tab()

    def apply_theme(self):
        """Applies green and white theme."""
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor("#FFFFFF")) # White background for main window
        palette.setColor(QPalette.WindowText, QColor("#000000")) # Black text
        palette.setColor(QPalette.Base, QColor("#F0F0F0")) # Light grey for input fields
        palette.setColor(QPalette.AlternateBase, QColor("#E0E0E0"))

        # For buttons and specific elements
        palette.setColor(QPalette.Button, QColor("#006400")) # Dark Green
        palette.setColor(QPalette.ButtonText, QColor("#FFFFFF")) # White text on buttons

        self.setPalette(palette)

        # Style for specific widgets
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF; /* White */
            }
            QTabWidget::pane {
                border: 1px solid #C4C4C3;
                background-color: #F0F0F0; /* Light grey for tab content area */
            }
            QTabWidget::tab-bar {
                left: 5px; /* move to the right by 5px */
            }
            QTabBar::tab {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 #E1E1E1, stop:0.4 #DDDDDD,
                                            stop:0.5 #D8D8D8, stop:1.0 #D3D3D3);
                border: 1px solid #C4C4C3;
                border-bottom-color: #C2C2C2; /* same as pane color */
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                min-width: 8ex;
                padding: 2px;
                color: #000000; /* Black text for tabs */
            }

            QTabBar::tab:selected, QTabBar::tab:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                            stop:0 #FFFFFF, stop:1.0 #E0E0E0);
                color: #006400; /* Dark Green text for selected/hovered tabs */
            }

            QTabBar::tab:selected {
                border-color: #9B9B9B;
                border-bottom-color: #FFFFFF; /* Makes the tab appear connected to the pane */
            }

            QPushButton {
                background-color: #006400; /* Dark Green */
                color: #FFFFFF; /* White text */
                border: 1px solid #004d00;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #008000; /* Lighter Green on hover */
            }
            QLineEdit, QComboBox {
                border: 1px solid #A0A0A0;
                border-radius: 3px;
                padding: 5px;
                background-color: #FFFFFF; /* White input fields */
            }
            QTableWidget {
                alternate-background-color: #E6FFE6; /* Light Green for alternating rows */
                background-color: #FFFFFF; /* White background */
                selection-background-color: #90EE90; /* Light green for selection */
                gridline-color: #D0D0D0;
                border: 1px solid #A0A0A0;
            }
            QHeaderView::section {
                background-color: #006400; /* Dark Green header */
                color: #FFFFFF; /* White text */
                padding: 4px;
                border: 1px solid #004d00;
            }
            QLabel {
                color: #000000; /* Black text for labels */
                font-weight: bold;
            }
            QGroupBox {
                border: 1px solid #006400; /* Dark Green border */
                border-radius: 5px;
                margin-top: 1ex; /* leave space for title */
                font-weight: bold;
                color: #006400; /* Dark Green title text */
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center; /* position at top center */
                padding: 0 3px;
                background-color: #FFFFFF; /* White background for title */
            }
        """)

    def show_message(self, title, message, icon=QMessageBox.Information):
        """Displays a message box to the user."""
        msg_box = QMessageBox(self)
        msg_box.setIcon(icon)
        msg_box.setText(message)
        msg_box.setWindowTitle(title)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()

    def clear_table(self, table_widget):
        """Clears all rows and columns from a QTableWidget."""
        table_widget.setRowCount(0)
        table_widget.setColumnCount(0)

    def populate_table(self, table_widget, data, headers):
        """Populates a QTableWidget with data."""
        self.clear_table(table_widget)
        if not data:
            table_widget.setColumnCount(len(headers))
            table_widget.setHorizontalHeaderLabels(headers)
            self.show_message("No Data", "No records found.", QMessageBox.Information)
            return

        table_widget.setRowCount(len(data))
        table_widget.setColumnCount(len(headers))
        table_widget.setHorizontalHeaderLabels(headers)
        table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch) # Stretch columns

        for row_idx, row_data in enumerate(data):
            for col_idx, item in enumerate(row_data):
                table_widget.setItem(row_idx, col_idx, QTableWidgetItem(str(item)))

    # --- Party Tab ---
    def create_party_tab(self):
        tab = QWidget()
        self.tabs.addTab(tab, "Party")
        layout = QVBoxLayout(tab)

        # Form Layout
        form_group = QGroupBox("Party Details")
        form_layout = QFormLayout()
        self.party_id_input = QLineEdit()
        self.party_short_name_input = QLineEdit()
        self.party_full_name_input = QLineEdit()

        form_layout.addRow("Party ID:", self.party_id_input)
        form_layout.addRow("Short Name:", self.party_short_name_input)
        form_layout.addRow("Full Name:", self.party_full_name_input)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        # Buttons
        button_layout = QHBoxLayout()
        insert_btn = QPushButton("Insert")
        update_btn = QPushButton("Update")
        delete_btn = QPushButton("Delete")
        search_label = QLabel("Search:")
        self.party_search_input = QLineEdit()
        search_btn = QPushButton("Search")
        refresh_btn = QPushButton("Refresh All")

        button_layout.addWidget(insert_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch(1) # Pushes search elements to the right
        button_layout.addWidget(search_label)
        button_layout.addWidget(self.party_search_input)
        button_layout.addWidget(search_btn)
        button_layout.addWidget(refresh_btn)

        layout.addLayout(button_layout)

        # Table Display
        self.party_table = QTableWidget()
        layout.addWidget(self.party_table)

        # Connect signals
        insert_btn.clicked.connect(self.insert_party)
        update_btn.clicked.connect(self.update_party)
        delete_btn.clicked.connect(self.delete_party)
        search_btn.clicked.connect(self.search_party)
        refresh_btn.clicked.connect(self.display_all_parties)
        self.party_table.itemSelectionChanged.connect(self.load_party_data_to_form)

        # Initial display
        self.display_all_parties()

    def insert_party(self):
        party_id = self.party_id_input.text().strip()
        short_name = self.party_short_name_input.text().strip()
        full_name = self.party_full_name_input.text().strip()

        if not party_id or not short_name or not full_name:
            self.show_message("Input Error", "All fields are required.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_insert_party", (party_id, short_name, full_name))
        if result:
            self.show_message("Success", "Party inserted successfully!")
            self.clear_party_form()
            self.display_all_parties()

    def update_party(self):
        party_id = self.party_id_input.text().strip()
        short_name = self.party_short_name_input.text().strip()
        full_name = self.party_full_name_input.text().strip()

        if not party_id or not short_name or not full_name:
            self.show_message("Input Error", "All fields are required for update.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_update_party", (party_id, short_name, full_name))
        if result:
            self.show_message("Success", "Party updated successfully!")
            self.clear_party_form()
            self.display_all_parties()

    def delete_party(self):
        party_id = self.party_id_input.text().strip()
        if not party_id:
            self.show_message("Input Error", "Party ID is required for deletion.", QMessageBox.Warning)
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete Party ID: {party_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            result = self.execute_stored_procedure("sp_delete_party", (party_id,))
            if result:
                self.show_message("Success", "Party deleted successfully!")
                self.clear_party_form()
                self.display_all_parties()

    def search_party(self):
        search_term = self.party_search_input.text().strip()
        if not search_term:
            self.display_all_parties() # If search term is empty, display all
            return

        data = self.execute_stored_procedure("sp_search_party", (search_term,), fetch_results=True)
        headers = ["Party ID", "Short Name", "Full Name"]
        self.populate_table(self.party_table, data, headers)

    def display_all_parties(self):
        data = self.execute_stored_procedure("sp_get_all_parties", fetch_results=True)
        headers = ["Party ID", "Short Name", "Full Name"]
        self.populate_table(self.party_table, data, headers)

    def load_party_data_to_form(self):
        selected_items = self.party_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            self.party_id_input.setText(self.party_table.item(row, 0).text())
            self.party_short_name_input.setText(self.party_table.item(row, 1).text())
            self.party_full_name_input.setText(self.party_table.item(row, 2).text())
        else:
            self.clear_party_form()

    def clear_party_form(self):
        self.party_id_input.clear()
        self.party_short_name_input.clear()
        self.party_full_name_input.clear()
        self.party_search_input.clear()


    # --- Candidate Tab ---
    def create_candidate_tab(self):
        tab = QWidget()
        self.tabs.addTab(tab, "Candidate")
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Candidate Details")
        form_layout = QFormLayout()
        self.candidate_id_input = QLineEdit()
        self.candidate_party_id_combo = QComboBox() # Use QComboBox for PartyID (FK)
        self.candidate_name_input = QLineEdit()

        form_layout.addRow("Candidate ID:", self.candidate_id_input)
        form_layout.addRow("Party ID:", self.candidate_party_id_combo)
        form_layout.addRow("Candidate Name:", self.candidate_name_input)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        button_layout = QHBoxLayout()
        insert_btn = QPushButton("Insert")
        update_btn = QPushButton("Update")
        delete_btn = QPushButton("Delete")
        search_label = QLabel("Search:")
        self.candidate_search_input = QLineEdit()
        search_btn = QPushButton("Search")
        refresh_btn = QPushButton("Refresh All")

        button_layout.addWidget(insert_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch(1)
        button_layout.addWidget(search_label)
        button_layout.addWidget(self.candidate_search_input)
        button_layout.addWidget(search_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.candidate_table = QTableWidget()
        layout.addWidget(self.candidate_table)

        insert_btn.clicked.connect(self.insert_candidate)
        update_btn.clicked.connect(self.update_candidate)
        delete_btn.clicked.connect(self.delete_candidate)
        search_btn.clicked.connect(self.search_candidate)
        refresh_btn.clicked.connect(self.display_all_candidates)
        self.candidate_table.itemSelectionChanged.connect(self.load_candidate_data_to_form)

        self.populate_party_ids_for_candidate_combo() # Populate combo box
        self.display_all_candidates()

    def populate_party_ids_for_candidate_combo(self):
        self.candidate_party_id_combo.clear()
        parties = self.execute_stored_procedure("sp_get_all_parties", fetch_results=True)
        if parties:
            for party in parties:
                self.candidate_party_id_combo.addItem(party[0]) # Add PartyID to combo box

    def insert_candidate(self):
        candidate_id = self.candidate_id_input.text().strip()
        party_id = self.candidate_party_id_combo.currentText() # Get selected PartyID
        candidate_name = self.candidate_name_input.text().strip()

        if not candidate_id or not party_id or not candidate_name:
            self.show_message("Input Error", "All fields are required.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_insert_candidate", (candidate_id, party_id, candidate_name))
        if result:
            self.show_message("Success", "Candidate inserted successfully!")
            self.clear_candidate_form()
            self.display_all_candidates()

    def update_candidate(self):
        candidate_id = self.candidate_id_input.text().strip()
        party_id = self.candidate_party_id_combo.currentText()
        candidate_name = self.candidate_name_input.text().strip()

        if not candidate_id or not party_id or not candidate_name:
            self.show_message("Input Error", "All fields are required for update.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_update_candidate", (candidate_id, party_id, candidate_name))
        if result:
            self.show_message("Success", "Candidate updated successfully!")
            self.clear_candidate_form()
            self.display_all_candidates()

    def delete_candidate(self):
        candidate_id = self.candidate_id_input.text().strip()
        if not candidate_id:
            self.show_message("Input Error", "Candidate ID is required for deletion.", QMessageBox.Warning)
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete Candidate ID: {candidate_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            result = self.execute_stored_procedure("sp_delete_candidate", (candidate_id,))
            if result:
                self.show_message("Success", "Candidate deleted successfully!")
                self.clear_candidate_form()
                self.display_all_candidates()

    def search_candidate(self):
        search_term = self.candidate_search_input.text().strip()
        if not search_term:
            self.display_all_candidates()
            return
        data = self.execute_stored_procedure("sp_search_candidate", (search_term,), fetch_results=True)
        headers = ["Candidate ID", "Party ID", "Candidate Name"]
        self.populate_table(self.candidate_table, data, headers)

    def display_all_candidates(self):
        data = self.execute_stored_procedure("sp_get_all_candidates", fetch_results=True)
        headers = ["Candidate ID", "Party ID", "Candidate Name"]
        self.populate_table(self.candidate_table, data, headers)

    def load_candidate_data_to_form(self):
        selected_items = self.candidate_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            self.candidate_id_input.setText(self.candidate_table.item(row, 0).text())
            party_id = self.candidate_table.item(row, 1).text()
            index = self.candidate_party_id_combo.findText(party_id)
            if index != -1:
                self.candidate_party_id_combo.setCurrentIndex(index)
            self.candidate_name_input.setText(self.candidate_table.item(row, 2).text())
        else:
            self.clear_candidate_form()

    def clear_candidate_form(self):
        self.candidate_id_input.clear()
        self.candidate_party_id_combo.setCurrentIndex(-1)
        self.candidate_name_input.clear()
        self.candidate_search_input.clear()


    # --- Election Tab ---
    def create_election_tab(self):
        tab = QWidget()
        self.tabs.addTab(tab, "Election")
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Election Details")
        form_layout = QFormLayout()
        self.election_id_input = QLineEdit()
        self.election_year_input = QLineEdit() # For year input

        form_layout.addRow("Election ID:", self.election_id_input)
        form_layout.addRow("Election Year:", self.election_year_input)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        button_layout = QHBoxLayout()
        insert_btn = QPushButton("Insert")
        update_btn = QPushButton("Update")
        delete_btn = QPushButton("Delete")
        search_label = QLabel("Search:")
        self.election_search_input = QLineEdit()
        search_btn = QPushButton("Search")
        refresh_btn = QPushButton("Refresh All")

        button_layout.addWidget(insert_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch(1)
        button_layout.addWidget(search_label)
        button_layout.addWidget(self.election_search_input)
        button_layout.addWidget(search_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.election_table = QTableWidget()
        layout.addWidget(self.election_table)

        insert_btn.clicked.connect(self.insert_election)
        update_btn.clicked.connect(self.update_election)
        delete_btn.clicked.connect(self.delete_election)
        search_btn.clicked.connect(self.search_election)
        refresh_btn.clicked.connect(self.display_all_elections)
        self.election_table.itemSelectionChanged.connect(self.load_election_data_to_form)

        self.display_all_elections()

    def insert_election(self):
        election_id = self.election_id_input.text().strip()
        election_year_str = self.election_year_input.text().strip()

        if not election_id or not election_year_str:
            self.show_message("Input Error", "All fields are required.", QMessageBox.Warning)
            return
        try:
            election_year = int(election_year_str)
        except ValueError:
            self.show_message("Input Error", "Election Year must be a valid year (e.g., 2023).", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_insert_election", (election_id, election_year))
        if result:
            self.show_message("Success", "Election inserted successfully!")
            self.clear_election_form()
            self.display_all_elections()

    def update_election(self):
        election_id = self.election_id_input.text().strip()
        election_year_str = self.election_year_input.text().strip()

        if not election_id or not election_year_str:
            self.show_message("Input Error", "All fields are required for update.", QMessageBox.Warning)
            return
        try:
            election_year = int(election_year_str)
        except ValueError:
            self.show_message("Input Error", "Election Year must be a valid year (e.g., 2023).", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_update_election", (election_id, election_year))
        if result:
            self.show_message("Success", "Election updated successfully!")
            self.clear_election_form()
            self.display_all_elections()

    def delete_election(self):
        election_id = self.election_id_input.text().strip()
        if not election_id:
            self.show_message("Input Error", "Election ID is required for deletion.", QMessageBox.Warning)
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete Election ID: {election_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            result = self.execute_stored_procedure("sp_delete_election", (election_id,))
            if result:
                self.show_message("Success", "Election deleted successfully!")
                self.clear_election_form()
                self.display_all_elections()

    def search_election(self):
        search_term = self.election_search_input.text().strip()
        if not search_term:
            self.display_all_elections()
            return
        data = self.execute_stored_procedure("sp_search_election", (search_term,), fetch_results=True)
        headers = ["Election ID", "Election Year"]
        self.populate_table(self.election_table, data, headers)

    def display_all_elections(self):
        data = self.execute_stored_procedure("sp_get_all_elections", fetch_results=True)
        headers = ["Election ID", "Election Year"]
        self.populate_table(self.election_table, data, headers)

    def load_election_data_to_form(self):
        selected_items = self.election_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            self.election_id_input.setText(self.election_table.item(row, 0).text())
            self.election_year_input.setText(self.election_table.item(row, 1).text())
        else:
            self.clear_election_form()

    def clear_election_form(self):
        self.election_id_input.clear()
        self.election_year_input.clear()
        self.election_search_input.clear()


    # --- Constituency Tab ---
    def create_constituency_tab(self):
        tab = QWidget()
        self.tabs.addTab(tab, "Constituency")
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Constituency Details")
        form_layout = QFormLayout()
        self.constituency_id_input = QLineEdit()
        self.constituency_district_input = QLineEdit()

        form_layout.addRow("Constituency ID:", self.constituency_id_input)
        form_layout.addRow("District:", self.constituency_district_input)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        button_layout = QHBoxLayout()
        insert_btn = QPushButton("Insert")
        update_btn = QPushButton("Update")
        delete_btn = QPushButton("Delete")
        search_label = QLabel("Search:")
        self.constituency_search_input = QLineEdit()
        search_btn = QPushButton("Search")
        refresh_btn = QPushButton("Refresh All")

        button_layout.addWidget(insert_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch(1)
        button_layout.addWidget(search_label)
        button_layout.addWidget(self.constituency_search_input)
        button_layout.addWidget(search_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.constituency_table = QTableWidget()
        layout.addWidget(self.constituency_table)

        insert_btn.clicked.connect(self.insert_constituency)
        update_btn.clicked.connect(self.update_constituency)
        delete_btn.clicked.connect(self.delete_constituency)
        search_btn.clicked.connect(self.search_constituency)
        refresh_btn.clicked.connect(self.display_all_constituencies)
        self.constituency_table.itemSelectionChanged.connect(self.load_constituency_data_to_form)

        self.display_all_constituencies()

    def insert_constituency(self):
        constituency_id = self.constituency_id_input.text().strip()
        district = self.constituency_district_input.text().strip()

        if not constituency_id or not district:
            self.show_message("Input Error", "Both Constituency ID and District are required.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_insert_constituency", (constituency_id, district))
        if result:
            self.show_message("Success", "Constituency inserted successfully!")
            self.clear_constituency_form()
            self.display_all_constituencies()

    def update_constituency(self):
        # For update, we need original ID and District (selected from table) and new values
        selected_items = self.constituency_table.selectedItems()
        if not selected_items:
            self.show_message("Selection Error", "Please select a row to update.", QMessageBox.Warning)
            return

        row = selected_items[0].row()
        old_constituency_id = self.constituency_table.item(row, 0).text()
        old_district = self.constituency_table.item(row, 1).text()

        new_constituency_id = self.constituency_id_input.text().strip()
        new_district = self.constituency_district_input.text().strip()

        if not new_constituency_id or not new_district:
            self.show_message("Input Error", "Both Constituency ID and District are required for update.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_update_constituency",
                                               (old_constituency_id, old_district, new_constituency_id, new_district))
        if result:
            self.show_message("Success", "Constituency updated successfully!")
            self.clear_constituency_form()
            self.display_all_constituencies()

    def delete_constituency(self):
        constituency_id = self.constituency_id_input.text().strip()
        district = self.constituency_district_input.text().strip()

        if not constituency_id or not district:
            self.show_message("Input Error", "Constituency ID and District are required for deletion.", QMessageBox.Warning)
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete Constituency: {constituency_id}, District: {district}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            result = self.execute_stored_procedure("sp_delete_constituency", (constituency_id, district))
            if result:
                self.show_message("Success", "Constituency deleted successfully!")
                self.clear_constituency_form()
                self.display_all_constituencies()

    def search_constituency(self):
        search_term = self.constituency_search_input.text().strip()
        if not search_term:
            self.display_all_constituencies()
            return
        data = self.execute_stored_procedure("sp_search_constituency", (search_term,), fetch_results=True)
        headers = ["Constituency ID", "District"]
        self.populate_table(self.constituency_table, data, headers)

    def display_all_constituencies(self):
        data = self.execute_stored_procedure("sp_get_all_constituencies", fetch_results=True)
        headers = ["Constituency ID", "District"]
        self.populate_table(self.constituency_table, data, headers)

    def load_constituency_data_to_form(self):
        selected_items = self.constituency_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            self.constituency_id_input.setText(self.constituency_table.item(row, 0).text())
            self.constituency_district_input.setText(self.constituency_table.item(row, 1).text())
        else:
            self.clear_constituency_form()

    def clear_constituency_form(self):
        self.constituency_id_input.clear()
        self.constituency_district_input.clear()
        self.constituency_search_input.clear()


    # --- ConstituencyDetails Tab ---
    def create_constituency_details_tab(self):
        tab = QWidget()
        self.tabs.addTab(tab, "Constituency Details")
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Constituency Details Information")
        form_layout = QFormLayout()
        self.cd_constituency_id_combo = QComboBox() # Use combo for existing Constituency ID
        self.cd_district_combo = QComboBox()       # Use combo for existing District
        self.cd_division_input = QLineEdit()
        self.cd_province_input = QLineEdit()
        self.cd_zone_input = QLineEdit()
        self.cd_region_input = QLineEdit()

        form_layout.addRow("Constituency ID:", self.cd_constituency_id_combo)
        form_layout.addRow("District:", self.cd_district_combo)
        form_layout.addRow("Division:", self.cd_division_input)
        form_layout.addRow("Province:", self.cd_province_input)
        form_layout.addRow("Zone:", self.cd_zone_input)
        form_layout.addRow("Region:", self.cd_region_input)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        button_layout = QHBoxLayout()
        insert_btn = QPushButton("Insert")
        update_btn = QPushButton("Update")
        delete_btn = QPushButton("Delete")
        search_label = QLabel("Search:")
        self.cd_search_input = QLineEdit()
        search_btn = QPushButton("Search")
        refresh_btn = QPushButton("Refresh All")

        button_layout.addWidget(insert_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch(1)
        button_layout.addWidget(search_label)
        button_layout.addWidget(self.cd_search_input)
        button_layout.addWidget(search_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.cd_table = QTableWidget()
        layout.addWidget(self.cd_table)

        insert_btn.clicked.connect(self.insert_constituency_details)
        update_btn.clicked.connect(self.update_constituency_details)
        delete_btn.clicked.connect(self.delete_constituency_details)
        search_btn.clicked.connect(self.search_constituency_details)
        refresh_btn.clicked.connect(self.display_all_constituency_details)
        self.cd_table.itemSelectionChanged.connect(self.load_constituency_details_data_to_form)

        self.populate_constituency_ids_for_cd_combos()
        self.display_all_constituency_details()

    def populate_constituency_ids_for_cd_combos(self):
        self.cd_constituency_id_combo.clear()
        self.cd_district_combo.clear()
        constituencies = self.execute_stored_procedure("sp_get_all_constituencies", fetch_results=True)
        if constituencies:
            for const in constituencies:
                self.cd_constituency_id_combo.addItem(const[0])
                self.cd_district_combo.addItem(const[1])

    def insert_constituency_details(self):
        constituency_id = self.cd_constituency_id_combo.currentText()
        district = self.cd_district_combo.currentText()
        division = self.cd_division_input.text().strip()
        province = self.cd_province_input.text().strip()
        zone = self.cd_zone_input.text().strip()
        region = self.cd_region_input.text().strip()

        if not (constituency_id and district and division and province and zone and region):
            self.show_message("Input Error", "All fields are required.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_insert_constituency_details",
                                               (constituency_id, district, division, province, zone, region))
        if result:
            self.show_message("Success", "Constituency Details inserted successfully!")
            self.clear_constituency_details_form()
            self.display_all_constituency_details()

    def update_constituency_details(self):
        constituency_id = self.cd_constituency_id_combo.currentText()
        district = self.cd_district_combo.currentText()
        division = self.cd_division_input.text().strip()
        province = self.cd_province_input.text().strip()
        zone = self.cd_zone_input.text().strip()
        region = self.cd_region_input.text().strip()

        if not (constituency_id and district and division and province and zone and region):
            self.show_message("Input Error", "All fields are required for update.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_update_constituency_details",
                                               (constituency_id, district, division, province, zone, region))
        if result:
            self.show_message("Success", "Constituency Details updated successfully!")
            self.clear_constituency_details_form()
            self.display_all_constituency_details()

    def delete_constituency_details(self):
        constituency_id = self.cd_constituency_id_combo.currentText()
        district = self.cd_district_combo.currentText()

        if not constituency_id or not district:
            self.show_message("Input Error", "Constituency ID and District are required for deletion.", QMessageBox.Warning)
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete Constituency Details for ID: {constituency_id}, District: {district}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            result = self.execute_stored_procedure("sp_delete_constituency_details", (constituency_id, district))
            if result:
                self.show_message("Success", "Constituency Details deleted successfully!")
                self.clear_constituency_details_form()
                self.display_all_constituency_details()

    def search_constituency_details(self):
        search_term = self.cd_search_input.text().strip()
        if not search_term:
            self.display_all_constituency_details()
            return
        data = self.execute_stored_procedure("sp_search_constituency_details", (search_term,), fetch_results=True)
        headers = ["Constituency ID", "District", "Division", "Province", "Zone", "Region"]
        self.populate_table(self.cd_table, data, headers)

    def display_all_constituency_details(self):
        data = self.execute_stored_procedure("sp_get_all_constituency_details", fetch_results=True)
        headers = ["Constituency ID", "District", "Division", "Province", "Zone", "Region"]
        self.populate_table(self.cd_table, data, headers)

    def load_constituency_details_data_to_form(self):
        selected_items = self.cd_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            # Set combo boxes
            const_id = self.cd_table.item(row, 0).text()
            dist = self.cd_table.item(row, 1).text()
            self.cd_constituency_id_combo.setCurrentIndex(self.cd_constituency_id_combo.findText(const_id))
            self.cd_district_combo.setCurrentIndex(self.cd_district_combo.findText(dist))

            self.cd_division_input.setText(self.cd_table.item(row, 2).text())
            self.cd_province_input.setText(self.cd_table.item(row, 3).text())
            self.cd_zone_input.setText(self.cd_table.item(row, 4).text())
            self.cd_region_input.setText(self.cd_table.item(row, 5).text())
        else:
            self.clear_constituency_details_form()

    def clear_constituency_details_form(self):
        self.cd_constituency_id_combo.setCurrentIndex(-1)
        self.cd_district_combo.setCurrentIndex(-1)
        self.cd_division_input.clear()
        self.cd_province_input.clear()
        self.cd_zone_input.clear()
        self.cd_region_input.clear()
        self.cd_search_input.clear()


    # --- Election_Result Tab ---
    def create_election_result_tab(self):
        tab = QWidget()
        self.tabs.addTab(tab, "Election Result")
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Election Result Details")
        form_layout = QFormLayout()
        self.er_result_id_input = QLineEdit()
        self.er_election_id_combo = QComboBox()
        self.er_constituency_id_combo = QComboBox()
        self.er_district_combo = QComboBox()
        self.er_candidate_id_combo = QComboBox()
        self.er_party_id_combo = QComboBox()
        self.er_votes_input = QLineEdit()

        # Add text input for PartyID, ConstituencyID, CandidateID etc.
        # It's better to use QComboBox for foreign keys to ensure valid inputs
        form_layout.addRow("Result ID:", self.er_result_id_input)
        form_layout.addRow("Election ID:", self.er_election_id_combo)
        form_layout.addRow("Constituency ID:", self.er_constituency_id_combo)
        form_layout.addRow("District:", self.er_district_combo)
        form_layout.addRow("Candidate ID:", self.er_candidate_id_combo)
        form_layout.addRow("Party ID:", self.er_party_id_combo)
        form_layout.addRow("Votes:", self.er_votes_input)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        button_layout = QHBoxLayout()
        insert_btn = QPushButton("Insert")
        update_btn = QPushButton("Update")
        delete_btn = QPushButton("Delete")
        search_label = QLabel("Search:")
        self.er_search_input = QLineEdit()
        search_btn = QPushButton("Search")
        refresh_btn = QPushButton("Refresh All")

        button_layout.addWidget(insert_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch(1)
        button_layout.addWidget(search_label)
        button_layout.addWidget(self.er_search_input)
        button_layout.addWidget(search_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.er_table = QTableWidget()
        layout.addWidget(self.er_table)

        insert_btn.clicked.connect(self.insert_election_result)
        update_btn.clicked.connect(self.update_election_result)
        delete_btn.clicked.connect(self.delete_election_result)
        search_btn.clicked.connect(self.search_election_result)
        refresh_btn.clicked.connect(self.display_all_election_results)
        self.er_table.itemSelectionChanged.connect(self.load_election_result_data_to_form)

        self.populate_election_result_combos()
        self.display_all_election_results()

    def populate_election_result_combos(self):
        self.er_election_id_combo.clear()
        self.er_constituency_id_combo.clear()
        self.er_district_combo.clear()
        self.er_candidate_id_combo.clear()
        self.er_party_id_combo.clear()

        elections = self.execute_stored_procedure("sp_get_all_elections", fetch_results=True)
        if elections:
            for election in elections:
                self.er_election_id_combo.addItem(election[0])

        constituencies = self.execute_stored_procedure("sp_get_all_constituencies", fetch_results=True)
        if constituencies:
            for const in constituencies:
                self.er_constituency_id_combo.addItem(const[0])
                self.er_district_combo.addItem(const[1])

        candidates = self.execute_stored_procedure("sp_get_all_candidates", fetch_results=True)
        if candidates:
            for cand in candidates:
                self.er_candidate_id_combo.addItem(cand[0])

        parties = self.execute_stored_procedure("sp_get_all_parties", fetch_results=True)
        if parties:
            for party in parties:
                self.er_party_id_combo.addItem(party[0])

    def insert_election_result(self):
        result_id = self.er_result_id_input.text().strip()
        election_id = self.er_election_id_combo.currentText()
        constituency_id = self.er_constituency_id_combo.currentText()
        district = self.er_district_combo.currentText()
        candidate_id = self.er_candidate_id_combo.currentText()
        party_id = self.er_party_id_combo.currentText()
        votes_str = self.er_votes_input.text().strip()

        if not (result_id and election_id and constituency_id and district and candidate_id and party_id and votes_str):
            self.show_message("Input Error", "All fields are required.", QMessageBox.Warning)
            return
        try:
            votes = int(votes_str)
        except ValueError:
            self.show_message("Input Error", "Votes must be an integer.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_insert_election_result",
                                               (result_id, election_id, constituency_id, district, candidate_id, party_id, votes))
        if result:
            self.show_message("Success", "Election Result inserted successfully!")
            self.clear_election_result_form()
            self.display_all_election_results()

    def update_election_result(self):
        result_id = self.er_result_id_input.text().strip()
        election_id = self.er_election_id_combo.currentText()
        constituency_id = self.er_constituency_id_combo.currentText()
        district = self.er_district_combo.currentText()
        candidate_id = self.er_candidate_id_combo.currentText()
        party_id = self.er_party_id_combo.currentText()
        votes_str = self.er_votes_input.text().strip()

        if not (result_id and election_id and constituency_id and district and candidate_id and party_id and votes_str):
            self.show_message("Input Error", "All fields are required for update.", QMessageBox.Warning)
            return
        try:
            votes = int(votes_str)
        except ValueError:
            self.show_message("Input Error", "Votes must be an integer.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_update_election_result",
                                               (result_id, election_id, constituency_id, district, candidate_id, party_id, votes))
        if result:
            self.show_message("Success", "Election Result updated successfully!")
            self.clear_election_result_form()
            self.display_all_election_results()

    def delete_election_result(self):
        result_id = self.er_result_id_input.text().strip()
        if not result_id:
            self.show_message("Input Error", "Result ID is required for deletion.", QMessageBox.Warning)
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete Result ID: {result_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            result = self.execute_stored_procedure("sp_delete_election_result", (result_id,))
            if result:
                self.show_message("Success", "Election Result deleted successfully!")
                self.clear_election_result_form()
                self.display_all_election_results()

    def search_election_result(self):
        search_term = self.er_search_input.text().strip()
        if not search_term:
            self.display_all_election_results()
            return
        data = self.execute_stored_procedure("sp_search_election_result", (search_term,), fetch_results=True)
        headers = ["Result ID", "Election ID", "Constituency ID", "District", "Candidate ID", "Party ID", "Votes"]
        self.populate_table(self.er_table, data, headers)

    def display_all_election_results(self):
        data = self.execute_stored_procedure("sp_get_all_election_results", fetch_results=True)
        headers = ["Result ID", "Election ID", "Constituency ID", "District", "Candidate ID", "Party ID", "Votes"]
        self.populate_table(self.er_table, data, headers)

    def load_election_result_data_to_form(self):
        selected_items = self.er_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            self.er_result_id_input.setText(self.er_table.item(row, 0).text())
            self.er_election_id_combo.setCurrentIndex(self.er_election_id_combo.findText(self.er_table.item(row, 1).text()))
            self.er_constituency_id_combo.setCurrentIndex(self.er_constituency_id_combo.findText(self.er_table.item(row, 2).text()))
            self.er_district_combo.setCurrentIndex(self.er_district_combo.findText(self.er_table.item(row, 3).text()))
            self.er_candidate_id_combo.setCurrentIndex(self.er_candidate_id_combo.findText(self.er_table.item(row, 4).text()))
            self.er_party_id_combo.setCurrentIndex(self.er_party_id_combo.findText(self.er_table.item(row, 5).text()))
            self.er_votes_input.setText(self.er_table.item(row, 6).text())
        else:
            self.clear_election_result_form()

    def clear_election_result_form(self):
        self.er_result_id_input.clear()
        self.er_election_id_combo.setCurrentIndex(-1)
        self.er_constituency_id_combo.setCurrentIndex(-1)
        self.er_district_combo.setCurrentIndex(-1)
        self.er_candidate_id_combo.setCurrentIndex(-1)
        self.er_party_id_combo.setCurrentIndex(-1)
        self.er_votes_input.clear()
        self.er_search_input.clear()


    # --- Constituency_Statistics Tab ---
    def create_constituency_statistics_tab(self):
        tab = QWidget()
        self.tabs.addTab(tab, "Constituency Statistics")
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Constituency Statistics Details")
        form_layout = QFormLayout()
        self.cs_stats_id_input = QLineEdit()
        self.cs_election_id_combo = QComboBox()
        self.cs_constituency_id_combo = QComboBox()
        self.cs_district_combo = QComboBox()
        self.cs_valid_votes_input = QLineEdit()
        self.cs_rejected_votes_input = QLineEdit()
        self.cs_registered_votes_input = QLineEdit()
        self.cs_total_votes_input = QLineEdit()
        self.cs_turnout_percentage_input = QLineEdit()

        form_layout.addRow("Stats ID:", self.cs_stats_id_input)
        form_layout.addRow("Election ID:", self.cs_election_id_combo)
        form_layout.addRow("Constituency ID:", self.cs_constituency_id_combo)
        form_layout.addRow("District:", self.cs_district_combo)
        form_layout.addRow("Valid Votes:", self.cs_valid_votes_input)
        form_layout.addRow("Rejected Votes:", self.cs_rejected_votes_input)
        form_layout.addRow("Registered Votes:", self.cs_registered_votes_input)
        form_layout.addRow("Total Votes:", self.cs_total_votes_input)
        form_layout.addRow("Turnout Percentage:", self.cs_turnout_percentage_input)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        button_layout = QHBoxLayout()
        insert_btn = QPushButton("Insert")
        update_btn = QPushButton("Update")
        delete_btn = QPushButton("Delete")
        search_label = QLabel("Search:")
        self.cs_search_input = QLineEdit()
        search_btn = QPushButton("Search")
        refresh_btn = QPushButton("Refresh All")

        button_layout.addWidget(insert_btn)
        button_layout.addWidget(update_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addStretch(1)
        button_layout.addWidget(search_label)
        button_layout.addWidget(self.cs_search_input)
        button_layout.addWidget(search_btn)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)

        self.cs_table = QTableWidget()
        layout.addWidget(self.cs_table)

        insert_btn.clicked.connect(self.insert_constituency_statistics)
        update_btn.clicked.connect(self.update_constituency_statistics)
        delete_btn.clicked.connect(self.delete_constituency_statistics)
        search_btn.clicked.connect(self.search_constituency_statistics)
        refresh_btn.clicked.connect(self.display_all_constituency_statistics)
        self.cs_table.itemSelectionChanged.connect(self.load_constituency_statistics_data_to_form)

        self.populate_constituency_statistics_combos()
        self.display_all_constituency_statistics()

    def populate_constituency_statistics_combos(self):
        self.cs_election_id_combo.clear()
        self.cs_constituency_id_combo.clear()
        self.cs_district_combo.clear()

        elections = self.execute_stored_procedure("sp_get_all_elections", fetch_results=True)
        if elections:
            for election in elections:
                self.cs_election_id_combo.addItem(election[0])

        constituency_details = self.execute_stored_procedure("sp_get_all_constituency_details", fetch_results=True)
        if constituency_details:
            for cd in constituency_details:
                self.cs_constituency_id_combo.addItem(cd[0])
                self.cs_district_combo.addItem(cd[1])


    def insert_constituency_statistics(self):
        stats_id = self.cs_stats_id_input.text().strip()
        election_id = self.cs_election_id_combo.currentText()
        constituency_id = self.cs_constituency_id_combo.currentText()
        district = self.cs_district_combo.currentText()
        valid_votes_str = self.cs_valid_votes_input.text().strip()
        rejected_votes_str = self.cs_rejected_votes_input.text().strip()
        registered_votes_str = self.cs_registered_votes_input.text().strip()
        total_votes_str = self.cs_total_votes_input.text().strip()
        turnout_percentage_str = self.cs_turnout_percentage_input.text().strip()

        if not (stats_id and election_id and constituency_id and district and
                valid_votes_str and rejected_votes_str and registered_votes_str and
                total_votes_str and turnout_percentage_str):
            self.show_message("Input Error", "All fields are required.", QMessageBox.Warning)
            return

        try:
            valid_votes = int(valid_votes_str)
            rejected_votes = int(rejected_votes_str)
            registered_votes = int(registered_votes_str)
            total_votes = int(total_votes_str)
            turnout_percentage = float(turnout_percentage_str)
        except ValueError:
            self.show_message("Input Error", "Votes fields must be integers and Turnout Percentage a number.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_insert_constituency_statistics",
                                               (stats_id, election_id, constituency_id, district,
                                                valid_votes, rejected_votes, registered_votes,
                                                total_votes, turnout_percentage))
        if result:
            self.show_message("Success", "Constituency Statistics inserted successfully!")
            self.clear_constituency_statistics_form()
            self.display_all_constituency_statistics()

    def update_constituency_statistics(self):
        stats_id = self.cs_stats_id_input.text().strip()
        election_id = self.cs_election_id_combo.currentText()
        constituency_id = self.cs_constituency_id_combo.currentText()
        district = self.cs_district_combo.currentText()
        valid_votes_str = self.cs_valid_votes_input.text().strip()
        rejected_votes_str = self.cs_rejected_votes_input.text().strip()
        registered_votes_str = self.cs_registered_votes_input.text().strip()
        total_votes_str = self.cs_total_votes_input.text().strip()
        turnout_percentage_str = self.cs_turnout_percentage_input.text().strip()

        if not (stats_id and election_id and constituency_id and district and
                valid_votes_str and rejected_votes_str and registered_votes_str and
                total_votes_str and turnout_percentage_str):
            self.show_message("Input Error", "All fields are required for update.", QMessageBox.Warning)
            return

        try:
            valid_votes = int(valid_votes_str)
            rejected_votes = int(rejected_votes_str)
            registered_votes = int(registered_votes_str)
            total_votes = int(total_votes_str)
            turnout_percentage = float(turnout_percentage_str)
        except ValueError:
            self.show_message("Input Error", "Votes fields must be integers and Turnout Percentage a number.", QMessageBox.Warning)
            return

        result = self.execute_stored_procedure("sp_update_constituency_statistics",
                                               (stats_id, election_id, constituency_id, district,
                                                valid_votes, rejected_votes, registered_votes,
                                                total_votes, turnout_percentage))
        if result:
            self.show_message("Success", "Constituency Statistics updated successfully!")
            self.clear_constituency_statistics_form()
            self.display_all_constituency_statistics()

    def delete_constituency_statistics(self):
        stats_id = self.cs_stats_id_input.text().strip()
        if not stats_id:
            self.show_message("Input Error", "Stats ID is required for deletion.", QMessageBox.Warning)
            return

        confirm = QMessageBox.question(self, "Confirm Delete",
                                       f"Are you sure you want to delete Statistics ID: {stats_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            result = self.execute_stored_procedure("sp_delete_constituency_statistics", (stats_id,))
            if result:
                self.show_message("Success", "Constituency Statistics deleted successfully!")
                self.clear_constituency_statistics_form()
                self.display_all_constituency_statistics()

    def search_constituency_statistics(self):
        search_term = self.cs_search_input.text().strip()
        if not search_term:
            self.display_all_constituency_statistics()
            return
        data = self.execute_stored_procedure("sp_search_constituency_statistics", (search_term,), fetch_results=True)
        headers = ["Stats ID", "Election ID", "Constituency ID", "District", "Valid Votes",
                   "Rejected Votes", "Registered Votes", "Total Votes", "Turnout Percentage"]
        self.populate_table(self.cs_table, data, headers)

    def display_all_constituency_statistics(self):
        data = self.execute_stored_procedure("sp_get_all_constituency_statistics", fetch_results=True)
        headers = ["Stats ID", "Election ID", "Constituency ID", "District", "Valid Votes",
                   "Rejected Votes", "Registered Votes", "Total Votes", "Turnout Percentage"]
        self.populate_table(self.cs_table, data, headers)

    def load_constituency_statistics_data_to_form(self):
        selected_items = self.cs_table.selectedItems()
        if selected_items:
            row = selected_items[0].row()
            self.cs_stats_id_input.setText(self.cs_table.item(row, 0).text())
            self.cs_election_id_combo.setCurrentIndex(self.cs_election_id_combo.findText(self.cs_table.item(row, 1).text()))
            self.cs_constituency_id_combo.setCurrentIndex(self.cs_constituency_id_combo.findText(self.cs_table.item(row, 2).text()))
            self.cs_district_combo.setCurrentIndex(self.cs_district_combo.findText(self.cs_table.item(row, 3).text()))
            self.cs_valid_votes_input.setText(self.cs_table.item(row, 4).text())
            self.cs_rejected_votes_input.setText(self.cs_table.item(row, 5).text())
            self.cs_registered_votes_input.setText(self.cs_table.item(row, 6).text())
            self.cs_total_votes_input.setText(self.cs_table.item(row, 7).text())
            self.cs_turnout_percentage_input.setText(self.cs_table.item(row, 8).text())
        else:
            self.clear_constituency_statistics_form()

    def clear_constituency_statistics_form(self):
        self.cs_stats_id_input.clear()
        self.cs_election_id_combo.setCurrentIndex(-1)
        self.cs_constituency_id_combo.setCurrentIndex(-1)
        self.cs_district_combo.setCurrentIndex(-1)
        self.cs_valid_votes_input.clear()
        self.cs_rejected_votes_input.clear()
        self.cs_registered_votes_input.clear()
        self.cs_total_votes_input.clear()
        self.cs_turnout_percentage_input.clear()
        self.cs_search_input.clear()


    def closeEvent(self, event):
        """Closes the database connection when the application exits."""
        if self.db_connection and self.db_connection.is_connected():
            self.db_connection.close()
            print("Database connection closed.")
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DatabaseGUI()
    window.show()
    sys.exit(app.exec_())

