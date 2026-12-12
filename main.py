# ============================================================
# POLYCODE IDE 5.0
# Полностью замени содержимое main.py этим кодом.
# Старый код оставлять не нужно.
#
# Команды для терминала PowerShell в PyCharm:
#
# Set-Location ([Environment]::GetFolderPath("Desktop"))
# python -m pip install PyQt5 pyinstaller
#
# Запуск редактора без установки:
# python main.py --editor
#
# Запуск установщика:
# python main.py
#
# Создание иконки:
# python main.py --make-icon
#
# Создание EXE:
# python -m PyInstaller --clean --noconfirm --onefile --windowed --name PolyCodeSetup --icon PolyCode.ico main.py
#
# Готовый EXE появится в папке dist.
# Сборка EXE и установка WinGet под Windows не проверялись.
# Запускай только доверенный программный код.
# ============================================================

import base64
import codecs
import ctypes
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

from pathlib import Path

from PyQt5.QtCore import (
    Qt,
    QTimer,
    QSettings,
    QProcess,
    QProcessEnvironment,
    QObject,
    QEvent,
    QUrl,
    QElapsedTimer,
    QTemporaryDir,
    QBuffer,
    QIODevice,
    QRectF,
    QPropertyAnimation,
    QStandardPaths
)

from PyQt5.QtGui import (
    QIcon,
    QPainter,
    QPen,
    QColor,
    QPixmap,
    QLinearGradient,
    QFont,
    QSyntaxHighlighter,
    QTextCursor,
    QKeySequence
)

from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QMainWindow,
    QDialog,
    QPushButton,
    QAbstractButton,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QCheckBox,
    QMenu,
    QMenuBar,
    QListWidget,
    QListWidgetItem,
    QPlainTextEdit,
    QFileDialog,
    QMessageBox,
    QSplitter,
    QLineEdit,
    QInputDialog
)

from PyQt5.QtMultimedia import QSoundEffect


# ============================================================
# НАСТРОЙКИ
# ============================================================

APP_NAME = "PolyCode"
VERSION = "5.0"

WIN = os.name == "nt"

EXE = getattr(sys, "frozen", False)

SOURCE = Path(
    sys.executable if EXE else __file__
).resolve()

HOME = (
    Path(os.getenv("LOCALAPPDATA", str(Path.home())))
    / "Programs"
    / "PolyCode"
)

TARGET = HOME / (
    "PolyCode.exe" if EXE else "PolyCode.pyw"
)

cfg = QSettings(
    "PolyCode",
    "PolyCodeIDE"
)


# ============================================================
# ЦВЕТОВЫЕ ТЕМЫ
# ============================================================

THEMES = {

    "Белая": (
        "#EEF2FA",
        "#FFFFFF",
        "#19243D",
        "#345ADC",
        "#DCE6FF"
    ),

    "Чёрная": (
        "#101014",
        "#1A1B22",
        "#F5F6FF",
        "#6653DD",
        "#393550"
    ),

    "Фиолетовая": (
        "#1C1530",
        "#2C2046",
        "#F7EFFF",
        "#8052D5",
        "#493865"
    ),

    "Синяя": (
        "#0B172B",
        "#142744",
        "#E7F2FF",
        "#2267C8",
        "#25476B"
    ),

    "Розовая": (
        "#FFF1F7",
        "#FFFFFF",
        "#45283D",
        "#B12C70",
        "#FFD9ED"
    ),

    "Оранжевая": (
        "#FFF5EB",
        "#FFFFFF",
        "#492F23",
        "#B64714",
        "#FFDFC5"
    )
}


def current_theme():

    name = cfg.value(
        "ui/theme",
        "Белая"
    )

    if name not in THEMES:
        return "Белая"

    return name


def apply_theme(name):

    if name not in THEMES:
        name = "Белая"

    cfg.setValue("ui/theme", name)

    bg, panel, fg, accent, hover = THEMES[name]

    QApplication.instance().setStyleSheet(f"""

        QWidget {{
            color: {fg};
            font: 10pt "Segoe UI";
        }}

        QMainWindow, QDialog {{
            background: {bg};
        }}

        QLabel#brand {{
            font: bold 16pt "Segoe UI";
            color: {fg};
        }}

        QMenuBar,
        QMenu,
        QListWidget,
        QPlainTextEdit,
        QLineEdit,
        QPushButton {{
            background: {panel};
            padding: 7px;
            border: 1px solid {hover};
            border-radius: 8px;
            selection-background-color: {accent};
            selection-color: white;
        }}

        QPlainTextEdit {{
            font: 12pt "Consolas";
        }}

        QPushButton {{
            padding: 8px 14px;
        }}

        QListWidget::item {{
            padding: 9px 12px;
            border-radius: 6px;
        }}

        QMenu::item {{
            padding: 9px 25px;
            border-radius: 5px;
        }}

        QMenuBar::item {{
            padding: 6px 12px;
            border-radius: 6px;
        }}

        QPushButton:hover,
        QListWidget::item:hover,
        QMenu::item:selected,
        QMenuBar::item:selected {{
            background: {hover};
        }}

        QPushButton#primary,
        QListWidget::item:selected {{
            background: {accent};
            color: white;
            border-radius: 6px;
        }}

        QPushButton#primary:hover {{
            border: 2px solid {fg};
        }}

        QPushButton:disabled {{
            color: #8B8B99;
        }}

        QSplitter::handle {{
            background: transparent;
        }}

        QScrollBar:vertical {{
            background: {panel};
            width: 10px;
            border-radius: 5px;
        }}

        QScrollBar::handle:vertical {{
            background: {hover};
            border-radius: 5px;
            min-height: 25px;
        }}

        QScrollBar::handle:vertical:hover {{
            background: {accent};
        }}

        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0px;
        }}

        QCheckBox {{
            padding: 5px;
        }}

        QToolTip {{
            background: {panel};
            color: {fg};
            border: 1px solid {hover};
            padding: 6px;
        }}

    """)


# ============================================================
# ЯЗЫКИ ПРОГРАММИРОВАНИЯ
# ============================================================

LANG = {

    "Python": (
        "main.py",
        "python",
        '''print("Привет, мир!")

for i in range(1, 6):
    print("Число", i)
'''
    ),

    "JavaScript": (
        "main.js",
        "node",
        '''console.log("Hello, world!");
'''
    ),

    "C": (
        "main.c",
        "gcc",
        '''#include <stdio.h>

int main(void) {
    printf("Hello, world!\\n");
    return 0;
}
'''
    ),

    "C++": (
        "main.cpp",
        "g++",
        '''#include <iostream>

int main() {
    std::cout << "Hello, world!" << std::endl;
    return 0;
}
'''
    ),

    "Java": (
        "Main.java",
        "java",
        '''public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, world!");
    }
}
'''
    ),

    "Go": (
        "main.go",
        "go",
        '''package main

import "fmt"

func main() {
    fmt.Println("Hello, world!")
}
'''
    ),

    "Rust": (
        "main.rs",
        "rustc",
        '''fn main() {
    println!("Hello, world!");
}
'''
    ),

    "PHP": (
        "main.php",
        "php",
        '''<?php
echo "Hello, world!";
'''
    ),

    "Ruby": (
        "main.rb",
        "ruby",
        '''puts "Hello, world!"
'''
    ),

    "Lua": (
        "main.lua",
        "lua",
        '''print("Hello, world!")
'''
    ),

    "Perl": (
        "main.pl",
        "perl",
        '''print "Hello, world!\\n";
'''
    ),

    "SQL": (
        "main.sql",
        "python",
        '''CREATE TABLE users (
    id INTEGER,
    name TEXT
);

INSERT INTO users VALUES (1, 'Alex');
INSERT INTO users VALUES (2, 'Max');

SELECT * FROM users;
'''
    )
}


