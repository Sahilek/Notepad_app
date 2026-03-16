import os
import datetime
import sqlite3
from contextlib import closing

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.floatlayout import FloatLayout
from kivy.properties import StringProperty, BooleanProperty, NumericProperty
from kivy.lang import Builder
from kivy.uix.widget import Widget
from kivy.uix.behaviors import ButtonBehavior
from kivy.core.window import Window
from kivy.utils import platform
from kivy.graphics import Line, Color

if platform == "android":
    Window.fullscreen = "auto"


# ---------------- DB Setup ----------------

DB_NAME = os.path.join(os.getcwd(), "notes.db")


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    with closing(get_connection()) as conn:
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                content TEXT,
                pinned INTEGER DEFAULT 0,
                archived INTEGER DEFAULT 0,
                deleted INTEGER DEFAULT 0,
                created TEXT
            )
        """)
        conn.commit()


def add_note_db(title, content):
    try:
        with closing(get_connection()) as conn:
            c = conn.cursor()
            c.execute("""
                INSERT INTO notes (title, content, pinned, archived, deleted, created)
                VALUES (?, ?, 0, 0, 0, ?)
            """, (title or "", content or "", datetime.datetime.now().isoformat()))
            conn.commit()
    except Exception as e:
        print("Error adding note:", e)


def get_notes_db(section="notes"):
    try:
        with closing(get_connection()) as conn:
            c = conn.cursor()
            if section == "notes":
                c.execute("""
                    SELECT * FROM notes
                    WHERE deleted=0 AND archived=0
                    ORDER BY pinned DESC, created DESC
                """)
            elif section == "archived":
                c.execute("""
                    SELECT * FROM notes
                    WHERE archived=1 AND deleted=0
                    ORDER BY created DESC
                """)
            elif section == "deleted":
                c.execute("""
                    SELECT * FROM notes
                    WHERE deleted=1
                    ORDER BY created DESC
                """)
            else:
                return []
            return c.fetchall()
    except Exception as e:
        print("Error fetching notes:", e)
        return []


def update_note_db(note_id, **kwargs):
    if not kwargs:
        return
    try:
        with closing(get_connection()) as conn:
            c = conn.cursor()
            fields = ", ".join([f"{k}=?" for k in kwargs])
            values = list(kwargs.values())
            values.append(note_id)
            c.execute(f"UPDATE notes SET {fields} WHERE id=?", values)
            conn.commit()
    except Exception as e:
        print("Error updating note:", e)


def delete_note(note_id):
    update_note_db(note_id, deleted=1)


def recover_note(note_id):
    update_note_db(note_id, deleted=0)


def delete_note_permanently(note_id):
    try:
        with closing(get_connection()) as conn:
            c = conn.cursor()
            c.execute("DELETE FROM notes WHERE id=?", (note_id,))
            conn.commit()
    except Exception as e:
        print("Error deleting permanently:", e)


# ---------------- Load KV ----------------
Builder.load_file("main.kv")


# ---------------- Note Item ----------------
class NoteItem(ButtonBehavior, BoxLayout):
    note_id = NumericProperty(0)
    title = StringProperty("")
    content_preview = StringProperty("")
    pinned = BooleanProperty(False)
    archived = BooleanProperty(False)
    section = StringProperty("notes")

    def toggle_pin(self):
        if self.section != "notes":
            return
        self.pinned = not self.pinned
        update_note_db(self.note_id, pinned=int(self.pinned))
        App.get_running_app().root.refresh_notes()

    def toggle_archive(self):
        if self.section == "archived":
            update_note_db(self.note_id, archived=0)
        elif self.section == "notes":
            update_note_db(self.note_id, archived=1)
        App.get_running_app().root.refresh_notes()

    def delete_note(self):
        if self.section in ["notes", "archived"]:
            delete_note(self.note_id)
        elif self.section == "deleted":
            delete_note_permanently(self.note_id)
        App.get_running_app().root.refresh_notes()

    def recover_note(self):
        if self.section == "deleted":
            recover_note(self.note_id)
            App.get_running_app().root.refresh_notes()

    def open_full_note(self):
        # Direct DB query (more efficient, same behavior)
        try:
            with closing(get_connection()) as conn:
                c = conn.cursor()
                c.execute("SELECT title, content FROM notes WHERE id=?", (self.note_id,))
                note = c.fetchone()
        except Exception as e:
            print("Error loading full note:", e)
            return

        if not note:
            return

        title = note[0] or ""
        content = note[1] or ""

        popup = NoteEditPopup(
            note_title=title,
            full_text=content,
            note_id=self.note_id
        )
        popup.open()


# ---------------- Add Note Popup ----------------
class AddNotePopup(Popup):
    def save_note(self):
        title = self.ids.title.text.strip()
        content = self.ids.content.text.strip()
        if not title and not content:
            return
        add_note_db(title, content)
        App.get_running_app().root.section = "notes"
        App.get_running_app().root.refresh_notes()
        self.dismiss()


# ---------------- Edit Note Popup ----------------
class NoteEditPopup(Popup):
    note_title = StringProperty("")
    full_text = StringProperty("")
    note_id = NumericProperty(0)

    def save_note(self):
        new_title = self.ids.title.text.strip()
        new_content = self.ids.content.text.strip()
        update_note_db(self.note_id, title=new_title, content=new_content)
        App.get_running_app().root.refresh_notes()
        self.dismiss()


# ---------------- Draw Widget ----------------
class DrawWidget(Widget):
    current_color = (0, 0, 0)
    line_width = 2

    def clamp_point(self, x, y):
        x = max(self.x, min(self.right, x))
        y = max(self.y, min(self.top, y))
        return x, y

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)
        with self.canvas:
            Color(*self.current_color)
            x, y = self.clamp_point(touch.x, touch.y)
            touch.ud["line"] = Line(points=[x, y], width=self.line_width)
        return True

    def on_touch_move(self, touch):
        if "line" in touch.ud:
            x, y = self.clamp_point(touch.x, touch.y)
            touch.ud["line"].points += [x, y]
            return True
        return super().on_touch_move(touch)

    def clear(self):
        self.canvas.clear()

    def set_color(self, color):
        self.current_color = color

    def set_width(self, width):
        self.line_width = width


# ---------------- Drawing Popup ----------------
class DrawingPopup(Popup):
    pass


# ---------------- Main Screen ----------------
class MainScreen(FloatLayout):
    section = StringProperty("notes")

    def refresh_notes(self):
        if not self.ids.get("notes_list"):
            return

        self.ids.notes_list.clear_widgets()
        notes = get_notes_db(section=self.section)

        if not notes:
            return

        for note in notes:
            note_id = note[0]
            title = note[1] or ""
            content = note[2] or ""
            preview = content[:50] + ("..." if len(content) > 50 else "")

            item = NoteItem(
                note_id=note_id,
                title=str(title),
                content_preview=str(preview),
                pinned=bool(note[3]),
                archived=bool(note[4]),
                section=self.section
            )

            self.ids.notes_list.add_widget(item)
            
       

    def add_note(self):
        AddNotePopup().open()

    def view_notes(self):
        self.section = "notes"
        self.refresh_notes()

    def view_archived(self):
        self.section = "archived"
        self.refresh_notes()

    def view_deleted(self):
        self.section = "deleted"
        self.refresh_notes()

    def open_draw(self):
        DrawingPopup().open()


# ---------------- App ----------------
class NotepadApp(App):
    def build(self):
        Window.clearcolor = (1, 1, 1, 1)
        init_db()
        screen = MainScreen()
        screen.refresh_notes()
        return screen


if __name__ == "__main__":
    NotepadApp().run()
