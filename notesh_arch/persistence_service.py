import json
import os
import tkinter as tk

from groq import Groq


class PersistenceService:
    SERIALIZABLE_TAGS = {
        "bold",
        "strike",
        "strike_small",
        "fade",
        "code_block",
        "code_kw",
        "code_str",
        "code_tag",
        "code_attr",
        "code_comm",
        "code_num",
        "code_op",
        "code_func",
        "ai_user",
        "ai_bot",
        "ai_system",
    }

    def get_save_path(self):
        appdata = os.environ.get("APPDATA", os.path.expanduser("~"))
        notesh_dir = os.path.join(appdata, "Notesh")
        if not os.path.exists(notesh_dir):
            os.makedirs(notesh_dir)
        return os.path.join(notesh_dir, "notesh_save.json")

    def save(self, app):
        tabs_data = []
        for tid in app.tab_ids:
            ta = app.text_areas[tid]
            color = app.tabs_info[tid]["color"]
            tab_type = app.tabs_info[tid].get("type", "text")
            dump_data = ta.dump("1.0", "end - 1c")
            serialized = []

            for key, value, index in dump_data:
                if key == "text":
                    serialized.append({"type": "text", "val": value, "idx": index})
                elif key == "tagon":
                    if value in self.SERIALIZABLE_TAGS or value.startswith("fg_"):
                        serialized.append({"type": "tagon", "val": value, "idx": index})
                elif key == "tagoff":
                    if value in self.SERIALIZABLE_TAGS or value.startswith("fg_"):
                        serialized.append({"type": "tagoff", "val": value, "idx": index})
                elif key == "window":
                    try:
                        widget = ta.nametowidget(value)
                        if isinstance(widget, tk.Label):
                            is_checked = getattr(widget, "is_checked", False)
                            serialized.append({"type": "checkbox", "val": is_checked, "idx": index})
                    except Exception:
                        pass
            tabs_data.append({"color": color, "type": tab_type, "content": serialized, "id": tid})

        state = {
            "tabs_data": tabs_data,
            "current_tab_id": app.current_tab_id,
            "groq_api_key": app.groq_api_key,
            "size": app.size_var.get(),
            "theme": "dark" if app.is_dark_mode else "light",
            "geometry": app.root.geometry(),
        }

        with open(self.get_save_path(), "w", encoding="utf-8") as f:
            json.dump(state, f)

    def load(self, app):
        path = self.get_save_path()
        if not os.path.exists(path):
            return

        with open(path, "r", encoding="utf-8") as f:
            state = json.load(f)

        for ta in app.text_areas.values():
            ta.delete("1.0", "end")

        if "size" in state:
            app.change_size(state["size"])
        if "theme" in state:
            if (state["theme"] == "light" and app.is_dark_mode) or (state["theme"] == "dark" and not app.is_dark_mode):
                app.toggle_theme()
        if "geometry" in state:
            app.root.geometry(state["geometry"])
        if "groq_api_key" in state and state["groq_api_key"]:
            app.groq_api_key = state["groq_api_key"]
            app.ai_client = Groq(api_key=app.groq_api_key)

        tabs_data = state.get("tabs_data", [])
        if not tabs_data and "tabs_content" in state:
            for color, content in state["tabs_content"].items():
                tabs_data.append({"color": color, "type": "text", "content": content})

        for item in tabs_data:
            color = item.get("color", "#ffffff")
            tab_type = item.get("type", "text")
            content = item.get("content", [])
            tid = app.add_tab(color, tab_type=tab_type)
            ta = app.text_areas[tid]

            for c_item in content:
                itype = c_item["type"]
                ival = c_item["val"]
                idx = c_item["idx"]
                if itype == "text":
                    ta.insert(idx, ival)
                elif itype == "checkbox":
                    cb_label = app._create_checkbox_widget(is_checked=ival, target_text_area=ta)
                    ta.window_create(idx, window=cb_label)

            tags_start = {}
            for c_item in content:
                itype = c_item["type"]
                ival = c_item["val"]
                idx = c_item["idx"]
                if itype == "tagon":
                    if ival not in tags_start:
                        tags_start[ival] = []
                    tags_start[ival].append(idx)
                elif itype == "tagoff":
                    if ival in tags_start and tags_start[ival]:
                        start_idx = tags_start[ival].pop(0)
                        if ival.startswith("fg_"):
                            color_val = ival.split("_")[1]
                            ta.tag_configure(ival, foreground=color_val)
                        ta.tag_add(ival, start_idx, idx)

        if "current_tab_id" in state and state["current_tab_id"] in app.tab_ids:
            app.switch_tab(state["current_tab_id"])
        elif app.tab_ids:
            app.switch_tab(app.tab_ids[0])

        app.refresh_highlighting()
