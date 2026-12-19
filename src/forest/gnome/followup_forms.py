"""Short, scrollable follow-up forms. Keep portal errors beside the draft."""
from datetime import date

from gi.repository import Adw, GLib, Gtk

from .. import mail
from ..i18n import tr
from .accessibility import announce
from .email_portal import Compose
from .lifecycle import dialog_body
from .profile_editor import entry, wrap


class Form(Adw.Dialog):
    def __init__(self, title, action, submit):
        super().__init__(title=title, content_width=440, content_height=460)
        self.submit = submit
        self.request = None
        self.fields = {}
        self.body = dialog_body(self)
        self.rows = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE, css_classes=["boxed-list"])
        self.body.append(self.rows)
        self.message = wrap("")
        self.message.set_visible(False)
        self.button = Gtk.Button(label=action, css_classes=["suggested-action"])
        self.button.connect("clicked", self.accept)
        self.connect("closed", lambda *_: self.clear())

    def field(self, key, label, value=""):
        widget = entry(label, value)
        widget.set_activates_default(True)
        self.fields[key] = widget
        self.rows.append(widget)
        return widget

    def calendar(self, title, initial=None):
        field = self.field("date", title, initial.isoformat() if initial else "")
        calendar = Gtk.Calendar()
        if initial:
            calendar.select_day(GLib.DateTime.new_local(initial.year, initial.month, initial.day, 12, 0, 0))
        calendar.update_property([Gtk.AccessibleProperty.LABEL], [title])
        popover = Gtk.Popover(child=calendar)
        picker = Gtk.MenuButton(icon_name="x-office-calendar-symbolic", popover=popover,
                                tooltip_text=tr("选日期…"), valign=Gtk.Align.CENTER)
        picker.update_property([Gtk.AccessibleProperty.LABEL], [tr("选日期…")])
        field.add_suffix(picker)

        def select(*_):
            field.set_text(calendar.get_date().format("%Y-%m-%d"))
            popover.popdown()

        calendar.connect("day-selected", select)

    def show_for(self, window):
        self.body.append(self.message)
        cancel = Gtk.Button(label=tr("取消"))
        cancel.connect("clicked", lambda *_: self.close())
        self.body.append(cancel)
        self.body.append(self.button)
        self.set_default_widget(self.button)
        if self.fields:
            self.set_focus(next(iter(self.fields.values())))
        else:
            self.rows.set_visible(False)
        self.present(window)

    def clear(self):
        self.submit = None
        if self.request:
            self.request.close()
            self.request = None
        for field in self.fields.values():
            field.set_text("")
        self.message.set_text("")

    def status(self, text):
        self.message.set_text(text)
        self.message.set_visible(True)
        announce(self, text)

    def accept(self, *_):
        if not self.submit or self.request:
            return
        data = {k: field.get_text().strip() for k, field in self.fields.items()}
        if data.get("date"):
            try:
                day = date.fromisoformat(data["date"])
                if day.isoformat() != data["date"]:
                    raise ValueError
            except ValueError:
                return self.status(tr("日期要写成 YYYY-MM-DD"))
            data["date"] = day
        if self.submit(data) and self.submit:
            self.close()


class MailForm(Form):
    def __init__(self, addresses, notify):
        super().__init__(tr("写邮件"), tr("打开邮件程序…"), self.compose)
        self.notify = notify
        self.field("to", tr("收件人"), addresses[0] if addresses else "")
        self.field("subject", tr("主题"))
        self.field("body", tr("邮件正文"))
        self.body.append(wrap(tr("用系统的邮件程序打开这封邮件，收件人、主题和正文都填好。Forest 不会自己发出去。")))

    def compose(self, data):
        addresses, bad = mail.parse_addresses(data["to"])
        if bad:
            return self.status(tr("请检查收件人地址。"))
        subject = " ".join(data["subject"].splitlines())
        if len(subject) > mail.MAX_SUBJECT:
            return self.status(tr("请缩短邮件主题。"))
        self.button.set_sensitive(False)
        self.status(tr("正在打开邮件程序…"))
        self.request = Compose(self.finished)
        self.request.start(addresses, subject, data["body"])

    def finished(self, ok):
        if not self.submit:
            return
        self.request = None
        self.button.set_sensitive(True)
        if ok:
            self.close()
            self.notify(tr("已在邮件程序里打开，检查后在那边发送。"))
        else:
            self.status(tr("未能打开邮件程序。请手动打开邮件应用，复制上面的收件人、主题和正文。"))
