from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.properties import StringProperty, ObjectProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from threading import Thread

from catalog import search_free_media
from storage import FavoritesStore

KV = r"""
<MediaCard>:
    orientation: "vertical"
    size_hint_y: None
    height: "148dp"
    padding: "12dp"
    spacing: "5dp"
    canvas.before:
        Color:
            rgba: .105, .095, .11, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [14]
    Label:
        text: root.title
        color: 1, .95, .95, 1
        bold: True
        font_size: "15sp"
        halign: "left"
        valign: "middle"
        text_size: self.size
    Label:
        text: root.subtitle
        color: .68, .68, .72, 1
        font_size: "11sp"
        halign: "left"
        valign: "middle"
        text_size: self.size
    Button:
        text: "VIEW DETAILS"
        size_hint_y: None
        height: "34dp"
        background_normal: ""
        background_color: (.72, .12, .20, 1)
        on_release: app.show_item(root.item)

<RootUI>:
    orientation: "vertical"
    padding: "14dp"
    spacing: "9dp"
    canvas.before:
        Color:
            rgba: .025, .025, .035, 1
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        size_hint_y: None
        height: "48dp"
        spacing: "8dp"
        Label:
            text: "[b]KAWOGO[/b][color=ff4354] FREE[/color]"
            markup: True
            color: 1, 1, 1, 1
            font_size: "22sp"
            halign: "left"
            text_size: self.size
        Button:
            text: "SAVED"
            size_hint_x: None
            width: "82dp"
            background_normal: ""
            background_color: (.16, .15, .18, 1)
            on_release: app.show_favorites()

    BoxLayout:
        orientation: "vertical"
        size_hint_y: None
        height: "142dp"
        padding: "14dp"
        spacing: "5dp"
        canvas.before:
            Color:
                rgba: .17, .055, .075, 1
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [16]
        Label:
            text: "[b]DISCOVER SOMETHING GREAT[/b]"
            markup: True
            color: 1, .95, .95, 1
            font_size: "17sp"
            halign: "left"
            text_size: self.size
        Label:
            text: "Explore films and videos that are free to watch\\nfrom public-domain and openly licensed collections."
            color: .86, .80, .82, 1
            font_size: "12sp"
            halign: "left"
            valign: "middle"
            text_size: self.size
        Label:
            text: "NO SUBSCRIPTION  •  NO PAYWALL"
            color: 1, .42, .48, 1
            bold: True
            font_size: "11sp"
            halign: "left"
            text_size: self.size

    Label:
        text: "[b]FIND YOUR NEXT WATCH[/b]"
        markup: True
        color: .95, .92, .94, 1
        size_hint_y: None
        height: "25dp"
        halign: "left"
        text_size: self.size

    BoxLayout:
        size_hint_y: None
        height: "46dp"
        spacing: "7dp"
        TextInput:
            id: query
            hint_text: "Search movies and videos..."
            multiline: False
            background_normal: ""
            background_active: ""
            background_color: (.12, .12, .15, 1)
            foreground_color: (1, 1, 1, 1)
            cursor_color: (1, .35, .42, 1)
            padding: ["12dp", "12dp"]
            on_text_validate: app.search(query.text)
        Button:
            text: "SEARCH"
            size_hint_x: None
            width: "94dp"
            background_normal: ""
            background_color: (.72, .12, .20, 1)
            on_release: app.search(query.text)

    Label:
        id: status
        text: "Search the catalogue to get started."
        color: .76, .72, .75, 1
        size_hint_y: None
        height: "34dp"
        font_size: "12sp"
        halign: "left"
        valign: "middle"
        text_size: self.size

    ScrollView:
        do_scroll_x: False
        GridLayout:
            id: results
            cols: 1
            spacing: "9dp"
            size_hint_y: None
            height: self.minimum_height

    BoxLayout:
        size_hint_y: None
        height: "45dp"
        spacing: "7dp"
        Button:
            text: "HOME"
            background_normal: ""
            background_color: (.19, .08, .10, 1)
            on_release: app.go_home()
        Button:
            text: "FAVOURITES"
            background_normal: ""
            background_color: (.13, .13, .16, 1)
            on_release: app.show_favorites()
        Button:
            text: "ABOUT"
            background_normal: ""
            background_color: (.13, .13, .16, 1)
            on_release: app.show_about()
"""