# ============================================================
# ПАКЕТЫ ДЛЯ WINDOWS
# ============================================================

PACKAGES = {

    "python": "Python.Python.3.12",

    "node": "OpenJS.NodeJS.LTS",

    "gcc": "BrechtSanders.WinLibs.POSIX.UCRT",

    "g++": "BrechtSanders.WinLibs.POSIX.UCRT",

    "java": "Microsoft.OpenJDK.21",

    "go": "GoLang.Go",

    "rustc": "Rustlang.Rust.GNU",

    "php": "PHP.PHP.8.4",

    "ruby": "RubyInstallerTeam.Ruby.3.4",

    "lua": "DEVCOM.Lua",

    "perl": "StrawberryPerl.StrawberryPerl"
}


# ============================================================
# SQL SQLITE
# ============================================================

SQL = """
import sqlite3
import sys
import pathlib

db = sqlite3.connect(':memory:')

query = ''

def execute(sql):
    result = db.execute(sql)

    if result.description:
        print(' | '.join(c[0] for c in result.description))
        print('-' * 40)

        for row in result:
            print(' | '.join(map(str, row)))

source = pathlib.Path(sys.argv[1]).read_text(
    encoding='utf-8'
)

for ch in source:
    query += ch

    if ch == ';' and sqlite3.complete_statement(query):
        execute(query)
        query = ''

if query.strip():
    execute(query)

db.close()
"""


# ============================================================
# АВТОМАТИЧЕСКИЙ ПОИСК ДОПОЛНЕНИЙ
# ============================================================

def detect():

    paths = os.get_exec_path()

    if WIN:

        import winreg

        registry_paths = [

            (
                winreg.HKEY_CURRENT_USER,
                "Environment"
            ),

            (
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"
            )
        ]

        for root, key in registry_paths:

            try:

                with winreg.OpenKey(root, key) as handle:

                    value = winreg.QueryValueEx(
                        handle,
                        "Path"
                    )[0]

                    paths.extend(
                        os.path.expandvars(value).split(";")
                    )

            except OSError:
                pass

        paths.extend([

            str(Path.home() / ".cargo" / "bin"),

            r"C:\msys64\ucrt64\bin",

            r"C:\msys64\mingw64\bin",

            r"C:\Strawberry\perl\bin",

            r"C:\Program Files\Go\bin",

            r"C:\Program Files\nodejs",

            r"C:\php",

            str(
                Path(os.getenv("LOCALAPPDATA", ""))
                / "Microsoft"
                / "WinGet"
                / "Links"
            )
        ])

        programs = Path(
            os.getenv(
                "ProgramFiles",
                "C:/Program Files"
            )
        )

        for pattern in (

            "Microsoft/jdk-*/bin",

            "Java/jdk*/bin",

            "Rust*/bin"

        ):

            paths.extend(
                map(
                    str,
                    programs.glob(pattern)
                )
            )

        paths.extend(
            map(
                str,
                HOME.parent.glob("Python/Python3*")
            )
        )

    paths = list(
        dict.fromkeys(
            p.strip('"')
            for p in paths
            if os.path.isabs(p.strip('"'))
        )
    )

    found = {}

    for tool in PACKAGES:

        names = {

            "python": [
                "python3",
                "python"
            ],

            "lua": [
                "lua",
                "lua54",
                "lua5.4"
            ]

        }.get(tool, [tool])

        for folder in paths:

            if (
                tool == "python"
                and "windowsapps" in folder.lower()
            ):
                continue

            for name in names:

                filename = (
                    name + ".exe"
                    if WIN else name
                )

                file = Path(folder) / filename

                if not file.is_file():
                    continue

                if not os.access(file, os.X_OK):
                    continue

                if tool == "go":

                    try:

                        info = subprocess.check_output(
                            [str(file), "version"],
                            timeout=2,
                            stderr=subprocess.STDOUT,
                            creationflags=getattr(
                                subprocess,
                                "CREATE_NO_WINDOW",
                                0
                            )
                        )

                        if b"go version go" not in info:
                            continue

                    except (
                        OSError,
                        subprocess.SubprocessError
                    ):
                        continue

                found[tool] = str(file)

                break

            if tool in found:
                break

    if not EXE:

        py = Path(sys.executable)

        if py.name.lower() == "pythonw.exe":

            py = py.with_name("python.exe")

        found["python"] = str(py)

    return found, os.pathsep.join(paths)


# ============================================================
# СОЗДАНИЕ КНОПОК
# ============================================================

def button(text, fn, primary=False):

    b = QPushButton(text)

    b.setCursor(
        Qt.PointingHandCursor
    )

    b.clicked.connect(
        lambda: fn()
    )

    if primary:

        b.setObjectName("primary")

    return b


# ============================================================
# ИКОНКА ПРИЛОЖЕНИЯ
# ============================================================

def rabbit(size=256, blink=False):

    pix = QPixmap(size, size)

    pix.fill(Qt.transparent)

    p = QPainter(pix)

    p.setRenderHint(
        QPainter.Antialiasing
    )

    p.scale(
        size / 128,
        size / 128
    )

    p.setPen(Qt.NoPen)

    bg = QLinearGradient(
        24, 0,
        94, 128
    )

    bg.setColorAt(
        0,
        QColor("#9282FF")
    )

    bg.setColorAt(
        1,
        QColor("#4731C8")
    )

    p.setBrush(bg)

    p.drawRoundedRect(
        QRectF(1, 1, 126, 126),
        33,
        33
    )

    def oval(x, y, w, h, color):

        p.setBrush(QColor(color))

        p.drawEllipse(
            QRectF(x, y, w, h)
        )

    for side in (-1, 1):

        p.save()

        p.translate(
            64 + 15 * side,
            55
        )

        p.rotate(side * 16)

        oval(
            -12, -46,
            24, 55,
            "#FFF5E3"
        )

        oval(
            -6, -38,
            12, 35,
            "#FFAE91"
        )

        p.restore()

    oval(
        18, 38,
        92, 75,
        "#FFDBB0"
    )

    oval(
        18, 36,
        92, 72,
        "#FFF5E3"
    )

    for x in (45, 83):

        oval(
            30 if x == 45 else 84,
            76,
            14,
            8,
            "#FFB8A4"
        )

        oval(
            x - 5,
            70 if blink else 62,
            10,
            3 if blink else 14,
            "#29203D"
        )

        if not blink:

            oval(
                x - 3,
                64,
                4,
                4,
                "white"
            )

    oval(
        60, 74,
        8, 6,
        "#A35256"
    )

    p.setBrush(
        QColor("#211B41")
    )

    p.drawRoundedRect(
        QRectF(29, 88, 70, 32),
        11,
        11
    )

    p.setPen(
        QPen(
            QColor("white"),
            4,
            Qt.SolidLine,
            Qt.RoundCap
        )
    )

    for side in (-1, 1):

        for dy in (-6, 6):

            p.drawLine(
                64 + side * 21,
                104,
                64 + side * 13,
                104 + dy
            )

    p.drawLine(
        61, 112,
        67, 96
    )

    p.end()

    return pix


