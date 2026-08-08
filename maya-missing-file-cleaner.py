"""
Missing File Cleaner v2.1 for Autodesk Maya
Compatible with Maya 2018 through 2026+ (Python 2.7 & 3.x)

Batch cleans broken/missing file texture paths upon opening a Maya scene
without hanging the viewport or corrupting missing node metadata.
"""

import os
import maya.cmds as cmds
import maya.OpenMayaUI as omui

# ==============================================================================
# 1. PYSIDE / QT COMPATIBILITY BINDINGS
# ==============================================================================

try:
    from PySide2 import QtCore, QtGui, QtWidgets
    from shiboken2 import wrapInstance
except ImportError:
    try:
        from PySide6 import QtCore, QtGui, QtWidgets
        from shiboken6 import wrapInstance
    except ImportError:
        raise RuntimeError("Neither PySide2 nor PySide6 bindings were found.")

# Qt Enum handling across PySide versions
HAND_CURSOR = getattr(QtCore.Qt, "PointingHandCursor", None)
if HAND_CURSOR is None:
    HAND_CURSOR = QtCore.Qt.CursorShape.PointingHandCursor


def get_maya_main_window():
    """Retrieve Maya's main window handle for Qt parenting."""
    main_window_ptr = omui.MQtUtil.mainWindow()
    if main_window_ptr:
        return wrapInstance(int(main_window_ptr), QtWidgets.QWidget)
    return None


# ==============================================================================
# 2. MAIN USER INTERFACE CLASS
# ==============================================================================