class MediaCard(BoxLayout):
    title = StringProperty("")
    subtitle = StringProperty("")
    item = ObjectProperty(None)

class RootUI(BoxLayout):
    pass

class KawogoFreeApp(App):
    def build(self):
        Builder.load_string(KV)
        self.favorites = FavoritesStore()
        self.root_widget = RootUI()
        return self.root_widget

    def set_status(self, message):
        self.root_widget.ids.status.text = message

    def go_home(self):
        self.root_widget.ids.query.text = ""
        self.root_widget.ids.results.clear_widgets()
        self.set_status("Search the catalogue to get started.")

    def search(self, query):
        query = query.strip()
        if not query:
            self.set_status("Enter a title or keyword.")
            return
        self.set_status("Searching approved open-media records...")
        Thread(target=self._search_worker, args=(query,), daemon=True).start()

    def _search_worker(self, query):
        try:
            items = search_free_media(query)
            Clock.schedule_once(lambda dt: self._show_results(items), 0)
        except Exception:
            Clock.schedule_once(lambda dt: self.set_status(
                "Search failed. Check your connection and try again."
            ), 0)

    def _show_results(self, items):
        container = self.root_widget.ids.results
        container.clear_widgets()
        if not items:
            self.set_status("No results passed the rights filter. Try another search.")
            return
        self.set_status(f"{len(items)} result(s). Review each item's licence and attribution.")
        for item in items:
            card = MediaCard(
                title=item.get("title", "Untitled"),
                subtitle=f'{item.get("year", "Year unknown")}  •  {item.get("license", "Licence details")}',
                item=item
            )
            container.add_widget(card)

    def show_item(self, item):
        title = item.get("title", "Untitled")
        license_text = item.get("license", "Licence information unavailable")
        attribution = item.get("creator", "Creator not listed")
        content = BoxLayout(orientation="vertical", padding=12, spacing=8)
        content.add_widget(Label(
            text=f"{title}\\n\\nCreator: {attribution}\\n\\nRights: {license_text}\\n\\n"
                 "Check the source page and licence terms before reuse or redistribution.",
            halign="left"
        ))
        from kivy.uix.button import Button
        play_button = Button(text="PLAY VIDEO", size_hint_y=None, height="46dp",
                             background_normal="", background_color=(.72, .12, .20, 1))
        play_button.bind(on_release=lambda *_: self.play_item(item))
        content.add_widget(play_button)
        save_button = Button(text="SAVE TO FAVOURITES", size_hint_y=None, height="42dp")
        save_button.bind(on_release=lambda *_: self._save_favourite(item))
        content.add_widget(save_button)
        content.add_widget(Label(text=item.get("source_url", ""), font_size="10sp"))
        Popup(title="Media details", content=content, size_hint=(.92, .72)).open()

    def play_item(self, item):
        media_url = item.get("play_url", "")
        if not media_url:
            Popup(title="Playback unavailable",
                  content=Label(text="This catalogue item has no playable media file."),
                  size_hint=(.85, .35)).open()
            return
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Media3Player = autoclass("org.openmedia.kawogofree.Media3Player")
            Media3Player.play(PythonActivity.mActivity, media_url)
        except Exception as exc:
            Popup(title="Android player unavailable",
                  content=Label(text=("Native Media3 playback is available in the Android build. "
                                      "This desktop/test environment cannot load the Android player.\n\n"
                                      f"Details: {exc}")),
                  size_hint=(.92, .55)).open()

    def _save_favourite(self, item):
        self.favorites.add(item)
        Popup(title="Favourites", content=Label(text="Saved on this device."), size_hint=(.8, .35)).open()

    def show_favorites(self):
        saved = self.favorites.all()
        msg = "\\n".join(x.get("title", "Untitled") for x in saved) or "No favourites saved yet."
        Popup(title="Favourites", content=Label(text=msg), size_hint=(.85, .6)).open()

    def show_about(self):
        msg = ("Kawogo Free is an independent, free-to-use media discovery app. "
               "It links to media with public-domain or Creative Commons rights metadata. "
               "Always check the original rights page before reuse.")
        Popup(title="About Kawogo Free", content=Label(text=msg), size_hint=(.88, .55)).open()

if __name__ == "__main__":
    KawogoFreeApp().run()