def save_icon(path):

    sizes = (
        16,
        24,
        32,
        48,
        64,
        128,
        256
    )

    header = struct.pack(
        "<HHH",
        0,
        1,
        len(sizes)
    )

    data = b""

    for size in sizes:

        buffer = QBuffer()

        buffer.open(
            QIODevice.WriteOnly
        )

        rabbit(size).save(
            buffer,
            "PNG"
        )

        png = bytes(buffer.data())

        offset = (
            6 + 16 * len(sizes) + len(data)
        )

        header += struct.pack(
            "<BBBBHHII",
            size % 256,
            size % 256,
            0,
            0,
            1,
            32,
            len(png),
            offset
        )

        data += png

        buffer.close()

    Path(path).write_bytes(
        header + data
    )


# ============================================================
# ВСТРОЕННЫЙ ЗВУК НАЖАТИЯ ИЗ ВИДЕО
# ============================================================

CLICK = (
    "gIGBgYKBgYF/gH59f39+foCBfYN7hXmIeptmt+TJ2OfO0O/RRHVlMDU8FyGyp2TH"
    "4trt9r2jx6MsKCYPLVU2OsPdzuXnxsnZrC85OB8qOCwtq8m0y9vRytfCS09YOC02"
    "NitNrZSYwc7Cxc+qY56SQzZIQDZUalVbs7+qucOrnbCuVkpeUEJPWUxJkauJmrSx"
    "pq24mlt/jFZMVVdIU5JvXoyrp52ssZGJoppjWWBbTllkWllimJ6YoqehoaCilGBj"
    "a15WW2FcV26VdHmanpqeoaB5cYx0b2RcYGRfY25tZGqanIuSn5aNkWJkiI1zepOV"
    "jo6Xj29wd3JzbmRqc21rcHBxdHJ2iXdzeIZ6cnSQiHFzenducW1pcGxobXtxa4OO"
    "eoWPj4mIeHFyeHBoaXlvaG97cnJ4cnOIiHdzeoZ5cnWJcm10dW5wcG5xdXBrcYZ6"
    "b3KHhHV5fXV2hXFtdHdxbnJ1cXFzcXJ1dW9wd3Vzc3Z5eXh0dnh5dnByc3Fwb3By"
    "cnJycnZ5eHN0ent2c3V1dXdzcHF2dnJydHRzdXNwcnd1cXJ2dXR1dXR2eXVydHZ0"
    "c3NycnN0c3JzdHRzc3N0dHV0dHR1dXV0e4N+gn6BdXR1dHR0c3NzdHNyc3Nzc3Nz"
    "c3R0dHR0dHR0dHR0dHV1dHNzdHRzc3Rzc3Rzc3Nzc3R0dHN0dHRzdHuChIeKioqL"
    "iYaFfXp5eXd3enp7fYSGh4aFhoeFfn59e3x7enyAfX2DhYODhYN+g4N9fX98fH+B"
    "fX+CgYGDg4KCgYGCf36Af31+gYJ9fYKDf3+CgYF/fn+Cfn1+fn9/foGDgX6Cg4KA"
    "gYKCgYGCf3+BgIGBf4GCf4CDgn+BgoCAgn9+gIF+f4GAfn+Cf36BgoCAf3+BgYB+"
)


class Clicks(QObject):

    def __init__(self, app):

        super().__init__(app)

        self.folder = QTemporaryDir()

        self.sound = QSoundEffect(self)

        if not self.folder.isValid():
            return

        path = (
            Path(self.folder.path())
            / "click.wav"
        )

        samples = [
            value - 128
            for value in base64.b64decode(CLICK)
        ]

        with wave.open(str(path), "wb") as file:

            file.setparams(
                (
                    1,
                    2,
                    12000,
                    0,
                    "NONE",
                    "NONE"
                )
            )

            file.writeframes(
                b"".join(
                    struct.pack(
                        "<h",
                        round(v * abs(v) * 0.75)
                    )
                    for v in samples
                )
            )

        self.sound.setSource(
            QUrl.fromLocalFile(str(path))
        )

        self.sound.setVolume(0.9)

        app.installEventFilter(self)

    def eventFilter(self, obj, event):

        if event.type() != QEvent.MouseButtonPress:
            return False

        if not cfg.value(
            "ui/sound",
            True,
            type=bool
        ):
            return False

        if event.button() != Qt.LeftButton:
            return False

        if isinstance(obj, QAbstractButton):

            if obj.isEnabled():
                self.sound.play()

        elif isinstance(obj, (QMenu, QMenuBar)):

            action = obj.actionAt(event.pos())

            if (
                action
                and action.isEnabled()
                and not action.isSeparator()
            ):
                self.sound.play()

        elif isinstance(obj, QWidget):

            listing = obj.parentWidget()

            if isinstance(listing, QListWidget):

                if (
                    obj == listing.viewport()
                    and listing.itemAt(event.pos())
                ):
                    self.sound.play()

        return False


# ============================================================
# ЗАСТАВКА КАК В ВИДЕО
# ============================================================

class Intro(QWidget):

    def __init__(self, launch):

        super().__init__(
            None,
            Qt.FramelessWindowHint | Qt.Window
        )

        self.setAttribute(
            Qt.WA_TranslucentBackground
        )

        self.setFixedSize(
            440,
            280
        )

        self.setWindowTitle(APP_NAME)

        screen = QApplication.primaryScreen()

        if screen:

            self.move(
                screen.availableGeometry().center()
                - self.rect().center()
            )

        self.launch = launch

        self.faces = (
            rabbit(),
            rabbit(blink=True)
        )

        self.clock = QElapsedTimer()
        self.clock.start()

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.tick
        )

        self.timer.start(16)

    def tick(self):

        if self.clock.elapsed() >= 1800:

            self.finish()

        else:

            self.update()

    def finish(self):

        if self.timer.isActive():

            self.timer.stop()

            self.launch()

            self.close()

    def keyPressEvent(self, event):

        if event.key() in (
            Qt.Key_Escape,
            Qt.Key_Space,
            Qt.Key_Return
        ):

            self.finish()

    def mousePressEvent(self, event):

        self.finish()

    def paintEvent(self, event):

        t = self.clock.elapsed()

        p = QPainter(self)

        p.setRenderHints(
            QPainter.Antialiasing
            | QPainter.SmoothPixmapTransform
            | QPainter.TextAntialiasing
        )

        p.setOpacity(
            max(
                0,
                min(
                    1,
                    t / 160,
                    (1800 - t) / 180
                )
            )
        )

        p.setPen(
            QColor("#34343E")
        )

        p.setBrush(
            QColor("#111114")
        )

        p.drawRoundedRect(
            QRectF(1, 1, 438, 278),
            14,
            14
        )

        y = 52 - round(
            4 * math.sin(t / 210)
        )

        p.drawPixmap(
            162,
            y,
            116,
            116,
            self.faces[780 < t < 900]
        )

        def caption(
            position,
            text,
            size,
            color="white",
            bold=False
        ):

            font = QFont("Segoe UI")

            font.setPixelSize(size)
            font.setBold(bold)

            p.setFont(font)
            p.setPen(QColor(color))

            p.drawText(
                0,
                position,
                440,
                26,
                Qt.AlignCenter,
                text
            )

        caption(
            13,
            "PolyCode",
            19,
            bold=True
        )

        caption(
            177,
            "Кролик проверяет скобки…",
            16,
            bold=True
        )

        progress = 1 - (
            1 - min(1, t / 1410)
        ) ** 2

        p.fillRect(
            130,
            219,
            180,
            2,
            QColor("#39383F")
        )

        p.fillRect(
            130,
            219,
            round(180 * progress),
            2,
            QColor("white")
        )

        if t < 450:

            status = "Loading..."

        elif t < 950:

            status = "Preparing interface..."

        elif t < 1410:

            status = "Starting PolyCode..."

        else:

            status = "Ready"

        caption(
            224,
            status,
            12,
            "#BEBDC9"
        )

        p.setPen(
            QColor("#888693")
        )

        p.drawText(
            343,
            264,
            f"Build {VERSION}"
        )

        p.end()


