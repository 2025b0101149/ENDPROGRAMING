import re
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal, Slot, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPixmap, QShortcut, QKeySequence, QSyntaxHighlighter, QTextCharFormat, QTextDocument
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QPlainTextEdit, QTextBrowser, QTabWidget, QComboBox,
    QSplitter, QFileDialog, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QInputDialog, QTableWidget, QTableWidgetItem, QProgressBar,
)
from . import core


class Signals(QObject):
    done = Signal(object)
    failed = Signal(str)


class Job(QRunnable):
    def __init__(self, function):
        super().__init__()
        self.function = function
        self.signals = Signals()

    @Slot()
    def run(self):
        try:
            self.signals.done.emit(self.function())
        except Exception as exc:
            self.signals.failed.emit(f"{type(exc).__name__}: {exc}")


class Highlight(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.rules = []
        for pattern, color in [
            (r"\b(def|class|return|if|else|elif|for|while|in|import|from|as|try|except|with|pass|break|continue|int|long|auto|void|bool|const|struct|using|namespace|include|public|private|new)\b", "#82aaff"),
            (r"\b\d+(?:\.\d+)?\b", "#f78c6c"),
            (r"""("[^"\n]*"|'[^'\n]*')""", "#c3e88d"),
            (r"(//|#).*", "#8795a1"),
        ]:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            self.rules.append((re.compile(pattern), fmt))

    def highlightBlock(self, text):
        for pattern, fmt in self.rules:
            for match in pattern.finditer(text):
                self.setFormat(match.start(), match.end() - match.start(), fmt)


def button(label, callback, layout):
    widget = QPushButton(label)
    if label in ("Run code", "Explain", "Solution", "Search"):
        widget.setObjectName("primary")
    widget.clicked.connect(callback)
    layout.addWidget(widget)
    return widget


def row(parent):
    layout = QHBoxLayout()
    parent.addLayout(layout)
    return layout


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ENDPROGRAMING")
        self.resize(1360, 860)
        self.pool = QThreadPool.globalInstance()
        self.jobs = set()
        self.progress = core.Progress()
        self.last_output = ""
        self.last_result = ""
        self.test_cases = []
        self.remaining = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.tabs = QTabWidget()
        container = QWidget()
        shell = QHBoxLayout(container)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(205)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(14, 20, 14, 18)
        root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
        brand = QLabel()
        brand.setPixmap(QPixmap(str(root / "assets" / "icon.png")).scaled(48, 48, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        side.addWidget(brand)
        title = QLabel("ENDPROGRAMING")
        title.setObjectName("section")
        side.addWidget(title)
        subtitle = QLabel("CODING STUDIO")
        subtitle.setObjectName("eyebrow")
        side.addWidget(subtitle)
        side.addSpacing(24)
        self.navigation = QListWidget()
        self.navigation.setObjectName("navigation")
        self.navigation.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.navigation.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.navigation.addItems(["01   Workspace", "02   Problem search", "03   Progress", "04   Study guide"])
        self.navigation.setFixedHeight(225)
        side.addWidget(self.navigation)
        side.addStretch()
        tip = QLabel("STUDY TIP\nStart with a hint, then try your own solution.")
        tip.setObjectName("muted")
        tip.setWordWrap(True)
        side.addWidget(tip)
        main = QWidget()
        outer = QVBoxLayout(main)
        outer.setContentsMargins(20, 16, 20, 12)
        self.heading = QLabel("Study workspace")
        self.heading.setObjectName("heading")
        outer.addWidget(self.heading)
        self.subheading = QLabel("Practice, run code and learn with your AI tutor.")
        self.subheading.setObjectName("muted")
        outer.addWidget(self.subheading)
        outer.addSpacing(8)
        self.tabs.tabBar().hide()
        outer.addWidget(self.tabs)
        shell.addWidget(sidebar)
        shell.addWidget(main, 1)
        self.navigation.currentRowChanged.connect(self.navigate)
        self.setCentralWidget(container)
        self.workspace()
        self.discovery()
        self.history()
        self.guide()
        self.navigation.setCurrentRow(0)
        self.busy = QProgressBar()
        self.busy.setRange(0, 0)
        self.busy.setMaximumWidth(120)
        self.busy.hide()
        self.statusBar().addPermanentWidget(self.busy)
        self.run_shortcut = QShortcut(QKeySequence("Ctrl+Return"), self)
        self.run_shortcut.activated.connect(self.run)
        self.search_shortcut = QShortcut(QKeySequence("Ctrl+K"), self)
        self.search_shortcut.activated.connect(lambda: self.navigation.setCurrentRow(1))
        self.statusBar().showMessage("Ready · Start with the sample or import a problem.")

    def navigate(self, index):
        if index < 0:
            return
        self.tabs.setCurrentIndex(index)
        titles = ["Study workspace", "Discover problems", "Learning progress", "Study guide"]
        descriptions = ["Practice, run code and learn with your AI tutor.",
                        "Find challenges by topic or explore competitive platforms.",
                        "Review your sessions and identify topics to revisit.",
                        "Follow a guided path through your practice session."]
        self.heading.setText(titles[index])
        self.subheading.setText(descriptions[index])

    def task(self, function, success):
        job = Job(function)
        self.jobs.add(job)
        self.busy.show()
        self.statusBar().showMessage("Working…")
        def done(value):
            self.jobs.discard(job)
            self.busy.setVisible(bool(self.jobs))
            self.statusBar().showMessage("Done", 4000)
            success(value)
        def failed(message):
            self.jobs.discard(job)
            self.busy.setVisible(bool(self.jobs))
            self.statusBar().showMessage("Operation failed", 5000)
            QMessageBox.warning(self, "Operation failed", message)
        job.signals.done.connect(done)
        job.signals.failed.connect(failed)
        self.pool.start(job)

    def workspace(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        tools = row(layout)
        button("Sample", lambda: self.problem.setPlainText(core.SAMPLE), tools)
        button("Import PDF", self.import_pdf, tools)
        button("Import link", self.import_link, tools)
        button("Export notes PDF", self.export_pdf, tools)
        button("Save progress", self.save_progress, tools)
        button("AI settings", self.ai_settings, tools)
        self.clock_label = QLabel("Practice timer")
        tools.addWidget(self.clock_label)
        button("Timer", self.start_timer, tools)
        split = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(split, 1)
        left = QWidget()
        ll = QVBoxLayout(left)
        problem_heading = QLabel("Problem statement")
        problem_heading.setObjectName("section")
        ll.addWidget(problem_heading)
        self.problem = QPlainTextEdit(core.SAMPLE)
        ll.addWidget(self.problem, 2)
        tutor_heading = QLabel("AI tutor  ·  Guided learning")
        tutor_heading.setObjectName("section")
        ll.addWidget(tutor_heading)
        actions = row(ll)
        for mode in ["Hint 1", "Hint 2", "Explain", "Solution", "Review code"]:
            button(mode, lambda checked=False, m=mode: self.ask(m), actions)
        extra = row(ll)
        button("Dry run", lambda: self.ask("Dry run"), extra)
        button("Edge cases", lambda: self.ask("Edge cases"), extra)
        self.answer = QTextBrowser()
        self.answer.setOpenExternalLinks(False)
        ll.addWidget(self.answer, 3)
        copyrow = row(ll)
        button("Copy answer", lambda: QApplication.clipboard().setText(self.last_output), copyrow)
        button("Load solution code", self.load_solution, copyrow)
        split.addWidget(left)
        right = QWidget()
        rl = QVBoxLayout(right)
        controls = row(rl)
        editor_heading = QLabel("Code editor")
        editor_heading.setObjectName("section")
        rl.addWidget(editor_heading)
        self.language = QComboBox()
        self.code_buffers = {"Python": "a, b = map(int, input().split())\nprint(a + b)\n"}
        self.active_language = "Python"
        self.language.addItems(["Python", "C++"])
        self.language.currentTextChanged.connect(self.change_language)
        controls.addWidget(self.language)
        button("Open code", self.open_code, controls)
        button("Save code", self.save_code, controls)
        self.editor = QPlainTextEdit("a, b = map(int, input().split())\nprint(a + b)\n")
        self.editor.setFont(QFont("Consolas", 11))
        self.highlighter = Highlight(self.editor.document())
        rl.addWidget(self.editor, 4)
        runrow = row(rl)
        button("Run code", self.run, runrow)
        button("Add test", self.add_test, runrow)
        button("Run tests", self.run_tests, runrow)
        rl.addWidget(QLabel("Standard input"))
        self.stdin = QPlainTextEdit("2 3\n")
        self.stdin.setMaximumHeight(85)
        rl.addWidget(self.stdin)
        rl.addWidget(QLabel("Output"))
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        rl.addWidget(self.output, 2)
        split.addWidget(right)
        split.setSizes([590, 590])
        self.tabs.addTab(page, "Study workspace")

    def change_language(self, language):
        self.code_buffers[self.active_language] = self.editor.toPlainText()
        self.active_language = language
        template = "#include <iostream>\nusing namespace std;\nint main() {\n    long long a, b;\n    cin >> a >> b;\n    cout << a + b << '\\n';\n}\n"
        self.editor.setPlainText(self.code_buffers.get(language, template))

    def ai_settings(self):
        import os
        from PySide6.QtWidgets import QLineEdit
        key, ok = QInputDialog.getText(self, "AI settings", "OpenAI API key for this session",
                                       QLineEdit.EchoMode.Password)
        if not ok:
            return
        if key.strip():
            os.environ["OPENAI_API_KEY"] = key.strip()
        model, ok = QInputDialog.getText(self, "AI settings", "Model name",
                                          text=os.environ.get("CPSTUDY_MODEL", "gpt-5"))
        if ok and model.strip():
            os.environ["CPSTUDY_MODEL"] = model.strip()
        self.statusBar().showMessage("AI settings updated for this session", 4000)

    def ask(self, mode):
        problem = self.problem.toPlainText()
        code = self.editor.toPlainText()
        error = self.last_result
        self.task(lambda: core.tutor(problem, mode, code if mode in ("Review code", "Dry run") else "", error if mode == "Review code" else ""), self.show_answer)

    def show_answer(self, value):
        self.last_output = value
        self.answer.setMarkdown(value)

    def load_solution(self):
        language = self.language.currentText()
        tag = "python" if language == "Python" else "cpp"
        blocks = re.findall(r"```([^\n`]*?)\n(.*?)```", self.last_output, re.S)
        for label, code in blocks:
            if label.strip().lower() in ({"python", "py"} if tag == "python" else {"cpp", "c++", "cxx"}):
                self.editor.setPlainText(code)
                return
        QMessageBox.information(self, "No code found", "Request a full solution first.")

    def run(self):
        code, lang, data = self.editor.toPlainText(), self.language.currentText(), self.stdin.toPlainText()
        self.task(lambda: core.run_program(code, lang, data), self.show_run)

    def show_run(self, result):
        self.last_result = result
        self.output.setPlainText(result)

    def add_test(self):
        value, ok = QInputDialog.getMultiLineText(self, "Add test input", "Enter a new input case", self.stdin.toPlainText())
        if ok:
            expected, ok = QInputDialog.getMultiLineText(self, "Expected output", "Enter expected output")
            if ok:
                self.test_cases.append((value, expected))
                self.statusBar().showMessage(f"Added test {len(self.test_cases)}", 4000)

    def run_tests(self):
        if not self.test_cases:
            QMessageBox.information(self, "Tests", "Add a test first.")
            return
        code, lang, cases = self.editor.toPlainText(), self.language.currentText(), list(self.test_cases)
        def execute():
            lines = []
            for i, (value, expected) in enumerate(cases, 1):
                result = core.run_program(code, lang, value)
                actual = result.partition("\n")[2]
                passed = result.startswith("Exit code: 0\n") and actual.split() == expected.split()
                lines.append(f"Test {i}: {'PASS' if passed else 'FAIL'}\n{result}\nExpected: {expected}")
            return "\n\n".join(lines)
        self.task(execute, self.show_run)

    def open_code(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open code", "", "Code (*.py *.cpp *.cc *.cxx);;All files (*)")
        if path:
            try:
                self.language.setCurrentText("Python" if Path(path).suffix == ".py" else "C++")
                self.editor.setPlainText(Path(path).read_text(encoding="utf-8"))
            except Exception as exc:
                QMessageBox.warning(self, "Open failed", str(exc))

    def save_code(self):
        ext = ".py" if self.language.currentText() == "Python" else ".cpp"
        path, _ = QFileDialog.getSaveFileName(self, "Save code", "solution" + ext)
        if path:
            try:
                Path(path).write_text(self.editor.toPlainText(), encoding="utf-8")
            except Exception as exc:
                QMessageBox.warning(self, "Save failed", str(exc))

    def import_pdf(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import PDF", "", "PDF (*.pdf)")
        if path:
            self.task(lambda: core.read_pdf(path), self.set_problem)

    def import_link(self):
        url, ok = QInputDialog.getText(self, "Import problem", "Codeforces HTTPS problem link")
        if ok and url:
            self.task(lambda: core.read_link(url), self.set_problem)

    def set_problem(self, value):
        if not value.strip():
            QMessageBox.information(self, "No text", "This PDF may be scanned. Paste its text manually.")
            return
        self.problem.setPlainText(value)
        self.navigation.setCurrentRow(0)

    def export_pdf(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export study notes", "study-notes.pdf", "PDF (*.pdf)")
        if path:
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(path)
            doc = QTextDocument()
            doc.setPlainText(self.problem.toPlainText() + "\n\nTutor notes\n" + self.last_output + "\n\n" + self.editor.toPlainText())
            doc.print_(printer)
            self.statusBar().showMessage("PDF exported", 5000)

    def save_progress(self):
        title, ok = QInputDialog.getText(self, "Save progress", "Problem title")
        if not ok or not title.strip():
            return
        topic, ok = QInputDialog.getText(self, "Save progress", "Topic (e.g. arrays)")
        if not ok:
            return
        status, ok = QInputDialog.getItem(self, "Save progress", "Status", ["Attempted", "Solved", "Needs practice"], 0, False)
        if ok:
            self.progress.save(title, topic, status, self.last_output)
            self.refresh_history()
            self.statusBar().showMessage("Progress saved", 4000)

    def discovery(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Search the Codeforces problem catalog"))
        controls = row(layout)
        self.query = QLineEdit()
        self.query.setPlaceholderText("Name or contest ID")
        controls.addWidget(self.query)
        self.tag = QLineEdit()
        self.tag.setPlaceholderText("Topic, e.g. graphs")
        controls.addWidget(self.tag)
        button("Search", self.search, controls)
        external = row(layout)
        self.platform = QComboBox()
        self.platform.addItems(["LeetCode", "CodeChef", "AtCoder", "Codeforces"])
        external.addWidget(self.platform)
        button("Search platform on web", self.web_search, external)
        self.query.returnPressed.connect(self.search)
        self.results = QListWidget()
        layout.addWidget(self.results)
        button("Import selected problem", self.import_selected, layout)
        self.results.itemDoubleClicked.connect(lambda _: self.import_selected())
        self.tabs.addTab(page, "Problem search")

    def search(self):
        query, tag = self.query.text(), self.tag.text()
        self.task(lambda: core.search_codeforces(query, tag), self.show_results)

    def web_search(self):
        import webbrowser
        from urllib.parse import quote_plus
        domains = {"LeetCode": "leetcode.com/problems", "CodeChef": "codechef.com/problems",
                   "AtCoder": "atcoder.jp/contests", "Codeforces": "codeforces.com/problemset"}
        terms = f"site:{domains[self.platform.currentText()]} {self.query.text()} {self.tag.text()}"
        webbrowser.open("https://www.google.com/search?q=" + quote_plus(terms))

    def show_results(self, values):
        self.results.clear()
        for p in values:
            item = QListWidgetItem(f"{p.get('contestId', '?')}{p.get('index', '')}  ·  {p['name']}  ·  rating {p.get('rating', '—')}")
            item.setData(Qt.ItemDataRole.UserRole, p)
            self.results.addItem(item)
        self.statusBar().showMessage(f"{len(values)} results (up to 250)", 5000)

    def import_selected(self):
        item = self.results.currentItem()
        if item:
            p = item.data(Qt.ItemDataRole.UserRole)
            if "contestId" not in p:
                QMessageBox.information(self, "Unavailable", "This problem has no contest link.")
                return
            self.task(lambda: core.read_link(core.cf_url(p)), self.set_problem)

    def history(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        self.summary = QLabel("Practice history")
        layout.addWidget(self.summary)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Problem", "Topic", "Status", "Date (UTC)"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)
        self.note_view = QTextBrowser()
        layout.addWidget(self.note_view)
        self.table.cellClicked.connect(self.show_note)
        self.tabs.addTab(page, "Progress")
        self.refresh_history()

    def refresh_history(self):
        self.history_rows = self.progress.rows()
        from collections import Counter
        counts = Counter(topic for _, topic, status, _, _ in self.history_rows if topic and status != "Solved")
        focus = ", ".join(topic for topic, _ in counts.most_common(3)) or "No pending topics"
        solved = sum(status == "Solved" for _, _, status, _, _ in self.history_rows)
        self.summary.setText(f"Sessions: {len(self.history_rows)}  ·  Solved: {solved}  ·  Review topics: {focus}")
        self.table.setRowCount(len(self.history_rows))
        for r, (title, topic, status, created, notes) in enumerate(self.history_rows):
            for c, value in enumerate([title, topic, status, created]):
                self.table.setItem(r, c, QTableWidgetItem(value or ""))
        self.table.resizeColumnsToContents()

    def show_note(self, r, _):
        self.note_view.setMarkdown(self.history_rows[r][4] or "No notes saved.")

    def start_timer(self):
        minutes, ok = QInputDialog.getInt(self, "Practice timer", "Minutes", 25, 1, 240)
        if ok:
            self.remaining = minutes * 60
            self.timer.start(1000)
            self.tick_label()

    def tick_label(self):
        self.clock_label.setText(f"{self.remaining // 60:02}:{self.remaining % 60:02}")

    def tick(self):
        self.remaining = max(0, self.remaining - 1)
        self.tick_label()
        if not self.remaining:
            self.timer.stop()
            QMessageBox.information(self, "Practice timer", "Time is up.")

    def guide(self):
        view = QTextBrowser()
        view.setOpenExternalLinks(True)
        view.setMarkdown("""# Study guide
1. Search Codeforces, import a link or PDF, or paste a statement.
2. Read the examples and write your own approach.
3. Request Hint 1, then Hint 2 if needed.
4. Implement in Python or C++. Run with sample and edge-case inputs.
5. Use Explain to study the algorithm. Reveal Solution when ready.
6. Save progress with a topic and status. Review your notes in Progress.

## Learning path
Start with input/output, loops and arrays. Continue with sorting, prefix sums,
binary search, greedy algorithms, graphs and dynamic programming.

## Requirements
AI features need an OpenAI API key and an available model. Set OPENAI_API_KEY
before launching. C++ execution requires g++ on PATH. The packaged app requires
an installed Python on PATH for Python execution.

Run only code you trust. Local execution has a time limit and is not isolated.
Codeforces access depends on the platform. For other sites, paste the statement.
""")
        self.tabs.addTab(view, "Guide")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ENDPROGRAMING")
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    theme = root / "assets" / "theme.qss"
    if theme.exists():
        app.setStyleSheet(theme.read_text(encoding="utf-8"))
    icon = QIcon(str(root / "assets" / "icon.svg"))
    app.setWindowIcon(icon)
    window = Window()
    window.show()
    sys.exit(app.exec())