class MissingFileCleanerUI(QtWidgets.QDialog):
    def __init__(self, parent=get_maya_main_window()):
        super(MissingFileCleanerUI, self).__init__(parent)

        self.setWindowTitle("Missing File Cleaner v2.1")
        self.setMinimumWidth(540)

        # Remove context help button (?) from dialog header
        help_flag = getattr(QtCore.Qt, "WindowContextHelpButtonHint", None)
        if help_flag:
            self.setWindowFlags(self.windowFlags() ^ help_flag)

        self.setup_styles()
        self.build_ui()

    # --------------------------------------------------------------------------
    # UI Styling
    # --------------------------------------------------------------------------
    def setup_styles(self):
        """Applies a dark studio aesthetic matching Maya's native UI."""
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                color: #e0e0e0;
                font-family: 'Segoe UI', Sans-Serif;
                font-size: 12px;
            }
            QLabel { color: #b0b0b0; }
            QLineEdit {
                background-color: #1e1e1e;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 6px;
                color: #ffffff;
            }
            QLineEdit:focus { border: 1px solid #5285a6; }
            QPushButton {
                background-color: #3a3a3a;
                border: 1px solid #4a4a4a;
                border-radius: 4px;
                color: #ffffff;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #4a4a4a; border-color: #606060; }
            QPushButton:pressed { background-color: #2a2a2a; }
            QPushButton#ActionButton {
                background-color: #2b5b84;
                border: 1px solid #3a72a3;
                font-size: 13px;
                padding: 10px;
            }
            QPushButton#ActionButton:hover { background-color: #366f9f; }
            QCheckBox { color: #cccccc; spacing: 8px; }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 3px;
                border: 1px solid #4a4a4a;
                background-color: #1e1e1e;
            }
            QCheckBox::indicator:checked {
                background-color: #5285a6;
                border: 1px solid #68a0c6;
            }
            QTreeWidget {
                background-color: #1e1e1e;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                color: #d0d0d0;
            }
            QHeaderView::section {
                background-color: #252525;
                color: #888888;
                padding: 4px;
                border: none;
                border-bottom: 1px solid #3c3c3c;
                font-weight: bold;
            }
            QGroupBox {
                font-weight: bold;
                color: #aaaaaa;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                margin-top: 6px;
                padding-top: 10px;
            }
        """)

    # --------------------------------------------------------------------------
    # UI Layout Construction
    # --------------------------------------------------------------------------
    def build_ui(self):
        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(16, 16, 16, 16)

        # Header Title
        header_title = QtWidgets.QLabel("Scene File Path Cleaner")
        header_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        header_sub = QtWidgets.QLabel("Batch clean non-existent texture paths upon opening Maya scenes.")
        main_layout.addWidget(header_title)
        main_layout.addWidget(header_sub)

        # Scene Selection Field
        scene_layout = QtWidgets.QHBoxLayout()
        self.scene_path_edit = QtWidgets.QLineEdit()
        self.scene_path_edit.setPlaceholderText("Select Maya scene (.mb, .ma)...")

        browse_btn = QtWidgets.QPushButton("Browse")
        browse_btn.setCursor(HAND_CURSOR)
        browse_btn.clicked.connect(self.browse_scene)

        scene_layout.addWidget(self.scene_path_edit)
        scene_layout.addWidget(browse_btn)
        main_layout.addLayout(scene_layout)

        # Execution Options
        options_group = QtWidgets.QGroupBox("Execution Options")
        options_layout = QtWidgets.QVBoxLayout(options_group)

        self.chk_bbox = QtWidgets.QCheckBox("Force Viewport to Bounding Box")
        self.chk_bbox.setChecked(True)

        self.chk_suspend = QtWidgets.QCheckBox("Suspend Viewport Refresh on Load")
        self.chk_suspend.setChecked(True)

        self.chk_auto_save = QtWidgets.QCheckBox("Auto Save Scene After Removal")
        self.chk_auto_save.setChecked(True)

        options_layout.addWidget(self.chk_bbox)
        options_layout.addWidget(self.chk_suspend)
        options_layout.addWidget(self.chk_auto_save)
        main_layout.addWidget(options_group)

        # Action Button (Double ampersand fixes the '&&' text issue)
        self.process_btn = QtWidgets.QPushButton("Open Scene && Clean Paths")
        self.process_btn.setObjectName("ActionButton")
        self.process_btn.setCursor(HAND_CURSOR)
        self.process_btn.clicked.connect(self.run_process)
        main_layout.addWidget(self.process_btn)

        # Cleanup Results Tree Widget
        self.tree = QtWidgets.QTreeWidget()
        self.tree.setHeaderLabels(["File Node", "Connected Material", "Missing Path"])
        self.tree.setColumnWidth(0, 120)
        self.tree.setColumnWidth(1, 140)
        main_layout.addWidget(self.tree)

        # Footer Status Indicator
        self.status_lbl = QtWidgets.QLabel("Status: Ready")
        main_layout.addWidget(self.status_lbl)

    # ==========================================================================
    # 3. CORE LOGIC & ACTIONS
    # ==========================================================================

    def browse_scene(self):
        """Prompt file dialog to select target Maya file."""
        result = cmds.fileDialog2(
            fileMode=1,
            caption="Select Maya Scene",
            fileFilter="Maya Files (*.mb *.ma)"
        )
        if result:
            self.scene_path_edit.setText(result[0])

    def get_connected_material(self, file_node):
        """Find shader materials downstream of the specified file node."""
        try:
            history = cmds.listHistory(file_node, future=True) or []
            materials = cmds.ls(history, materials=True) or []
            if materials:
                return ", ".join(list(set(materials)))
        except Exception:
            pass
        return "None"

    def run_process(self):
        """Executes viewport optimization, scene opening, and file path stripping."""
        scene_path = self.scene_path_edit.text().strip()
        if not scene_path or not os.path.exists(scene_path):
            cmds.warning("Please specify a valid Maya scene file path.")
            self.status_lbl.setText("Status: Error - Invalid scene path.")
            return

        self.tree.clear()
        self.status_lbl.setText("Status: Opening scene...")
        QtWidgets.QApplication.processEvents()

        # Step 1: Force Bounding Box Display
        if self.chk_bbox.isChecked():
            try:
                panels = cmds.getPanel(type="modelPanel") or []
                for panel in panels:
                    cmds.modelEditor(panel, e=True, displayAppearance="boundingBox")
            except Exception:
                pass

        # Step 2: Suspend Viewport Refreshing
        if self.chk_suspend.isChecked():
            try:
                cmds.refresh(suspend=True)
            except Exception:
                pass

        # Step 3: Open Target Scene
        try:
            cmds.file(scene_path, open=True, force=True, prompt=False, ignoreVersion=True)
        except Exception as err:
            cmds.refresh(suspend=False)
            self.status_lbl.setText("Status: Failed to open scene.")
            cmds.confirmDialog(title="Error", message=str(err), button=["OK"])
            return

        # Step 4: Scan and Clear Broken Texture Paths
        removed_count = 0
        file_nodes = cmds.ls(type="file") or []

        for node in file_nodes:
            try:
                path = cmds.getAttr(node + ".fileTextureName")
                if not path:
                    continue

                if not os.path.exists(path):
                    material = self.get_connected_material(node)
                    cmds.setAttr(node + ".fileTextureName", "", type="string")

                    item = QtWidgets.QTreeWidgetItem([node, material, path])
                    self.tree.addTopLevelItem(item)
                    removed_count += 1
            except Exception:
                pass

        # Step 5: Restore Viewport Refresh
        if self.chk_suspend.isChecked():
            try:
                cmds.refresh(suspend=False)
            except Exception:
                pass

        # Step 6: Save Cleaned Scene
        if self.chk_auto_save.isChecked():
            try:
                cmds.file(save=True)
                saved_msg = " Scene saved."
            except Exception:
                saved_msg = " Save failed."
        else:
            saved_msg = " (Scene unsaved)."

        self.status_lbl.setText("Status: Done. Cleared %d missing paths.%s" % (removed_count, saved_msg))


# ==============================================================================
# 4. SCRIPT ENTRY POINT
# ==============================================================================

def show_cleaner_ui():
    """Utility launcher to instance the window without UI duplication."""
    global maya_missing_file_cleaner_ui
    try:
        maya_missing_file_cleaner_ui.close()
        maya_missing_file_cleaner_ui.deleteLater()
    except NameError:
        pass

    maya_missing_file_cleaner_ui = MissingFileCleanerUI()
    maya_missing_file_cleaner_ui.show()


if __name__ == "__main__":
    show_cleaner_ui()