# ============================================================
# УСТАНОВКА ПРИЛОЖЕНИЯ
# ============================================================

def install_app(shortcut):

    HOME.mkdir(
        parents=True,
        exist_ok=True
    )

    if SOURCE != TARGET.resolve():

        with tempfile.NamedTemporaryFile(
            dir=HOME,
            delete=False
        ) as file:

            tmp = Path(file.name)

        try:

            shutil.copyfile(
                SOURCE,
                tmp
            )

            os.replace(
                tmp,
                TARGET
            )

        finally:

            tmp.unlink(
                missing_ok=True
            )

    if not shortcut:
        return

    save_icon(
        HOME / "PolyCode.ico"
    )

    desktop = Path(
        QStandardPaths.writableLocation(
            QStandardPaths.DesktopLocation
        )
    )

    py = Path(
        sys.executable
    ).with_name("pythonw.exe")

    if EXE:

        target = str(TARGET)
        arguments = ""

    else:

        target = str(
            py if py.exists()
            else sys.executable
        )

        arguments = f'"{TARGET}"'

    env = dict(

        os.environ,

        PC_DIR=str(HOME),

        PC_LINK=str(
            desktop / "PolyCode.lnk"
        ),

        PC_TARGET=target,

        PC_ARGS=arguments
    )

    script = r"""
$ErrorActionPreference = 'Stop'
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:PC_LINK)
$s.TargetPath = $env:PC_TARGET
$s.Arguments = $env:PC_ARGS
$s.WorkingDirectory = $env:PC_DIR
$s.IconLocation = "$env:PC_DIR\PolyCode.ico,0"
$s.Description = "PolyCode IDE"
$s.Save()
"""

    subprocess.run(

        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            script
        ],

        env=env,

        check=True,

        creationflags=getattr(
            subprocess,
            "CREATE_NO_WINDOW",
            0
        )
    )


# ============================================================
# ОКНО УСТАНОВЩИКА И ДОПОЛНЕНИЙ
# ============================================================

class Setup(QDialog):

    def __init__(
        self,
        parent=None,
        setup=False
    ):

        super().__init__(parent)

        self.setup = setup

        self.busy = False

        self.setWindowTitle(
            "Установка PolyCode"
            if setup else "Дополнения"
        )

        self.resize(
            620,
            650
        )

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        layout.setSpacing(10)

        title = QLabel(
            "PolyCode   /   Языки программирования"
        )

        title.setObjectName("brand")

        layout.addWidget(title)

        description = QLabel(
            "Выбери необходимые инструменты или "
            "продолжи без установки дополнений."
        )

        description.setWordWrap(True)

        layout.addWidget(description)

        self.all = QCheckBox(
            "Установить все недостающие дополнения"
        )

        layout.addWidget(self.all)

        self.items = QListWidget()

        layout.addWidget(self.items)

        self.all.toggled.connect(
            self.select_all
        )

        self.shortcut = QCheckBox(
            "Создать ярлык на рабочем столе"
        )

        self.teach = QCheckBox(
            "Показать обучение из 20 этапов"
        )

        if setup:

            for box in (
                self.shortcut,
                self.teach
            ):

                box.setChecked(True)

                layout.addWidget(box)

        self.info = QLabel()

        self.info.setWordWrap(True)

        layout.addWidget(self.info)

        self.go = button(

            "Установить PolyCode"
            if setup else "Установить выбранное",

            self.start,

            True
        )

        layout.addWidget(self.go)

        self.proc = QProcess(self)

        self.proc.finished.connect(
            self.package_done
        )

        self.proc.errorOccurred.connect(
            self.error
        )

        self.refresh()

    def refresh(self):

        found, _ = detect()

        self.all.setChecked(False)

        self.items.clear()

        for name, (_, tool, _) in LANG.items():

            status = (
                "Установлено"
                if tool in found
                else "Не найдено"
            )

            item = QListWidgetItem(

                f"{name}   ·   {tool}   ·   {status}",

                self.items
            )

            item.setData(
                Qt.UserRole,
                PACKAGES[tool]
            )

            if tool in found:

                item.setFlags(
                    Qt.NoItemFlags
                )

                item.setToolTip(
                    found[tool]
                )

            else:

                item.setCheckState(
                    Qt.Unchecked
                )

    def select_all(self, checked):

        for i in range(
            self.items.count()
        ):

            item = self.items.item(i)

            if item.flags() & Qt.ItemIsEnabled:

                item.setCheckState(
                    Qt.Checked
                    if checked else Qt.Unchecked
                )

    def start(self):

        packages = [

            self.items.item(i).data(
                Qt.UserRole
            )

            for i in range(
                self.items.count()
            )

            if self.items.item(i).checkState()
            == Qt.Checked
        ]

        self.queue = list(
            dict.fromkeys(packages)
        )

        self.failed = []

        if self.queue:

            if not shutil.which("winget"):

                QMessageBox.warning(

                    self,

                    "WinGet",

                    "Установи «Установщик приложений» "
                    "из Microsoft Store или сними отметки "
                    "с дополнений."
                )

                return

            message = (
                "Установить через WinGet и принять "
                "условия выбранных пакетов?\n\n"
                + "\n".join(self.queue)
            )

            answer = QMessageBox.question(

                self,

                "Установка дополнений",

                message
            )

            if answer != QMessageBox.Yes:
                return

        if self.setup:

            try:

                install_app(
                    self.shortcut.isChecked()
                )

            except (
                OSError,
                subprocess.SubprocessError
            ) as error:

                QMessageBox.warning(

                    self,

                    "Ошибка установки",

                    str(error)
                )

                return

            cfg.setValue(

                "tutorial/start",

                self.teach.isChecked()
            )

            cfg.sync()

        self.busy = True

        for widget in (

            self.items,
            self.all,
            self.go,
            self.shortcut,
            self.teach

        ):

            widget.setEnabled(False)

        self.next_package()

    def next_package(self):

        if self.queue:

            self.package = self.queue.pop(0)

            self.info.setText(
                "Установка "
                + self.package
                + "…"
            )

            self.proc.start(

                "winget",

                [
                    "install",
                    "--id",
                    self.package,
                    "--exact",
                    "--source",
                    "winget",
                    "--accept-source-agreements",
                    "--accept-package-agreements",
                    "--disable-interactivity"
                ]
            )

            return

        self.busy = False

        if self.failed:

            QMessageBox.warning(

                self,

                "Не удалось установить",

                "\n".join(self.failed)
            )

        if self.setup:

            env = dict(

                os.environ,

                PYINSTALLER_RESET_ENVIRONMENT="1",

                PATH=detect()[1]
            )

            try:

                command = (

                    [str(TARGET)]

                    if EXE

                    else [
                        sys.executable,
                        str(TARGET)
                    ]
                )

                subprocess.Popen(

                    command,

                    cwd=HOME,

                    env=env
                )

            except OSError as error:

                QMessageBox.warning(

                    self,

                    "Ошибка запуска",

                    str(error)
                )

        self.accept()

    def package_done(self, code, status):

        if (
            code != 0
            or status == QProcess.CrashExit
        ):

            self.failed.append(
                self.package
            )

        self.next_package()

    def error(self, err):

        if err == QProcess.FailedToStart:

            self.package_done(
                1,
                QProcess.CrashExit
            )

    def reject(self):

        if not self.busy:

            super().reject()


