"""GNOME contact editing. One draft and at most one undo per open profile."""
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango

from .. import important_dates as dates
from ..i18n import tr, trn
from . import profile_avatar as photos
from .profile_view import _field_row


def labels():
    return {
        "aliases": tr("别名"), "tags": tr("标签"), "hometown": tr("家乡"),
        "birthday": tr("生日"), "location": tr("现居地"), "language": tr("语言"),
        "email": tr("邮箱"), "phone": tr("电话"), "contact_every": tr("联系频率"),
        "field": tr("领域"), "met": tr("认识日期"), "met_via": tr("认识方式"),
        "introduced_by": tr("介绍人"),
    }


def repeats():
    return [tr("一次"), tr("每周"), tr("每月"), tr("每年")]


def button(icon, label, callback):
    widget = Gtk.Button(icon_name=icon, tooltip_text=label, valign=Gtk.Align.CENTER)
    widget.add_css_class("flat")
    widget.update_property([Gtk.AccessibleProperty.LABEL], [label])
    widget.connect("clicked", lambda *_: callback())
    return widget


def entry(label, value=""):
    row = Adw.EntryRow(title=label, text=value, use_markup=False)
    row.update_property([Gtk.AccessibleProperty.LABEL], [label])
    return row


def group(parent, title=""):
    section = Adw.PreferencesGroup(title=title)
    parent.append(section)
    return section


def wrap(text):
    return Gtk.Label(label=text, xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD_CHAR)