# ============================================================
# 20 ЭТАПОВ ОБУЧЕНИЯ
# ============================================================

LESSONS = [

    (
        "Вывод текста",
        "Функция print выводит текст в консоль. "
        "Попробуй написать своё имя.",

        'print("Привет, Саша!")'
    ),

    (
        "Переменные",
        "Переменная хранит значение. "
        "Попробуй изменить возраст.",

        "age = 15\nprint(age)"
    ),

    (
        "Арифметика",
        "Звёздочка означает умножение. "
        "Посчитай стоимость пяти книг.",

        "print(120 * 3)"
    ),

    (
        "Строки",
        "Текст заключается в кавычки. "
        "Добавь ещё одно слово.",

        'print("Код" + " работает")'
    ),

    (
        "Ввод данных",
        "Функция input читает строку. "
        "Введи город в нижнее поле и нажми Enter.",

        'city = input("Город? ")\nprint(city)'
    ),

    (
        "Работа с числами",
        "Функция int превращает строку в целое число. "
        "Попробуй прибавить 10.",

        'n = int(input("Число? "))\nprint(n + 1)'
    ),

    (
        "Условия",
        "Условие if проверяет выражение. "
        "Попробуй отрицательное число.",

        '''x = 2

if x > 0:
    print("Положительное")
else:
    print("Ноль или отрицательное")
'''
    ),

    (
        "Сравнение",
        "Оператор == проверяет равенство. "
        "Сделай так, чтобы результат был True.",

        "print(3 == 4)"
    ),

    (
        "Цикл for",
        "Цикл повторяет действия. "
        "Выведи числа от 1 до 10.",

        '''for i in range(1, 4):
    print(i)
'''
    ),

    (
        "Цикл while",
        "Цикл работает, пока условие истинно. "
        "Начни обратный отсчёт с пяти.",

        '''n = 3

while n > 0:
    print(n)
    n -= 1
'''
    ),

    (
        "Списки",
        "Нумерация начинается с нуля. "
        "Выведи второй элемент списка.",

        '''animals = ["Кот", "Кролик"]

print(animals[0])
'''
    ),

    (
        "Добавление элементов",
        "Метод append добавляет элемент в конец списка. "
        "Добавь число 4.",

        '''numbers = [1, 2]

numbers.append(3)

print(numbers)
'''
    ),

    (
        "Словари",
        "Словари хранят значения по ключам. "
        "Измени имя пользователя.",

        '''user = {"name": "Аня"}

print(user["name"])
'''
    ),

    (
        "Функции",
        "Ключевое слово def создаёт функцию. "
        "Вызови функцию дважды.",

        '''def hello():
    print("Привет!")

hello()
'''
    ),

    (
        "Возврат результата",
        "Команда return возвращает значение. "
        "Напиши функцию вычисления куба.",

        '''def square(x):
    return x * x

print(square(5))
'''
    ),

    (
        "Модули",
        "Команда import подключает модуль. "
        "Найди квадратный корень из 81.",

        '''import math

print(math.sqrt(25))
'''
    ),

    (
        "Обработка ошибок",
        "Блок except обрабатывает исключение. "
        "Замени текст на число.",

        '''try:
    print(int("abc"))
except ValueError:
    print("Нужно число")
'''
    ),

    (
        "Форматирование текста",
        "В f-строках переменные помещают "
        "в фигурные скобки. Измени количество очков.",

        '''score = 7

print(f"Очки {score}")
'''
    ),

    (
        "Классы",
        "Класс описывает объекты. "
        "Добавь герою имя.",

        '''class Hero:
    level = 1

hero = Hero()

print(hero.level)
'''
    ),

    (
        "Первый проект",
        "Создай калькулятор. Добавь вычитание, "
        "умножение и деление.",

        '''a = float(input("Первое число? "))
b = float(input("Второе число? "))

print("Сумма", a + b)
'''
    )
]


# ============================================================
# ИТОГОВЫЙ ТЕСТ
# ============================================================

QUIZ = [

    (
        "Как вывести текст?",
        "print|input|int",
        0
    ),

    (
        "Как получить ввод пользователя?",
        "str|input|range",
        1
    ),

    (
        "Как проверить равенство?",
        "=|!=|==",
        2
    ),

    (
        "Первый индекс списка?",
        "0|1|2",
        0
    ),

    (
        "Что вернёт len([7, 8])?",
        "7|2|8",
        1
    ),

    (
        "Как создать функцию?",
        "class|return|def",
        2
    ),

    (
        "Как добавить элемент в конец списка?",
        "append|remove|pop",
        0
    ),

    (
        "Как вернуть результат функции?",
        "print|return|import",
        1
    ),

    (
        "Что обрабатывает исключение?",
        "while|for|except",
        2
    ),

    (
        "Что выведет print(2 ** 3)?",
        "8|6|9",
        0
    ),

    (
        "Как подключить модуль?",
        "module|import|connect",
        1
    ),

    (
        "Как создать класс?",
        "def|object|class",
        2
    ),

    (
        "Как преобразовать строку в число?",
        "int|print|input",
        0
    ),

    (
        "Какой цикл выполняется по условию?",
        "return|while|class",
        1
    ),

    (
        "Что выведет print(10 // 3)?",
        "3.33|4|3",
        2
    )
]


# ============================================================
# ОКНО ОБУЧЕНИЯ
# ============================================================

class Course(QDialog):

    def __init__(self, editor):

        super().__init__(editor)

        self.setWindowTitle(
            "Обучение программированию"
        )

        self.resize(700, 500)

        self.index = max(

            0,

            min(
                len(LESSONS) - 1,

                cfg.value(
                    "course/step",
                    0,
                    type=int
                )
            )
        )

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        layout.setSpacing(12)

        self.title = QLabel()

        self.title.setObjectName(
            "brand"
        )

        self.text = QLabel()

        self.text.setWordWrap(True)

        self.code = QPlainTextEdit()

        self.code.setReadOnly(True)

        for widget in (
            self.title,
            self.text,
            self.code
        ):

            layout.addWidget(widget)

        row = QHBoxLayout()

        layout.addLayout(row)

        row.addWidget(

            button(
                "Пропустить",
                self.reject
            )
        )

        row.addWidget(

            button(
                "Назад",
                lambda: self.step(-1)
            )
        )

        row.addWidget(

            button(
                "В редактор",
                self.practice
            )
        )

        self.next = button(

            "Далее",

            lambda: self.step(1),

            True
        )

        row.addWidget(self.next)

        self.step(0)

    def step(self, delta):

        if self.index + delta >= len(LESSONS):

            self.accept()

            self.parent().quiz()

            return

        self.index = max(
            0,
            self.index + delta
        )

        cfg.setValue(
            "course/step",
            self.index
        )

        title, text, code = LESSONS[
            self.index
        ]

        self.title.setText(

            f"{self.index + 1} / {len(LESSONS)}"
            f"    {title}"
        )

        self.text.setText(text)

        self.code.setPlainText(code)

        self.next.setText(

            "Начать тест"

            if self.index == len(LESSONS) - 1

            else "Далее"
        )

    def practice(self):

        success = self.parent().replace(

            "Python",

            self.code.toPlainText()
        )

        if success:

            self.accept()


# ============================================================
# ПОДСВЕТКА СИНТАКСИСА
# ============================================================

class Colors(QSyntaxHighlighter):

    def highlightBlock(self, text):

        pattern = (
            r'''("[^"]*"|'[^']*'|#.*|//.*|'''
            r'''\b(?:def|if|else|elif|for|while|return|'''
            r'''import|from|class|in|print|try|except|'''
            r'''public|static|void|int|let|const|function|'''
            r'''SELECT|FROM|WHERE|INSERT|CREATE|TABLE|'''
            r'''True|False|None|break|continue|float|'''
            r'''string|var|fn|func|package|\d+)\b)'''
        )

        dark = current_theme() in (

            "Чёрная",
            "Синяя",
            "Фиолетовая"
        )

        for match in re.finditer(
            pattern,
            text
        ):

            first = match.group()[0]

            if first in "#/":

                color = (
                    "#909AAA"
                    if dark else "#64738B"
                )

            elif first in "\"'":

                color = (
                    "#FFB98A"
                    if dark else "#B74418"
                )

            else:

                color = (
                    "#C5AAFF"
                    if dark else "#5147C6"
                )

            self.setFormat(

                match.start(),

                len(match.group()),

                QColor(color)
            )


# ============================================================
# ГЛАВНОЕ ОКНО
# ============================================================