class ProfileEditor:
    def __init__(self, window):
        self.win = window
        self.view = window.profile_view
        self.draft = self.dialog = self.request = self.toast = self.restore = None
        self.avatar = None
        self.rows = []
        self.saved_heading = None
        window.connect("notify::default-width", self.queue_measure)
        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self.key_pressed)
        window.add_controller(keys)

    def commands(self):
        return [
            ("f", tr("添加资料"), self.add_field),
            ("d", tr("添加重要日期"), self.edit_date),
            ("a", tr("更换头像"), self.pick),
            ("x", tr("移除头像"), self.remove_avatar),
            ("r", tr("还原为已存版本"), self.revert),
            ("z", tr("撤销删除"), self.undo),
            ("k", tr("资料快捷键"), self.help),
        ]

    def key_pressed(self, controller, key, code, state):
        if (not self.draft or not self.view.get_mapped() or self.win.get_visible_dialog()
                or self.request or self.win.locked):
            return False
        if key == Gdk.KEY_Escape and self.draft.dirty:
            self.revert()
            return True
        if state & Gtk.accelerator_get_default_mod_mask() == Gdk.ModifierType.ALT_MASK:
            for letter, _, callback in self.commands():
                if key == ord(letter):
                    callback()
                    return True
        return False

    def help(self):
        box = self.form(tr("资料快捷键"))
        for letter, title, _ in self.commands():
            box.append(wrap(f"Alt+{letter.upper()}   {title}"))
        box.append(wrap(tr("Ctrl+S 保存，Esc 还原")))
        self.present(box, tr("关闭"), lambda: True)

    def message(self, text):
        self.win._toast(text)

    def expire(self):
        toast, self.toast, self.restore = self.toast, None, None
        if toast:
            toast.dismiss()

    def offer(self, text, restore):
        self.expire()
        self.restore = restore
        toast = Adw.Toast(title=text, button_label=tr("撤销"), timeout=8,
                          priority=Adw.ToastPriority.HIGH)
        self.toast = toast

        def dismissed(*_):
            if self.toast is toast:
                self.toast = self.restore = None

        toast.connect("dismissed", dismissed)
        toast.connect("button-clicked", lambda *_: self.undo() if self.toast is toast else None)
        self.win.overlay.add_toast(toast)

    def undo(self):
        callback = self.restore
        self.expire()
        if callback and self.draft and not self.win.locked:
            callback()

    def queue_measure(self, *_):
        if self.rows:
            self.view.add_tick_callback(self.measure_rows)

    def measure_rows(self, *_):
        for row, _, preview in self.rows:
            width = row.get_delegate().get_width()
            required = preview.create_pango_layout(row.get_text()).get_pixel_size()[0]
            preview.get_parent().set_visible(required > width)
        return False

    def clear_rows(self):
        for row, handler, preview in self.rows:
            row.disconnect(handler)
            row.set_enable_undo(False)
            row.set_text("")
            preview.set_text("")
        self.rows.clear()
        self.view.clear()

    def clear(self):
        self.expire()
        if self.request:
            request, self.request = self.request, None
            request.cancel()
        if self.dialog:
            for field in self.dialog_fields:
                field.set_enable_undo(False)
                field.set_text("")
            self.dialog_fields.clear()
            dialog, self.dialog = self.dialog, None
            dialog.set_child(None)
            dialog.force_close()
        if self.draft:
            self.draft.fields.clear()
            self.draft.records.clear()
            self.draft.saved.clear()
            self.draft.saved_dates.clear()
            self.draft.original.clear()
            self.draft = None
        self.clear_rows()
        self.update_heading(False)

    def load_avatar(self):
        self.avatar = None
        self.win.identity_avatar.set_custom_image(None)
        if self.win.key is None or not hasattr(self.win.session, "avatar"):
            return
        try:
            self.avatar = self.win.session.avatar(self.win.key)
            self.show_avatar()
        except Exception:
            self.message(tr("无法读取头像。"))

    def show_avatar(self):
        texture = Gdk.Texture.new_for_pixbuf(photos.decode(self.avatar, stored=True)) if self.avatar else None
        self.win.identity_avatar.set_custom_image(texture)

    def open(self):
        if not hasattr(self.win.session, "profile_draft"):
            return False
        if self.draft is None:
            self.draft = self.win.session.profile_draft(self.win.key)
        if self.draft is None:
            return False
        self.render()
        return True

    def update_heading(self, dirty):
        # As in note editing, reserve header space for Save on narrow screens.
        if dirty and self.saved_heading is None:
            self.saved_heading = self.win.heading.get_title()
            self.win.heading.set_title("")
        elif not dirty and self.saved_heading is not None:
            self.win.heading.set_title(self.saved_heading)
            self.saved_heading = None

    def changed(self):
        self.update_heading(self.draft.dirty)
        if self.draft.dirty:
            # Use the window's existing discard, lock and library-switch guards.
            self.win.pending[self.win.key] = self.win.saved
        else:
            self.win.pending.pop(self.win.key, None)
        self.win.contact_switcher.set_sensitive(not self.draft.dirty)
        self.win._set_save_available(self.draft.dirty)
        self.reset.set_sensitive(self.draft.dirty)

    def revert(self):
        self.expire()
        self.draft.fields = self.draft.saved.copy()
        self.draft.records = self.draft.saved_dates.copy()
        self.render()
        self.message(tr("已还原资料"))

    def save(self):
        try:
            self.win.session.save_profile(self.win.key, self.draft)
        except Exception:
            self.message(tr("无法保存资料。请检查字段或文件冲突，修改仍保留在此处。"))
            return
        self.draft = self.win.session.profile_draft(self.win.key)
        self.render()
        self.win._refresh_today()
        self.message(tr("资料已保存"))

    def render(self):
        self.clear_rows()
        tools = Gtk.Box(spacing=4, halign=Gtk.Align.CENTER)
        self.view.append(tools)
        tools.append(button("camera-photo-symbolic", tr("更换头像"), self.pick))
        if self.avatar is not None:
            tools.append(button("avatar-default-symbolic", tr("移除头像"), self.remove_avatar))
        self.reset = button("document-revert-symbolic", tr("还原为已存版本"), self.revert)
        tools.append(self.reset)
        tools.append(button("preferences-desktop-keyboard-shortcuts-symbolic", tr("资料快捷键"), self.help))
        basic = group(self.view, tr("基本信息"))
        basic.set_header_suffix(button("list-add-symbolic", tr("添加资料"), self.add_field))
        names = labels()
        for key, value in self.draft.fields.items():
            label = names.get(key, key)
            if key in self.draft.readonly:
                basic.add(_field_row(label, value))
            else:
                self.field_row(basic, key, label, value)
        birth = dates.full_date(self.draft.fields.get("birthday", ""))
        age = dates.age_on(birth, self.win.clock())
        if age is not None and "age" not in self.draft.fields:
            basic.add(_field_row(tr("年龄"), str(age)))
        section = group(self.view, tr("重要日期"))
        if dates.KEY in self.draft.readonly:
            section.add(wrap(tr("此日期格式只能读取。")))
        else:
            section.set_header_suffix(button("list-add-symbolic", tr("添加重要日期"), self.edit_date))
        for index, raw in enumerate(self.draft.records):
            item = dates.ImportantDate.decode(raw) if isinstance(raw, str) else None
            if not item:
                section.add(wrap(tr("无法显示此日期，原始记录会保留。")))
                continue
            lead = trn("提前 {n} 天", item.lead) if item.lead else tr("当天")
            rule = repeats()[dates.REPEATS.index(item.repeat)]
            row = Adw.ActionRow(title=item.title, subtitle=f"{item.date} · {rule} · {lead}",
                                use_markup=False)
            if dates.KEY not in self.draft.readonly:
                row.set_activatable(True)
                row.connect("activated", lambda _, i=index: self.edit_date(i))
                row.add_suffix(button("user-trash-symbolic", tr("删除「{name}」", name=item.title),
                                      lambda i=index: self.delete_date(i)))
            section.add(row)
        self.changed()
        self.queue_measure()

    def field_row(self, section, key, label, value):
        row = entry(label, value)
        row.add_suffix(button("user-trash-symbolic", tr("删除「{name}」", name=label),
                              lambda: self.delete_field(key)))
        section.add(row)
        # EntryRow scrolls horizontally. Mirror overflowing text below it at
        # the actual allocation, including unbroken URLs and large fonts.
        preview = wrap(value)
        preview.set_margin_start(12)
        preview.set_margin_end(12)
        preview.set_selectable(True)
        continuation = Adw.PreferencesRow(activatable=False, selectable=False, child=preview)
        section.add(continuation)

        def update(*_):
            self.draft.fields[key] = row.get_text()
            preview.set_text(row.get_text())
            self.queue_measure()
            self.changed()

        self.rows.append((row, row.connect("changed", update), preview))
        row.connect("entry-activated", lambda *_: self.win._save())
        row.connect("map", self.queue_measure)

    def delete_field(self, key):
        value = self.draft.fields.pop(key)
        self.render()

        def restore():
            self.draft.fields[key] = value
            self.render()

        self.offer(tr("已删除资料"), restore)

    def delete_date(self, index):
        raw = self.draft.records.pop(index)
        self.render()

        def restore():
            self.draft.records.insert(index, raw)
            self.render()

        self.offer(tr("已删除日期"), restore)

    def form(self, title):
        self.dialog_fields = []
        self.dialog = Adw.Dialog(title=title, content_width=380, content_height=440)
        return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                       margin_start=12, margin_end=12, margin_top=12, margin_bottom=12)

    def present(self, box, label, apply):
        dialog = self.dialog
        layout = Adw.ToolbarView()
        layout.add_top_bar(Adw.HeaderBar())
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, child=box)
        layout.set_content(scroll)
        confirm = Gtk.Button(label=label, margin_start=12, margin_end=12, margin_bottom=12)
        confirm.add_css_class("suggested-action")
        layout.add_bottom_bar(confirm)
        error = wrap("")
        error.add_css_class("error")
        box.append(error)

        def accept(*_):
            if dialog is not self.dialog or not self.draft or self.win.locked:
                return
            try:
                if apply():
                    dialog.close()
            except (ValueError, GLib.Error):
                error.set_text(tr("请检查输入，名称不能为空或重复。"))
                error.set_focusable(True)
                error.grab_focus()

        def closed(*_):
            if self.dialog is dialog:
                self.dialog_fields.clear()
                self.dialog = None
            dialog.set_child(None)

        confirm.connect("clicked", accept)
        dialog.connect("closed", closed)
        dialog.set_child(layout)
        dialog.set_default_widget(confirm)
        dialog.present(self.win)

    def add_field(self):
        box = self.form(tr("添加资料"))
        fields = labels()
        keys = [k for k in fields if k not in self.draft.fields and k not in self.draft.readonly]
        section = group(box)
        choices = [fields[k] for k in keys] + [tr("自定义")]
        kind = Adw.ComboRow(title=tr("字段类型"), model=Gtk.StringList.new(choices))
        section.add(kind)
        name = entry(tr("字段名称"))
        name.set_visible(not keys)
        kind.connect("notify::selected", lambda *_: name.set_visible(kind.get_selected() == len(keys)))
        section.add(name)
        value = entry(tr("内容"))
        value.set_activates_default(True)
        section.add(value)
        box.append(wrap(tr("别名和标签可用英文逗号分隔。")))

        def apply():
            key = name.get_text().strip() if name.get_visible() else keys[kind.get_selected()]
            self.draft.add(key, value.get_text())
            self.expire()
            self.render()
            return True

        self.dialog_fields.extend((name, value))
        self.present(box, tr("添加"), apply)

    def edit_date(self, index=None):
        if dates.KEY in self.draft.readonly:
            return
        item = (dates.ImportantDate.decode(self.draft.records[index]) if index is not None
                else dates.ImportantDate("", self.win.clock(), "once", 0))
        box = self.form(tr("重要日期"))
        section = group(box)
        title = entry(tr("日期名称"), item.title)
        title.set_activates_default(True)
        section.add(title)
        date_field = entry(tr("日期"), item.date.isoformat())
        date_field.set_activates_default(True)
        section.add(date_field)
        calendar = Gtk.Calendar()
        calendar.update_property([Gtk.AccessibleProperty.LABEL], [tr("日期")])
        day = item.date
        calendar.select_day(GLib.DateTime.new_local(day.year, day.month, day.day, 12, 0, 0))
        def choose_day(*_):
            selected = item.date.replace(*calendar.get_date().get_ymd())
            date_field.set_text(selected.isoformat())

        calendar.connect("day-selected", choose_day)
        picker = Gtk.Expander(label=tr("选择日期"))
        picker.set_child(Gtk.ScrolledWindow(child=calendar, propagate_natural_height=True))
        box.append(picker)
        options = group(box)
        rule = Adw.ComboRow(title=tr("重复"), model=Gtk.StringList.new(repeats()),
                            selected=dates.REPEATS.index(item.repeat))
        options.add(rule)
        lead = Adw.SpinRow.new_with_range(0, dates.MAX_LEAD, 1)
        lead.set_title(tr("提前天数"))
        lead.set_value(item.lead)
        options.add(lead)

        def apply():
            day = dates.full_date(date_field.get_text())
            if not day:
                raise ValueError()
            raw = dates.ImportantDate(title.get_text().strip(), day, dates.REPEATS[rule.get_selected()],
                                      int(lead.get_value())).encode()
            if not dates.ImportantDate.decode(raw):
                raise ValueError()
            if index is None:
                self.draft.records.append(raw)
            else:
                self.draft.records[index] = raw
            self.render()
            return True

        self.dialog_fields.extend((title, date_field))
        self.present(box, tr("应用"), apply)

    def pick(self):
        chooser = Gtk.FileDialog(title=tr("更换头像"))
        images = Gtk.FileFilter()
        images.set_name(tr("JPEG 或 PNG 图片"))
        for mime in ("image/jpeg", "image/png"):
            images.add_mime_type(mime)
        filters = Gio.ListStore.new(Gtk.FileFilter)
        filters.append(images)
        chooser.set_filters(filters)
        self.request = Gio.Cancellable()
        chooser.open(self.win, self.request, self.picked, self.request)

    def picked(self, chooser, result, request):
        if self.request is not request or not self.draft or self.win.locked:
            return
        self.request = None
        try:
            file = chooser.open_finish(result)
            photo = photos.read_photo(file.get_path())
        except GLib.Error as error:
            if not error.matches(Gtk.dialog_error_quark(), Gtk.DialogError.DISMISSED):
                self.message(tr("无法读取头像。"))
            return
        except (ValueError, OSError):
            self.message(tr("无法读取头像。"))
            return
        box = self.form(tr("裁剪头像"))
        selected = photos.crop_controls(box, photo)
        self.present(box, tr("保存头像"), lambda: self.replace(photos.jpeg(selected())))

    def replace(self, data):
        try:
            self.win.session.replace_avatar(self.win.key, self.avatar, data)
        except Exception:
            self.message(tr("无法保存头像。"))
            return False
        self.expire()
        self.avatar = data
        try:
            self.show_avatar()
        except (GLib.Error, ValueError):
            self.win.identity_avatar.set_custom_image(None)
        self.render()
        if data:
            self.message(tr("头像已保存"))
        return True

    def remove_avatar(self):
        previous = self.avatar
        if previous and self.replace(None):
            self.offer(tr("已移除头像"), lambda: self.replace(previous))