class Editor(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            f"PolyCode IDE {VERSION}"
        )

        self.resize(
            1150,
            750
        )

        self.setMinimumSize(
            800,
            520
        )

        self.lang = ""

        self.drafts = {}

        self.dirty = set()

        self.wall = QPixmap()

        self.shade = cfg.value(

            "ui/shade",

            35,

            type=int
        )

        self.proc = QProcess(self)

        self.proc.setProcessChannelMode(
            QProcess.MergedChannels
        )

        self.proc.readyReadStandardOutput.connect(
            self.read
        )

        self.proc.finished.connect(
            self.finished
        )

        self.proc.errorOccurred.connect(
            self.error
        )

        self.tmp = None

        self.queue = []

        root = QWidget()

        self.setCentralWidget(root)

        layout = QVBoxLayout(root)

        layout.setContentsMargins(
            20, 14, 20, 14
        )

        layout.setSpacing(10)

        top = QHBoxLayout()

        layout.addLayout(top)

        logo = QLabel()

        logo.setPixmap(
            rabbit(37)
        )

        top.addWidget(logo)

        title = QLabel("PolyCode")

        title.setObjectName(
            "brand"
        )

        top.addWidget(title)

        top.addStretch()

        top.addWidget(

            button(
                "Уроки",
                self.course
            )
        )

        top.addWidget(

            button(
                "Открыть",
                self.open_file
            )
        )

        top.addWidget(

            button(
                "Сохранить",
                self.save
            )
        )

        self.run_button = button(

            "▶  Запуск   F5",

            self.toggle,

            True
        )

        top.addWidget(
            self.run_button
        )

        split = QSplitter(
            Qt.Horizontal
        )

        layout.addWidget(
            split,
            1
        )

        self.languages = QListWidget()

        self.languages.setMaximumWidth(215)

        self.languages.setMinimumWidth(140)

        self.languages.addItems(
            list(LANG)
        )

        split.addWidget(
            self.languages
        )

        right = QSplitter(
            Qt.Vertical
        )

        split.addWidget(right)

        self.code = QPlainTextEdit()

        self.code.setPlaceholderText(
            "Напиши свой код здесь…"
        )

        self.code.setTabStopDistance(

            self.code.fontMetrics().horizontalAdvance(" ")
            * 4
        )

        self.colors = Colors(
            self.code.document()
        )

        self.out = QPlainTextEdit()

        self.out.setReadOnly(True)

        self.out.setMaximumBlockCount(4000)

        self.out.setPlaceholderText(

            "Консоль\n"
            "Нажми F5 для запуска программы."
        )

        right.addWidget(self.code)

        right.addWidget(self.out)

        right.setSizes(
            [420, 160]
        )

        split.setSizes(
            [190, 850]
        )

        self.entry = QLineEdit()

        self.entry.setPlaceholderText(
            "Ввод для программы   ·   Enter"
        )

        self.entry.returnPressed.connect(
            self.send
        )

        layout.addWidget(
            self.entry
        )

        self.build_menu()

        self.wallpaper(

            cfg.value(
                "ui/wall",
                ""
            )
        )

        self.languages.currentRowChanged.connect(
            self.select
        )

        self.languages.setCurrentRow(0)

        self.scan()

        self.timer = QTimer(self)

        self.timer.timeout.connect(
            self.scan
        )

        self.timer.start(60000)

        self.code.cursorPositionChanged.connect(
            self.update_position
        )

        self.update_position()

        if cfg.value(
            "tutorial/start",
            True,
            type=bool
        ):

            cfg.setValue(
                "tutorial/start",
                False
            )

            self.welcome = QTimer(self)

            self.welcome.setSingleShot(True)

            self.welcome.timeout.connect(
                self.course
            )

            self.welcome.start(400)

    # ========================================================
    # МЕНЮ
    # ========================================================

    def build_menu(self):

        bar = self.menuBar()

        file_menu = bar.addMenu("Файл")

        file_menu.addAction(

            "Открыть",

            self.open_file,

            QKeySequence("Ctrl+O")
        )

        file_menu.addAction(

            "Сохранить как…",

            self.save,

            QKeySequence("Ctrl+S")
        )

        file_menu.addAction(

            "Новый файл",

            self.new_file,

            QKeySequence("Ctrl+N")
        )

        file_menu.addSeparator()

        file_menu.addAction(
            "Выход",
            self.close
        )

        edit = bar.addMenu("Правка")

        edit.addAction(
            "Отменить",
            self.code.undo
        )

        edit.addAction(
            "Повторить",
            self.code.redo
        )

        edit.addSeparator()

        edit.addAction(
            "Копировать",
            self.code.copy
        )

        edit.addAction(
            "Вставить",
            self.code.paste
        )

        edit.addAction(
            "Вырезать",
            self.code.cut
        )

        edit.addAction(
            "Выделить всё",
            self.code.selectAll
        )

        edit.addSeparator()

        edit.addAction(
            "Восстановить пример",
            self.example
        )

        run = bar.addMenu("Запуск")

        run.addAction(

            "Запуск / остановка",

            self.toggle,

            QKeySequence("F5")
        )

        run.addAction(
            "Очистить консоль",
            self.out.clear
        )

        run.addSeparator()

        run.addAction(
            "Дополнения",
            self.tools
        )

        run.addAction(
            "Проверить инструменты",
            self.scan
        )

        learn = bar.addMenu("Обучение")

        learn.addAction(

            "Продолжить курс",

            self.course,

            QKeySequence("F1")
        )

        learn.addAction(
            "Начать сначала",
            self.restart
        )

        learn.addAction(

            "Пройти тест",

            self.quiz,

            QKeySequence("F2")
        )

        view = bar.addMenu("Оформление")

        themes = view.addMenu(
            "Цветовая тема"
        )

        for name in THEMES:

            swatch = QPixmap(16, 16)

            swatch.fill(
                QColor(THEMES[name][3])
            )

            themes.addAction(

                QIcon(swatch),

                name,

                lambda checked=False, n=name:
                self.theme(n)
            )

        view.addSeparator()

        view.addAction(
            "Выбрать картинку на фон",
            self.background
        )

        view.addAction(

            "Убрать фон",

            lambda: self.wallpaper("")
        )

        view.addAction(
            "Затемнение фона",
            self.dimming
        )

        view.addSeparator()

        for key, label in [

            (
                "sound",
                "Звуки нажатий"
            ),

            (
                "splash",
                "Показывать заставку"
            )

        ]:

            action = view.addAction(
                label
            )

            action.setCheckable(True)

            action.setChecked(

                cfg.value(

                    "ui/" + key,

                    True,

                    type=bool
                )
            )

            action.toggled.connect(

                lambda value, k=key:

                cfg.setValue(
                    "ui/" + k,
                    value
                )
            )

        help_menu = bar.addMenu(
            "Справка"
        )

        help_menu.addAction(

            "О программе",

            self.about
        )

    def about(self):

        QMessageBox.information(

            self,

            "О программе",

            f"PolyCode IDE {VERSION}\n\n"
            "12 языков программирования\n"
            "6 цветовых тем\n"
            "20 этапов обучения\n"
            "15 вопросов итогового теста\n\n"
            "F1 — обучение\n"
            "F2 — тест\n"
            "F5 — запуск и остановка\n"
            "Ctrl+S — сохранение\n"
            "Ctrl+O — открытие файла"
        )

    def update_position(self):

        cursor = self.code.textCursor()

        line = cursor.blockNumber() + 1

        column = cursor.positionInBlock() + 1

        self.statusBar().showMessage(

            f"  {self.lang}     "
            f"Строка {line}     "
            f"Столбец {column}     "
            f"UTF-8"
        )

    # ========================================================
    # ТЕМЫ И ФОНОВЫЕ ИЗОБРАЖЕНИЯ
    # ========================================================

    def theme(self, name):

        apply_theme(name)

        self.colors.rehighlight()

        self.wallpaper(

            cfg.value(
                "ui/wall",
                ""
            )
        )

    def background(self):

        path, _ = QFileDialog.getOpenFileName(

            self,

            "Выбери картинку",

            "",

            "Изображения (*.jpg *.jpeg *.png *.bmp *.webp)"
        )

        if path:

            self.wallpaper(path)

    def wallpaper(self, path):

        pix = (
            QPixmap(path)
            if path else QPixmap()
        )

        if path and pix.isNull():

            self.statusBar().showMessage(

                "Фоновая картинка недоступна",

                3000
            )

            return

        cfg.setValue(
            "ui/wall",
            path
        )

        self.wall = pix

        for widget in (

            self.code,

            self.out,

            self.languages
        ):

            color = QColor(
                THEMES[current_theme()][1]
            )

            alpha = (
                255 if pix.isNull()
                else 210
            )

            widget.setStyleSheet(

                f"background-color:rgba("
                f"{color.red()},"
                f"{color.green()},"
                f"{color.blue()},"
                f"{alpha});"
            )

        self.update()

    def dimming(self):

        value, ok = QInputDialog.getInt(

            self,

            "Настройка фона",

            "Затемнение в процентах",

            self.shade,

            0,

            95
        )

        if ok:

            self.shade = value

            cfg.setValue(
                "ui/shade",
                value
            )

            self.update()

    def paintEvent(self, event):

        super().paintEvent(event)

        if self.wall.isNull():
            return

        painter = QPainter(self)

        painter.setRenderHint(

            QPainter.SmoothPixmapTransform
        )

        width = self.wall.width()

        height = self.wall.height()

        scale = max(

            self.width() / width,

            self.height() / height
        )

        a = self.width() / scale

        b = self.height() / scale

        painter.drawPixmap(

            QRectF(self.rect()),

            self.wall,

            QRectF(
                (width - a) / 2,
                (height - b) / 2,
                a,
                b
            )
        )

        painter.fillRect(

            self.rect(),

            QColor(
                0,
                0,
                0,
                round(255 * self.shade / 100)
            )
        )

        painter.end()

    # ========================================================
    # ОБУЧЕНИЕ И ТЕСТ
    # ========================================================

    def course(self):

        Course(self).exec_()

    def restart(self):

        cfg.setValue(
            "course/step",
            0
        )

        self.course()

    def quiz(self):

        score = 0

        for i, question in enumerate(
            QUIZ,
            1
        ):

            text, options, correct = question

            choices = options.split("|")

            answer, ok = QInputDialog.getItem(

                self,

                f"Тест   {i}/{len(QUIZ)}",

                text,

                choices,

                0,

                False
            )

            if not ok:
                return

            if answer == choices[correct]:

                score += 1

            else:

                QMessageBox.information(

                    self,

                    "Правильный ответ",

                    choices[correct]
                )

        percent = round(
            score / len(QUIZ) * 100
        )

        cfg.setValue(
            "course/result",
            percent
        )

        QMessageBox.information(

            self,

            "Результат теста",

            f"Правильных ответов {score} из {len(QUIZ)}\n"
            f"Результат {percent}%"
        )

    # ========================================================
    # ДОПОЛНЕНИЯ
    # ========================================================

    def tools(self):

        Setup(self).exec_()

        self.scan()

    def scan(self):

        self.found, path = detect()

        for i, item_data in enumerate(
            LANG.items()
        ):

            name, (_, tool, _) = item_data

            item = self.languages.item(i)

            item.setText(

                name + (

                    "   ✓"

                    if tool in self.found

                    else "   —"
                )
            )

            item.setToolTip(

                self.found.get(

                    tool,

                    "Не найден " + tool
                )
            )

        return path

    # ========================================================
    # ПЕРЕКЛЮЧЕНИЕ ЯЗЫКОВ
    # ========================================================

    def select(self, row):

        if row < 0:
            return

        if self.lang:

            self.drafts[self.lang] = (
                self.code.toPlainText()
            )

            if self.code.document().isModified():

                self.dirty.add(
                    self.lang
                )

        self.lang = list(LANG)[row]

        self.code.setPlainText(

            self.drafts.get(

                self.lang,

                LANG[self.lang][2]
            )
        )

        self.code.document().setModified(

            self.lang in self.dirty
        )

        self.setWindowTitle(

            f"PolyCode {VERSION}    /    {self.lang}"
        )

        self.update_position()

    def replace(
        self,
        lang,
        text,
        modified=True
    ):

        if (

            lang in self.dirty

            or (

                lang == self.lang

                and self.code.document().isModified()
            )
        ):

            answer = QMessageBox.question(

                self,

                "Подтверждение",

                f"Заменить несохранённый код {lang}?"
            )

            if answer != QMessageBox.Yes:
                return False

        self.languages.setCurrentRow(

            list(LANG).index(lang)
        )

        self.code.setPlainText(text)

        self.code.document().setModified(
            modified
        )

        self.dirty.discard(lang)

        return True

    def new_file(self):

        self.replace(
            self.lang,
            "",
            False
        )

    def example(self):

        self.replace(

            self.lang,

            LANG[self.lang][2]
        )

    # ========================================================
    # ОТКРЫТИЕ И СОХРАНЕНИЕ
    # ========================================================

    def open_file(self):

        path, _ = QFileDialog.getOpenFileName(

            self,

            "Открыть код",

            "",

            "Код (*.py *.js *.c *.cpp *.java *.go "
            "*.rs *.php *.rb *.lua *.pl *.sql);;"
            "Все файлы (*)"
        )

        if not path:
            return

        try:

            file = Path(path)

            lang = next(

                (

                    key

                    for key, value in LANG.items()

                    if Path(value[0]).suffix
                    == file.suffix.lower()
                ),

                self.lang
            )

            self.replace(

                lang,

                file.read_text(
                    encoding="utf-8-sig"
                ),

                False
            )

        except (
            OSError,
            UnicodeError
        ) as error:

            QMessageBox.warning(

                self,

                "Ошибка открытия",

                str(error)
            )

    def save(self):

        path, _ = QFileDialog.getSaveFileName(

            self,

            "Сохранить как",

            LANG[self.lang][0]
        )

        if not path:
            return

        try:

            Path(path).write_text(

                self.code.toPlainText(),

                encoding="utf-8"
            )

            self.code.document().setModified(
                False
            )

            self.dirty.discard(
                self.lang
            )

            self.statusBar().showMessage(

                "Файл сохранён",

                3000
            )

        except OSError as error:

            QMessageBox.warning(

                self,

                "Ошибка сохранения",

                str(error)
            )

    # ========================================================
    # ЗАПУСК ПРОГРАММ
    # ========================================================

    def toggle(self):

        if self.tmp:

            self.queue.clear()

            self.proc.kill()

            return

        path = self.scan()

        name, tool, _ = LANG[self.lang]

        if tool not in self.found:

            self.out.setPlainText(

                f"Не найден {tool}.\n"
                "Открой «Запуск → Дополнения»."
            )

            self.tools()

            return

        self.out.clear()

        try:

            self.tmp = tempfile.TemporaryDirectory()

            src = Path(
                self.tmp.name
            ) / name

            src.write_text(

                self.code.toPlainText(),

                encoding="utf-8"
            )

        except OSError as error:

            self.out.setPlainText(
                str(error)
            )

            self.cleanup()

            return

        exe = self.found[tool]

        binary = str(

            src.with_name(

                "demo.exe" if WIN else "demo"
            )
        )

        args = {

            "Python": [

                "-X",

                "utf8",

                "-u"
            ],

            "SQL": [

                "-X",

                "utf8",

                "-c",

                SQL
            ],

            "Java": [

                "-Dfile.encoding=UTF-8"
            ]

        }.get(self.lang, [])

        self.queue = [

            [
                exe,

                *args,

                str(src)
            ]
        ]

        if tool in (
            "gcc",
            "g++",
            "rustc"
        ):

            self.queue = [

                [
                    exe,

                    str(src),

                    "-o",

                    binary
                ],

                [
                    binary
                ]
            ]

        if tool == "go":

            self.queue = [

                [
                    exe,

                    "build",

                    "-o",

                    binary,

                    str(src)
                ],

                [
                    binary
                ]
            ]

        self.proc.setWorkingDirectory(
            self.tmp.name
        )

        env = (
            QProcessEnvironment.systemEnvironment()
        )

        env.insert(
            "PATH",
            path
        )

        env.insert(
            "PYTHONIOENCODING",
            "utf-8"
        )

        self.proc.setProcessEnvironment(
            env
        )

        self.run_button.setText(
            "■  Стоп"
        )

        self.launch()

    def launch(self):

        self.decoder = (
            codecs.getincrementaldecoder(
                "utf-8"
            )("replace")
        )

        command = self.queue.pop(0)

        self.proc.start(

            command[0],

            command[1:]
        )

    def send(self):

        if (

            self.proc.state() == QProcess.Running

            and not self.queue
        ):

            value = self.entry.text()

            self.proc.write(

                (value + "\n").encode(
                    "utf-8"
                )
            )

            self.out.appendPlainText(
                value
            )

            self.entry.clear()

    def read(self, final=False):

        data = bytes(

            self.proc.readAllStandardOutput()
        )

        self.out.moveCursor(
            QTextCursor.End
        )

        self.out.insertPlainText(

            self.decoder.decode(
                data,
                final
            )
        )

        self.out.ensureCursorVisible()

    def error(self, err):

        if err == QProcess.FailedToStart:

            self.out.appendPlainText(

                self.proc.errorString()
            )

            self.cleanup()

    def finished(
        self,
        code,
        status
    ):

        self.read(True)

        if (

            self.queue

            and code == 0

            and status == QProcess.NormalExit
        ):

            self.launch()

            return

        self.out.appendPlainText(

            f"\nКод завершения {code}"
        )

        self.cleanup()

    def cleanup(self):

        self.run_button.setText(
            "▶  Запуск   F5"
        )

        self.queue.clear()

        if self.tmp:

            try:

                self.tmp.cleanup()

            except OSError:

                pass

            self.tmp = None

    # ========================================================
    # ЗАКРЫТИЕ ПРИЛОЖЕНИЯ
    # ========================================================

    def closeEvent(self, event):

        if self.tmp:

            self.out.appendPlainText(

                "Сначала останови выполняемую программу."
            )

            event.ignore()

            return

        if (

            self.dirty

            or self.code.document().isModified()
        ):

            answer = QMessageBox.question(

                self,

                "Выход",

                "Есть несохранённые изменения.\n"
                "Закрыть программу без сохранения?"
            )

            if answer != QMessageBox.Yes:

                event.ignore()

                return

        cfg.sync()

        event.accept()


# ============================================================
# ЗАПУСК POLYCODE
# ============================================================

def main():

    QApplication.setAttribute(

        Qt.AA_EnableHighDpiScaling,

        True
    )

    QApplication.setAttribute(

        Qt.AA_UseHighDpiPixmaps,

        True
    )

    if WIN:

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "PolyCode.IDE"
        )

        if EXE:

            ctypes.windll.kernel32.SetDllDirectoryW(
                None
            )

    app = QApplication(sys.argv)

    app.setApplicationName(
        APP_NAME
    )

    app.setApplicationVersion(
        VERSION
    )

    app.setOrganizationName(
        "PolyCode"
    )

    app.setStyle("Fusion")

    icon = QIcon()

    for size in (
        16,
        24,
        32,
        48,
        64,
        128,
        256
    ):

        icon.addPixmap(
            rabbit(size)
        )

    app.setWindowIcon(icon)

    if "--make-icon" in sys.argv:

        icon_path = SOURCE.with_name(
            "PolyCode.ico"
        )

        save_icon(icon_path)

        print(
            f"Иконка создана: {icon_path}"
        )

        return

    apply_theme(
        current_theme()
    )

    try:

        app.clicks = Clicks(app)

    except (
        OSError,
        ValueError,
        wave.Error
    ):

        pass

    def launch():

        setup = (

            WIN

            and SOURCE != TARGET.resolve()

            and "--editor" not in sys.argv
        )

        if setup:

            window = Setup(
                setup=True
            )

        else:

            window = Editor()

        app.window = window

        window.setWindowIcon(icon)

        window.fade = QPropertyAnimation(

            window,

            b"windowOpacity",

            window
        )

        window.fade.setDuration(
            300
        )

        window.fade.setStartValue(
            0.0
        )

        window.fade.setEndValue(
            1.0
        )

        window.setWindowOpacity(
            0.0
        )

        window.show()

        window.fade.start()

    show_splash = cfg.value(

        "ui/splash",

        True,

        type=bool
    )

    if (

        show_splash

        and "--no-splash" not in sys.argv
    ):

        app.intro = Intro(
            launch
        )

        app.intro.show()

    else:

        launch()

    sys.exit(
        app.exec_()
    )


if __name__ == "__main__":

    main()